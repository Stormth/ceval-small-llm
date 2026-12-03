from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path, write_jsonl  # noqa: E402

LETTERS = ("A", "B", "C", "D")


def balance_record(record: dict, seed: int) -> dict:
    options = record["options"]
    correct_text = options[record["answer"]]
    items = [(letter, options[letter]) for letter in LETTERS]
    rng = random.Random(f"{seed}:{record['sample_id']}")
    rng.shuffle(items)
    new_options = {LETTERS[index]: items[index][1] for index in range(len(items))}
    new_answer = next(
        LETTERS[index]
        for index in range(len(items))
        if items[index][1] == correct_text
    )
    return {**record, "options": new_options, "answer": new_answer}


def process(source: Path, target: Path, seed: int) -> dict:
    records = read_jsonl(source)
    balanced = [balance_record(record, seed) for record in records]
    write_jsonl(target, balanced)
    distribution = Counter(record["answer"] for record in balanced)
    return {
        "source": str(source),
        "target": str(target),
        "n": len(balanced),
        "answers": {letter: distribution.get(letter, 0) for letter in LETTERS},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Shuffle options and rebalance answer positions.")
    parser.add_argument("--input-dir", default="data/synthetic")
    parser.add_argument("--output-dir", default="data/synthetic")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    input_dir = resolve_path(args.input_dir)
    output_dir = resolve_path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    reports = []
    for split in ("train", "heldout"):
        source = input_dir / f"{split}.jsonl"
        if not source.exists():
            continue
        target = output_dir / f"{split}_balanced.jsonl"
        reports.append(process(source, target, args.seed))

    stats_path = output_dir / "balance_stats.json"
    stats_path.write_text(
        json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    print(f"Wrote {stats_path}")


if __name__ == "__main__":
    main()
