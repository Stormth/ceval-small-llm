from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path  # noqa: E402
from scripts.train_expert import evaluate_checkpoint  # noqa: E402


def normalize_question(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", str(text)).lower()


def main() -> None:
    parser = argparse.ArgumentParser(description="Select the best expert per subject on a merged heldout set.")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--candidate", action="append", required=True, help="name=adapter_path")
    parser.add_argument("--heldout", action="append", required=True)
    parser.add_argument("--model-path", default="models/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--system", default="你是一个严谨的中文考试答题助手。")
    parser.add_argument("--max-heldout", type=int, default=300)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    records: dict[str, dict] = {}
    for path in args.heldout:
        for record in read_jsonl(path):
            if record.get("subject") != args.subject:
                continue
            key = normalize_question(record["question"])
            records.setdefault(key, record)
    selected = sorted(
        records.values(),
        key=lambda row: hashlib.sha1(str(row.get("sample_id", "")).encode()).hexdigest(),
    )[: args.max_heldout]
    if not selected:
        raise SystemExit(f"No heldout records for {args.subject}")

    candidates = []
    for item in args.candidate:
        name, path = item.split("=", 1)
        candidates.append((name, resolve_path(path)))

    results = {}
    best_name = None
    best_acc = -1.0
    for name, adapter_path in candidates:
        try:
            accuracy = evaluate_checkpoint(
                str(resolve_path(args.model_path)), adapter_path, selected, args.system
            )
        except Exception as exc:
            results[name] = {"path": str(adapter_path), "error": repr(exc)}
            continue
        results[name] = {"path": str(adapter_path), "accuracy": accuracy}
        print(f"[{args.subject}] {name} heldout_acc={accuracy:.3f}", flush=True)
        if accuracy > best_acc:
            best_acc = accuracy
            best_name = name

    payload = {
        "subject": args.subject,
        "n_heldout": len(selected),
        "candidates": results,
        "best": best_name,
        "best_path": results.get(best_name, {}).get("path") if best_name else None,
        "best_accuracy": best_acc,
    }
    output = resolve_path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[{args.subject}] best={best_name} acc={best_acc:.3f} -> {output}", flush=True)


if __name__ == "__main__":
    main()
