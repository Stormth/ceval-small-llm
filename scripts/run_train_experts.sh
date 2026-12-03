#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OUT_DIR="${1:-outputs/experts3}"
EPOCHS="${2:-3}"
HELDOUT_N="${HELDOUT_N:-150}"
SFT_PATH="${SFT_PATH:-data/synthetic/sft_train.jsonl}"
HELDOUT_PATH="${HELDOUT_PATH:-data/synthetic/heldout_balanced.jsonl}"
MODEL_PATH="${MODEL_PATH:-models/Qwen2.5-0.5B-Instruct}"
STRICT_RUN="${STRICT_RUN:-outputs/exp01_strict_prompt}"
VOTE5_RUN="${VOTE5_RUN:-outputs/abl_vote5}"
BASELINE_RUN="${BASELINE_RUN:-outputs/exp00_baseline}"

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
echo "OUT_DIR=$OUT_DIR epochs=$EPOCHS heldout_n=$HELDOUT_N"
echo "GPUs: ${GPU_ARRAY[*]}"

for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECTS[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECTS[$si]}"
      log="$OUT_DIR/$subject.log"
      echo "[gpu $gpu] train $subject -> $OUT_DIR/$subject"
      CUDA_VISIBLE_DEVICES="$gpu" python scripts/train_expert.py \
        --subject "$subject" \
        --model-path "$MODEL_PATH" \
        --sft "$SFT_PATH" \
        --heldout "$HELDOUT_PATH" \
        --epochs "$EPOCHS" \
        --batch-size 2 \
        --grad-accum 2 \
        --max-length 512 \
        --select-best \
        --eval-heldout-n "$HELDOUT_N" \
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
      if [[ ! -f "$OUT_DIR/$subject/adapter_config.json" ]]; then
        continue
      fi
      echo "[gpu $gpu] eval $subject"
      HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="$gpu" python scripts/run_eval.py \
        --config configs/experiments/exp1_strict_prompt.yaml \
        --model-path "$MODEL_PATH" \
        --adapter-path "$OUT_DIR/$subject" \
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
  --strict-run "$STRICT_RUN" --vote5-run "$VOTE5_RUN" --baseline-run "$BASELINE_RUN" \
  --output "$OUT_DIR/summary_routed.md" > "$OUT_DIR/summary.log" 2>&1 || true
echo "ALL DONE"
