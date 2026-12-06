"""Analyze why the C-Eval baseline accuracy is low. Reads only the run output."""

import json
import re
from collections import Counter
from pathlib import Path

RUN = Path(r"C:\Users\ly\Desktop\临时\ceval-small-llm\outputs\real_baseline_200\per_question.shard-000.jsonl")
OUT = Path(r"C:\Users\ly\Desktop\临时\gpu_probe\accuracy_report.txt")

rows = [json.loads(line) for line in RUN.open(encoding="utf-8")]
n = len(rows)
valid = [r for r in rows if r["format_valid"]]
invalid = [r for r in rows if not r["format_valid"]]
trunc = [r for r in rows if r["truncated"]]
correct = sum(r["correct"] for r in rows)
line = []


def add(text=""):
    line.append(text)


add("=== overall ===")
add(f"total={n} correct={correct} accuracy={correct / n:.1%}")
add(f"format_valid={len(valid)} ({len(valid) / n:.1%})  invalid={len(invalid)}  truncated={len(trunc)} ({len(trunc) / n:.1%})")
add(f"accuracy among valid = {sum(r['correct'] for r in valid)}/{len(valid)} = {sum(r['correct'] for r in valid) / len(valid):.1%}")
add(f"truncated and invalid = {sum(1 for r in trunc if not r['format_valid'])}/{len(trunc)}")
add(f"truncated but still valid = {sum(1 for r in trunc if r['format_valid'])}")
add(f"accuracy if truncated were excluded = {correct}/{n - len(trunc)} = {correct / (n - len(trunc)):.1%}")
add()
add("=== parsed letters ===")
add(f"extracted (valid only): {dict(Counter(r['extracted'] for r in valid))}")
add(f"reference (valid only): {dict(Counter(r['reference'] for r in valid))}")
add(f"reference (all):        {dict(Counter(r['reference'] for r in rows))}")
add()

pat_ans = re.compile(r"(?:最终答案|正确答案|答案)\s*(?:是|为|选|选择)?\s*:?\s*([ABCD])\b")
pat_sel = re.compile(r"(?:选择|选)\s*([ABCD])\b")
pat_line = re.compile(r"^\s*([ABCD])\s*[。.)）]?\s*$")

recover = 0
rescore = 0
any_letter = 0
for r in rows:
    text = r["raw_outputs"][0]
    matches = pat_ans.findall(text) + pat_sel.findall(text)
    if matches:
        any_letter += 1
        if not r["format_valid"]:
            recover += 1
        if matches[-1] == r["reference"]:
            rescore += 1
    else:
        last = [ln for ln in text.replace("\r\n", "\n").split("\n") if ln.strip()]
        if last and pat_line.search(last[-1]):
            any_letter += 1

add("=== where the loss comes from ===")
add(f"invalid rows that contain an answer-like pattern anywhere: {recover}/{len(invalid)}")
add(f"rows with any answer-like pattern anywhere: {any_letter}/{n}")
add(f"approximate rescore by taking the last pattern anywhere: acc={rescore / n:.1%}")
add()


def show(title, examples, limit):
    add(f"--- {title} ---")
    for r in examples[:limit]:
        text = r["raw_outputs"][0].replace("\r\n", "\n").replace("\n", " | ")
        add(f"[{r['sample_id']}] ref={r['reference']} extracted={r['extracted']} trunc={r['truncated']} tokens={r['output_tokens']}")
        add(f"  ...{text[-220:]}")
    add()


show("invalid, not truncated", [r for r in invalid if not r["truncated"]], 6)
show("truncated", trunc, 5)
show("valid but wrong", [r for r in valid if not r["correct"]], 5)
show("valid and correct", [r for r in valid if r["correct"]], 3)

OUT.write_text("\n".join(line), encoding="utf-8")
print(f"wrote {OUT}")
