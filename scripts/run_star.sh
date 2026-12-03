#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OUT_DIR="${1:-outputs/experts_star}"
MODEL_PATH="${MODEL_PATH:-/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306}"
STAR_DIR="${STAR_DIR:-data/star}"
LIMIT="${LIMIT:-400}"
NUM_SAMPLES="${NUM_SAMPLES:-3}"
MAX_KEEP="${MAX_KEEP:-2}"

SUBJECTS=(
  accountant college_economics college_programming electrical_engineer
  art_studies teacher_qualification environmental_impact_assessment_engineer civil_servant
)

if [[ -n "${GPUS:-}" ]]; then
  read -r -a GPU_ARRAY <<< "$GPUS"
else
  mapfile -t GPU_ARRAY < <(python - <<'PY'
import subprocess
out = subprocess.check_output(["nvidia-smi","--query-gpu=index,memory.used","--format=csv,noheader,nounits"], text=True)
print("\n".join(line.split(",")[0].strip() for line in out.strip().splitlines() if int(line.split(",")[1]) < 4096))
PY
)
fi

mkdir -p "$OUT_DIR" "$STAR_DIR"

for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECTS[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECTS[$si]}"
      echo "[gpu $gpu] STAR $subject: generate"
      CUDA_VISIBLE_DEVICES="$gpu" python scripts/star_generate.py \
        --subject "$subject" --model-path "$MODEL_PATH" \
        --output "$STAR_DIR/$subject.jsonl" \
        --limit "$LIMIT" --num-samples "$NUM_SAMPLES" --max-keep "$MAX_KEEP" \
        --max-new-tokens 256 > "$OUT_DIR/$subject.star.log" 2>&1 || echo "[gpu $gpu] $subject generate FAILED"

      if [[ -s "$STAR_DIR/$subject.jsonl" ]]; then
        echo "[gpu $gpu] STAR $subject: train"
        CUDA_VISIBLE_DEVICES="$gpu" python scripts/train_expert.py \
          --subject "$subject" --model-path "$MODEL_PATH" \
          --sft "$STAR_DIR/$subject.jsonl" \
          --epochs 1 --batch-size 2 --grad-accum 2 --max-length 768 \
          --output-dir "$OUT_DIR/$subject" > "$OUT_DIR/$subject.train.log" 2>&1 \
          || echo "[gpu $gpu] $subject train FAILED"

        if [[ -f "$OUT_DIR/$subject/adapter_config.json" ]]; then
          echo "[gpu $gpu] STAR $subject: eval"
          HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="$gpu" python scripts/run_eval.py \
            --config configs/experiments/cot256.yaml \
            --subset data/eval_extended.jsonl \
            --model-path "$MODEL_PATH" \
            --adapter-path "$OUT_DIR/$subject" \
            --subject "$subject" \
            --run-dir "$OUT_DIR/eval_$subject" \
            --offline --overwrite > "$OUT_DIR/eval_$subject.log" 2>&1 \
            || echo "[gpu $gpu] $subject eval FAILED"
          python scripts/merge_shards.py --run-dir "$OUT_DIR/eval_$subject" \
            >> "$OUT_DIR/eval_$subject.log" 2>&1 || true
        fi
      fi
    done
  ) &
done
wait
echo "ALL DONE"
