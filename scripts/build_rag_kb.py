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

from ceval_eval.data import read_jsonl, resolve_path, write_jsonl  # noqa: E402


def normalize(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", str(text)).lower()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build per-subject RAG knowledge base from synthetic data.")
    parser.add_argument(
        "--input",
        action="append",
        default=None,
        help="synthetic train jsonl (repeatable)",
    )
    parser.add_argument("--output-dir", default="data/rag")
    parser.add_argument("--text-mode", choices=["qa", "explanation"], default="qa")
    args = parser.parse_args()

    inputs = args.input or [
        "data/synthetic/train_balanced.jsonl",
        "data/synthetic_v3/train_balanced.jsonl",
    ]
    grouped: dict[str, dict[str, dict]] = defaultdict(dict)
    for path in inputs:
        resolved = resolve_path(path)
        if not resolved.exists():
            print(f"skip missing {resolved}")
            continue
        for record in read_jsonl(resolved):
            subject = record["subject"]
            key = normalize(record["question"])
            if key in grouped[subject]:
                continue
            topic = str(record.get("topic", "")).strip()
            explanation = str(record.get("explanation", "")).strip()
            if args.text_mode == "explanation":
                text = f"{topic}。{explanation}".strip()
            else:
                text = f"{topic}。{record['question']} {explanation}".strip()
            grouped[subject][key] = {
                "subject": subject,
                "topic": topic,
                "text": text,
            }

    output_dir = resolve_path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stats = {}
    for subject, docs in sorted(grouped.items()):
        rows = [
            {"doc_id": f"{subject}:{index}", **doc}
            for index, doc in enumerate(docs.values())
        ]
        write_jsonl(output_dir / f"{subject}.jsonl", rows)
        stats[subject] = len(rows)
    (output_dir / "stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
