from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path, write_jsonl  # noqa: E402
from ceval_eval.model_runner import build_runner  # noqa: E402
from ceval_eval.parsing import parse_answer  # noqa: E402
from ceval_eval.prompts import build_cot_prompt  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="STaR-style rejection sampling for one subject.")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--sft", default="data/synthetic/train_balanced.jsonl")
    parser.add_argument("--model-path", default="models/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--output", required=True)
    parser.add_argument("--limit", type=int, default=400)
    parser.add_argument("--num-samples", type=int, default=3)
    parser.add_argument("--max-keep", type=int, default=2)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--system", default="你是一个严谨的中文考试答题助手。")
    args = parser.parse_args()

    records = [r for r in read_jsonl(args.sft) if r.get("subject") == args.subject][: args.limit]
    if not records:
        raise SystemExit(f"No records for {args.subject}")

    cfg = {
        "model": {
            "name_or_path": args.model_path,
            "local_path": args.model_path,
            "local_files_only": True,
            "device": "auto",
            "torch_dtype": "auto",
        },
        "generation": {
            "max_new_tokens": args.max_new_tokens,
            "do_sample": True,
            "temperature": args.temperature,
            "top_p": 0.9,
        },
        "runtime": {"mock": False},
    }
    runner = build_runner(cfg)

    accepted = []
    attempted = 0
    kept_questions = 0
    for record in records:
        prompt = build_cot_prompt(record)
        outputs = runner.generate([prompt], args.system, cfg["generation"], args.num_samples)[0]
        attempted += args.num_samples
        kept_here = 0
        for index, sample in enumerate(outputs):
            text = sample["text"]
            if parse_answer(text) != record["answer"]:
                continue
            accepted.append(
                {
                    "sample_id": f"star:{args.subject}:{record.get('sample_id', kept_questions)}:{index}",
                    "subject": args.subject,
                    "prompt": prompt,
                    "completion": text,
                    "reference": record["answer"],
                }
            )
            kept_here += 1
            if kept_here >= args.max_keep:
                break
        if kept_here:
            kept_questions += 1

    write_jsonl(args.output, accepted)
    print(
        f"[{args.subject}] questions={len(records)} accepted={len(accepted)} "
        f"accepted_questions={kept_questions} acceptance={len(accepted)/attempted:.2%}",
        flush=True,
    )


if __name__ == "__main__":
    main()
