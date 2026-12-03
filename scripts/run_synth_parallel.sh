#!/usr/bin/env bash
set -euo pipefail

CONFIG="${1:-configs/synth.yaml}"
NUM="${2:-2000}"
OUT_DIR="${3:-outputs/synth}"
BATCH_SIZE="${BATCH_SIZE:-8}"
MODEL_PATH="${MODEL_PATH:-}"
GPUS="${GPUS:-}"

SUBJECTS="$(python - "$CONFIG" <<'PY'
import sys
sys.path.insert(0, ".")
from ceval_eval.config import load_config
print(" ".join(load_config(sys.argv[1]).get("subjects", {}).keys()))
PY
)"
read -r -a SUBJECT_ARRAY <<< "$SUBJECTS"
if [[ ${#SUBJECT_ARRAY[@]} -eq 0 ]]; then
  echo "No subjects found in $CONFIG" >&2
  exit 1
fi

if [[ -n "$GPUS" ]]; then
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
  echo "No free GPUs (all have >4GB used). Set GPUS=\"0 1 ...\" to override." >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
echo "Subjects: ${SUBJECT_ARRAY[*]}"
echo "GPUs: ${GPU_ARRAY[*]} | per-subject=$NUM | batch=$BATCH_SIZE"

pids=()
for gi in "${!GPU_ARRAY[@]}"; do
  gpu="${GPU_ARRAY[$gi]}"
  (
    for ((si = gi; si < ${#SUBJECT_ARRAY[@]}; si += ${#GPU_ARRAY[@]})); do
      subject="${SUBJECT_ARRAY[$si]}"
      extra=()
      if [[ -n "$MODEL_PATH" ]]; then
        extra+=(--model-path "$MODEL_PATH")
      fi
      echo "[gpu $gpu] $subject -> $OUT_DIR/$subject.jsonl"
      CUDA_VISIBLE_DEVICES="$gpu" python scripts/synth_data.py \
        --config "$CONFIG" \
        --subject "$subject" \
        --num "$NUM" \
        --output "$OUT_DIR/$subject.jsonl" \
        --batch-size "$BATCH_SIZE" \
        ${SYNTH_EXTRA:-} \
        "${extra[@]}" > "$OUT_DIR/$subject.log" 2>&1 \
        || echo "[gpu $gpu] $subject FAILED (see $OUT_DIR/$subject.log)"
    done
  ) &
  pids+=("$!")
done

status=0
for pid in "${pids[@]}"; do
  wait "$pid" || status=1
done
if [[ "$status" -ne 0 ]]; then
  echo "At least one worker failed. Check $OUT_DIR/*.log" >&2
  exit "$status"
fi

echo "All subjects done. Next: python scripts/filter_synthetic.py --input-dir $OUT_DIR"
