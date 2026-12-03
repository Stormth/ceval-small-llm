#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OUT_DIR="${1:-outputs/experts_full}"
EPOCHS="${2:-2}"
MODEL_PATH="${MODEL_PATH:-/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306}"
SFT_PATH="${SFT_PATH:-data/synthetic/sft_train.jsonl}"
VOTE_RUN="${VOTE_RUN:-outputs/_demo_1p5b/exp04_vote3}"
STRICT_RUN="${STRICT_RUN:-outputs/_demo_1p5b/exp01_strict_prompt}"
BASELINE_RUN="${BASELINE_RUN:-outputs/_demo_1p5b/exp00_baseline_1p5b}"

SUBJECTS=(
  accountant
  college_economics
  college_programming
  electrical_engineer
  art_studies
  teacher_qualification
  environmental_impact_assessment_engineer
  civil_servant
)

if [[ -n "${GPUS:-}" ]]; then
  read -r -a GPU_ARRAY <<< "$GPUS"
else
  mapfile -t GPU_ARRAY < <(python - <<'PY'
import subprocess
out = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader,nounits"],
    text=True,
)
free = [
    line.split(",")[0].strip()
    for line in out.strip().splitlines()
    if int(line.split(",")[1]) < 4096
]
print("\n".join(free))
PY
)
fi
if [[ ${#GPU_ARRAY[@]} -eq 0 ]]; then
  echo "No free GPUs. Set GPUS=\"0 1 ...\" to override." >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
echo "OUT_DIR=$OUT_DIR epochs=$EPOCHS model=$MODEL_PATH"
echo "GPUs: ${GPU_ARRAY[*]}"

for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECTS[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECTS[$si]}"
      log="$OUT_DIR/$subject.log"
      echo "[gpu $gpu] full-ft $subject -> $OUT_DIR/$subject"
      CUDA_VISIBLE_DEVICES="$gpu" python scripts/train_expert.py \
        --subject "$subject" \
        --model-path "$MODEL_PATH" \
        --sft "$SFT_PATH" \
        --full-finetune \
        --epochs "$EPOCHS" \
        --batch-size 1 \
        --grad-accum 4 \
        --lr 2e-5 \
        --max-length 512 \
        --output-dir "$OUT_DIR/$subject" > "$log" 2>&1 \
        || echo "[gpu $gpu] $subject FAILED (see $log)"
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
      if [[ ! -f "$OUT_DIR/$subject/config.json" ]]; then
        continue
      fi
      echo "[gpu $gpu] eval $subject"
      HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="$gpu" python scripts/run_eval.py \
        --config configs/experiments/exp1_strict_prompt.yaml \
        --model-path "$OUT_DIR/$subject" \
        --subject "$subject" \
        --run-dir "$OUT_DIR/eval_$subject" \
        --offline --overwrite > "$OUT_DIR/eval_$subject.log" 2>&1 \
        || echo "[gpu $gpu] eval $subject FAILED"
      python scripts/merge_shards.py --run-dir "$OUT_DIR/eval_$subject" \
        >> "$OUT_DIR/eval_$subject.log" 2>&1 || true
    done
  ) &
done
wait
echo "EVAL DONE"

python scripts/summarize_routing.py --experts-dir "$OUT_DIR" \
  --strict-run "$STRICT_RUN" --vote5-run "$VOTE_RUN" --baseline-run "$BASELINE_RUN" \
  --output "$OUT_DIR/summary_routed.md" > "$OUT_DIR/summary.log" 2>&1 || true
echo "ALL DONE"
