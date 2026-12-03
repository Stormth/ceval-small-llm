from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import normalize_row, read_jsonl, resolve_path, write_jsonl  # noqa: E402

SUBJECTS = [
    "college_economics",
    "accountant",
    "college_programming",
    "electrical_engineer",
    "art_studies",
    "teacher_qualification",
    "environmental_impact_assessment_engineer",
    "civil_servant",
]


def normalize(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", str(text)).lower()


def ngrams(text: str, n: int = 3) -> set[str]:
    normalized = normalize(text)
    if len(normalized) <= n:
        return {normalized} if normalized else set()
    return {normalized[i : i + n] for i in range(len(normalized) - n + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a larger clean C-Eval val eval set.")
    parser.add_argument("--output", default="data/eval_extended.jsonl")
    parser.add_argument("--threshold", type=float, default=0.7)
    parser.add_argument(
        "--synthetic", action="append", default=None,
        help="synthetic train jsonl used to exclude leakage",
    )
    args = parser.parse_args()

    from datasets import load_dataset

    synthetic_files = args.synthetic or [
        "data/synthetic/train_balanced.jsonl",
        "data/synthetic_v3/train_balanced.jsonl",
    ]
    synthetic_exact: dict[str, set[str]] = defaultdict(set)
    synthetic_ngrams: dict[str, list[set[str]]] = defaultdict(list)
    for path in synthetic_files:
        resolved = resolve_path(path)
        if not resolved.exists():
            continue
        for record in read_jsonl(resolved):
            subject = record["subject"]
            synthetic_exact[subject].add(normalize(record["question"]))
            synthetic_ngrams[subject].append(ngrams(record["question"]))

    kept = []
    stats = {}
    for subject in SUBJECTS:
        dataset = load_dataset("ceval/ceval-exam", subject, split="val")
        total = 0
        dropped = 0
        subject_kept = 0
        for row in dataset:
            total += 1
            record = normalize_row(subject, "val", dict(row))
            key = normalize(record["question"])
            if key in synthetic_exact.get(subject, set()):
                dropped += 1
                continue
            overlap = max(
                (jaccard(ngrams(record["question"]), cand) for cand in synthetic_ngrams.get(subject, [])),
                default=0.0,
            )
            if overlap >= args.threshold:
                dropped += 1
                continue
            kept.append(record)
            subject_kept += 1
        stats[subject] = {"val_total": total, "kept": subject_kept, "dropped_overlap": dropped}

    write_jsonl(args.output, kept)
    manifest = {
        "output": str(resolve_path(args.output)),
        "threshold": args.threshold,
        "total": len(kept),
        "subjects": stats,
    }
    manifest_path = resolve_path(args.output).with_suffix(".manifest.json")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
