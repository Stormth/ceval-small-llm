"""Score C-Eval multiple-choice answers directly from next-token logits.

No text is generated, so every question gets an A/B/C/D answer by construction.
"""

import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO = Path(r"C:\Users\ly\Desktop\临时\ceval-small-llm")
SUBSET = REPO / "data" / "subset.jsonl"
SYSTEM = "你是一个严谨的中文考试答题助手。"
LETTERS = "ABCD"


def format_options(options):
    return "\n".join(f"{letter}. {options[letter]}" for letter in LETTERS)


def build_prompt(record, template):
    if template == "strict":
        head = (
            f"以下是中国关于{record['subject_cn']}考试的单项选择题。\n"
            "请阅读题目和四个选项，选出唯一正确的答案。\n"
            "只输出一个选项字母（A、B、C 或 D），不要输出解释，不要输出其他文字。\n\n"
        )
    else:
        head = (
            f"以下是中国关于{record['subject_cn']}考试的单项选择题，"
            "请选出其中的正确答案。\n\n"
        )
    return (
        head
        + f"{record['question']}\n"
        + f"{format_options(record['options'])}\n\n"
        + "答案："
    )


def candidate_ids(tokenizer):
    ids = {}
    for letter in LETTERS:
        variants = [letter, " " + letter, "　" + letter]
        found = []
        for variant in variants:
            encoded = tokenizer.encode(variant, add_special_tokens=False)
            if len(encoded) == 1:
                found.append(encoded[0])
        ids[letter] = sorted(set(found))
    return ids


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--template", choices=["baseline", "strict"], required=True)
    parser.add_argument("--run-dir", required=True)
    args = parser.parse_args()

    out_dir = REPO / args.run_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model_path, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path, dtype=torch.float16, local_files_only=True
    ).to("cuda").eval()
    letter_ids = candidate_ids(tokenizer)
    print("letter ids:", letter_ids)

    records = [json.loads(line) for line in SUBSET.open(encoding="utf-8")]
    rows = []
    started_all = time.perf_counter()

    with (out_dir / "per_question.jsonl").open("w", encoding="utf-8") as handle:
        for index, record in enumerate(records, 1):
            prompt = build_prompt(record, args.template)
            text = tokenizer.apply_chat_template(
                [{"role": "system", "content": SYSTEM},
                 {"role": "user", "content": prompt}],
                tokenize=False,
                add_generation_prompt=True,
            )
            inputs = tokenizer(text, return_tensors="pt").to("cuda")
            started = time.perf_counter()
            with torch.inference_mode():
                logits = model(**inputs).logits[0, -1].float()
            latency = time.perf_counter() - started

            scores = {
                letter: max(float(logits[token_id]) for token_id in letter_ids[letter])
                for letter in LETTERS
            }
            choice = max(scores, key=scores.get)
            row = {
                "sample_id": record["sample_id"],
                "subject": record["subject"],
                "reference": record["answer"],
                "extracted": choice,
                "correct": choice == record["answer"],
                "scores": {k: round(v, 4) for k, v in scores.items()},
                "latency_sec": latency,
                "prompt_template": args.template,
            }
            rows.append(row)
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
            if index % 25 == 0 or index == len(records):
                acc = sum(r["correct"] for r in rows) / len(rows)
                print(f"{index}/{len(records)} acc={acc:.1%}", flush=True)

    n = len(rows)
    correct = sum(r["correct"] for r in rows)
    per_subject = {}
    for subject in sorted({r["subject"] for r in rows}):
        subset = [r for r in rows if r["subject"] == subject]
        per_subject[subject] = {
            "n": len(subset),
            "correct": sum(r["correct"] for r in subset),
            "accuracy": sum(r["correct"] for r in subset) / len(subset),
        }

    summary = {
        "method": "logit_argmax",
        "template": args.template,
        "model": args.model_path,
        "n": n,
        "correct": correct,
        "accuracy": correct / n,
        "format_valid_rate": 1.0,
        "truncation_rate": 0.0,
        "avg_latency_sec": sum(r["latency_sec"] for r in rows) / n,
        "total_latency_sec": time.perf_counter() - started_all,
        "per_subject": per_subject,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md = [
        f"# Logit 打分（{args.template} 提示词）",
        "",
        f"- 模型：`{args.model_path}`",
        f"- 题数：{n}",
        f"- 准确率：**{summary['accuracy']:.2%}**（{correct}/{n}）",
        "- 格式有效率：**100%**（每道题强制取 A–D 的最大 logit）",
        f"- 平均耗时：{summary['avg_latency_sec']:.3f} s/题",
        "",
        "| 学科 | N | 准确率 |",
        "|---|---:|---:|",
    ]
    for subject, stats in per_subject.items():
        md.append(f"| {subject} | {stats['n']} | {stats['accuracy']:.2%} |")
    (out_dir / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_subject"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
