#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OUT_DIR="${1:-outputs/experts_group_n}"
EPOCHS="${2:-2}"
MODEL_PATH="${MODEL_PATH:-models/Qwen2.5-0.5B-Instruct}"
SFT_PATH="${SFT_PATH:-data/synthetic/sft_train.jsonl}"
HELDOUT_PATH="${HELDOUT_PATH:-data/synthetic/heldout_balanced.jsonl}"
BATCH_SIZE="${BATCH_SIZE:-4}"
GRAD_ACCUM="${GRAD_ACCUM:-2}"
STRICT_RUN="${STRICT_RUN:-outputs/exp01_strict_prompt}"
VOTE_RUN="${VOTE_RUN:-outputs/abl_vote5}"
BASELINE_RUN="${BASELINE_RUN:-outputs/exp00_baseline}"
EXPERT_GROUPS="${EXPERT_GROUPS:?set EXPERT_GROUPS='g1=s1,s2;g2=s3,s4;g3=s5,s6'}"

IFS=';' read -r -a ENTRIES <<< "$EXPERT_GROUPS"
NAMES=()
SUBJECT_CSVS=()
for entry in "${ENTRIES[@]}"; do
  NAMES+=("${entry%%=*}")
  SUBJECT_CSVS+=("${entry#*=}")
done

if [[ -n "${GPUS:-}" ]]; then
  read -r -a GPU_ARRAY <<< "$GPUS"
else
  mapfile -t GPU_ARRAY < <(python - <<'PY'
import subprocess
out = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader,nounits"],
    text=True,
)
print("\n".join(line.split(",")[0].strip() for line in out.strip().splitlines() if int(line.split(",")[1]) < 4096))
PY
)
fi
if [[ ${#GPU_ARRAY[@]} -eq 0 ]]; then
  echo "No free GPUs" >&2; exit 1
fi

mkdir -p "$OUT_DIR"
echo "OUT_DIR=$OUT_DIR epochs=$EPOCHS groups=$EXPERT_GROUPS"
echo "GPUs: ${GPU_ARRAY[*]}"

pids=()
for i in "${!NAMES[@]}"; do
  name="${NAMES[$i]}"
  subs="${SUBJECT_CSVS[$i]}"
  gpu="${GPU_ARRAY[$((i % ${#GPU_ARRAY[@]}))]}"
  echo "[gpu $gpu] train $name ($subs)"
  (
    CUDA_VISIBLE_DEVICES="$gpu" python scripts/train_expert.py \
      --subject "$name" \
      --train-subjects "$subs" \
      --model-path "$MODEL_PATH" \
      --sft "$SFT_PATH" \
      --heldout "$HELDOUT_PATH" \
      --epochs "$EPOCHS" \
      --batch-size "$BATCH_SIZE" \
      --grad-accum "$GRAD_ACCUM" \
      --max-length 512 \
      --select-best \
      --eval-heldout-n 200 \
      --output-dir "$OUT_DIR/$name" > "$OUT_DIR/$name.log" 2>&1 \
      || echo "[gpu $gpu] $name FAILED"
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
echo "TRAINING DONE"

ALL_SUBJECTS=()
for csv in "${SUBJECT_CSVS[@]}"; do
  IFS=',' read -r -a parts <<< "$csv"
  ALL_SUBJECTS+=("${parts[@]}")
done

idx=0
pids=()
for subject in "${ALL_SUBJECTS[@]}"; do
  group=""
  for i in "${!NAMES[@]}"; do
    if [[ ",${SUBJECT_CSVS[$i]}," == *",$subject,"* ]]; then
      group="${NAMES[$i]}"; break
    fi
  done
  if [[ -z "$group" || ! -f "$OUT_DIR/$group/adapter_config.json" ]]; then
    echo "skip $subject (no adapter for $group)"
    continue
  fi
  gpu="${GPU_ARRAY[$((idx % ${#GPU_ARRAY[@]}))]}"
  idx=$((idx + 1))
  (
    echo "[gpu $gpu] eval $subject via $group"
    HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="$gpu" python scripts/run_eval.py \
      --config configs/experiments/exp1_strict_prompt.yaml \
      --model-path "$MODEL_PATH" \
      --adapter-path "$OUT_DIR/$group" \
      --subject "$subject" \
      --run-dir "$OUT_DIR/eval_$subject" \
      --offline --overwrite > "$OUT_DIR/eval_$subject.log" 2>&1
    python scripts/merge_shards.py --run-dir "$OUT_DIR/eval_$subject" >> "$OUT_DIR/eval_$subject.log" 2>&1 || true
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
echo "EVAL DONE"

python scripts/summarize_routing.py --experts-dir "$OUT_DIR" \
  --strict-run "$STRICT_RUN" --vote5-run "$VOTE_RUN" --baseline-run "$BASELINE_RUN" \
  --output "$OUT_DIR/summary_routed.md" > "$OUT_DIR/summary.log" 2>&1 || true
echo "ALL DONE"
