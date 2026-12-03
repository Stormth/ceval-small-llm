#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

LOG="$ROOT/outputs/synth_v3/stage2.log"
exec >> "$LOG" 2>&1

echo "===== stage2 start $(date) ====="
echo "waiting for synthesis to finish..."
while pgrep -f "^python scripts/synth_data.py" >/dev/null 2>&1; do
  sleep 60
done
echo "synthesis finished $(date)"

python scripts/filter_synthetic.py --input-dir outputs/synth_v3 --output-dir data/synthetic_v3
python scripts/balance_options.py --input-dir data/synthetic_v3 --output-dir data/synthetic_v3
python scripts/build_sft_data.py --input data/synthetic_v3/train_balanced.jsonl --output data/synthetic_v3/sft_train.jsonl

echo "training 8 experts (4 epochs) $(date)"
SFT_PATH=data/synthetic_v3/sft_train.jsonl \
  HELDOUT_PATH=data/synthetic_v3/heldout_balanced.jsonl \
  bash scripts/run_train_experts.sh outputs/experts_v3 4

echo "===== stage2 done $(date) ====="
