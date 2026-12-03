#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OUT_DIR="${1:-outputs/experts_1p5b_cot}"
EPOCHS="${2:-2}"
MODEL_PATH="${MODEL_PATH:-/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306}"
SFT_PATH="${SFT_PATH:-data/synthetic/sft_train_cot.jsonl}"
CONFIG="${CONFIG:-configs/experiments/cot.yaml}"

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

mkdir -p "$OUT_DIR"

for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECTS[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECTS[$si]}"
      echo "[gpu $gpu] cot-train $subject"
      CUDA_VISIBLE_DEVICES="$gpu" python scripts/train_expert.py \
        --subject "$subject" \
        --model-path "$MODEL_PATH" \
        --sft "$SFT_PATH" \
        --epochs "$EPOCHS" \
        --batch-size 2 \
        --grad-accum 2 \
        --max-length 512 \
        --output-dir "$OUT_DIR/$subject" > "$OUT_DIR/$subject.log" 2>&1 \
        || echo "[gpu $gpu] $subject FAILED"
    done
  ) &
done
wait
echo "TRAINING DONE"

for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECTS[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECTS[$si]}"
      [[ -f "$OUT_DIR/$subject/adapter_config.json" ]] || continue
      HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="$gpu" python scripts/run_eval.py \
        --config "$CONFIG" \
        --model-path "$MODEL_PATH" \
        --adapter-path "$OUT_DIR/$subject" \
        --subject "$subject" \
        --run-dir "$OUT_DIR/eval_$subject" \
        --offline --overwrite > "$OUT_DIR/eval_$subject.log" 2>&1 \
        || echo "[gpu $gpu] eval $subject FAILED"
      python scripts/merge_shards.py --run-dir "$OUT_DIR/eval_$subject" >> "$OUT_DIR/eval_$subject.log" 2>&1 || true
    done
  ) &
done
wait
echo "EVAL DONE"

python scripts/summarize_routing.py --experts-dir "$OUT_DIR" \
  --strict-run outputs/_demo_1p5b/exp01_strict_prompt \
  --vote5-run outputs/_demo_1p5b/exp04_vote3 \
  --baseline-run outputs/_demo_1p5b/exp00_baseline_1p5b \
  --output "$OUT_DIR/summary_routed.md" > "$OUT_DIR/summary.log" 2>&1 || true
echo "ALL DONE"
