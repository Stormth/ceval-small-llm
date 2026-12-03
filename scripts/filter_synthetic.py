from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import file_sha256, read_jsonl, resolve_path, write_jsonl  # noqa: E402


def normalize_question(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", str(text)).lower()


def char_ngrams(text: str, n: int = 3) -> set[str]:
    normalized = normalize_question(text)
    if len(normalized) <= n:
        return {normalized} if normalized else set()
    return {normalized[i : i + n] for i in range(len(normalized) - n + 1)}


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def valid_record(record: dict) -> bool:
    options = record.get("options")
    if not isinstance(options, dict) or set(options) != {"A", "B", "C", "D"}:
        return False
    if any(not str(value).strip() for value in options.values()):
        return False
    if len({str(value).strip() for value in options.values()}) < 4:
        return False
    if record.get("answer") not in {"A", "B", "C", "D"}:
        return False
    return bool(str(record.get("question", "")).strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate, dedup and split synthetic MCQs.")
    parser.add_argument("--input-dir", default="outputs/synth")
    parser.add_argument("--subset", default="data/subset.jsonl")
    parser.add_argument("--output-dir", default="data/synthetic")
    parser.add_argument("--heldout-fraction", type=float, default=0.1)
    parser.add_argument("--ngram-threshold", type=float, default=0.7)
    args = parser.parse_args()

    input_dir = resolve_path(args.input_dir)
    if not input_dir.exists():
        raise SystemExit(f"Input dir not found: {input_dir}")
    files = sorted(path for path in input_dir.glob("*.jsonl"))
    if not files:
        raise SystemExit(f"No *.jsonl under {input_dir}")

    subset = read_jsonl(args.subset)
    subset_questions = {normalize_question(row["question"]) for row in subset}
    subset_ngrams: dict[str, list[set[str]]] = defaultdict(list)
    for row in subset:
        subset_ngrams[row["subject"]].append(char_ngrams(row["question"]))

    seen: set[str] = set()
    train: list[dict] = []
    heldout: list[dict] = []
    dropped = Counter()
    per_subject: dict[str, dict] = defaultdict(
        lambda: {"read": 0, "kept": 0, "train": 0, "heldout": 0, "answers": Counter()}
    )

    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            subject = str(record.get("subject", "unknown"))
            stats = per_subject[subject]
            stats["read"] += 1
            if not valid_record(record):
                dropped["invalid"] += 1
                continue
            key = normalize_question(record["question"])
            if key in seen:
                dropped["duplicate"] += 1
                continue
            if key in subset_questions:
                dropped["subset_overlap"] += 1
                continue
            ngrams = char_ngrams(record["question"])
            overlap = max(
                (jaccard(ngrams, candidate) for candidate in subset_ngrams.get(subject, [])),
                default=0.0,
            )
            if overlap >= args.ngram_threshold:
                dropped["subset_overlap"] += 1
                continue
            seen.add(key)
            stats["kept"] += 1
            stats["answers"][record["answer"]] += 1
            digest = int(hashlib.sha256(str(record["sample_id"]).encode()).hexdigest(), 16)
            if (digest % 1000) < int(args.heldout_fraction * 1000):
                heldout.append(record)
                stats["heldout"] += 1
            else:
                train.append(record)
                stats["train"] += 1

    output_dir = resolve_path(args.output_dir)
    write_jsonl(output_dir / "train.jsonl", train)
    write_jsonl(output_dir / "heldout.jsonl", heldout)

    stats_payload = {
        "input_dir": str(input_dir),
        "input_files": [str(path.name) for path in files],
        "subset_path": str(args.subset),
        "subset_sha256": file_sha256(args.subset),
        "total_read": sum(item["read"] for item in per_subject.values()),
        "kept": len(train) + len(heldout),
        "train": len(train),
        "heldout": len(heldout),
        "dropped": dict(dropped),
        "ngram_threshold": args.ngram_threshold,
        "heldout_fraction": args.heldout_fraction,
        "per_subject": {
            subject: {
                **{k: v for k, v in item.items() if k != "answers"},
                "answers": dict(sorted(item["answers"].items())),
            }
            for subject, item in sorted(per_subject.items())
        },
    }
    stats_path = output_dir / "stats.json"
    stats_path.write_text(
        json.dumps(stats_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(stats_payload, ensure_ascii=False, indent=2))
    print(f"Wrote {len(train)} train, {len(heldout)} heldout -> {output_dir}")
    print(f"Wrote {stats_path}")


if __name__ == "__main__":
    main()
