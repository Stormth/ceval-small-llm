from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path, write_jsonl  # noqa: E402
from ceval_eval.prompts import build_cot_prompt, build_strict_prompt  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert synthetic MCQs into SFT prompt/completion pairs.")
    parser.add_argument("--input", default="data/synthetic/train_balanced.jsonl")
    parser.add_argument("--output", default="data/synthetic/sft_train.jsonl")
    parser.add_argument("--template", choices=["strict", "cot"], default="strict")
    args = parser.parse_args()

    records = read_jsonl(args.input)
    output = []
    for record in records:
        if args.template == "strict":
            prompt = build_strict_prompt(record)
            completion = record["answer"]
        else:
            prompt = build_cot_prompt(record)
            explanation = str(record.get("explanation", "")).strip()
            if explanation:
                completion = f"解析：{explanation}\n答案：{record['answer']}"
            else:
                completion = f"答案：{record['answer']}"
        output.append(
            {
                "sample_id": record["sample_id"],
                "subject": record["subject"],
                "prompt": prompt,
                "completion": completion,
                "text": prompt + completion,
                "reference": record["answer"],
            }
        )

    target = resolve_path(args.output)
    write_jsonl(target, output)
    print(f"Wrote {len(output)} SFT records -> {target}")
    subjects = {}
    for row in output:
        subjects[row["subject"]] = subjects.get(row["subject"], 0) + 1
    print(subjects)


if __name__ == "__main__":
    main()
