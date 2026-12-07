"""用 parsing_v2 对已有 per_question 结果重新打分，不重跑模型。"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.parsing_v2 import parse_answer_v2  # noqa: E402

parser = argparse.ArgumentParser(description="Rescore existing runs with parsing_v2.")
parser.add_argument("--run-dir", action="append", default=None,
                    help="Run directory (or per_question file). Repeatable.")
parser.add_argument("--output-dir", default=None,
                    help="Where to write summary.md/json; default outputs/rescore_v2")
args = parser.parse_args()

if args.run_dir:
    RUNS = {}
    for value in args.run_dir:
        path = Path(value)
        if not path.is_absolute():
            path = ROOT / path
        if path.is_file():
            candidate = path
        else:
            files = sorted(path.glob("per_question*.jsonl"))
            if not files:
                print(f"[skip] {path}: no per_question*.jsonl")
                continue
            candidate = files[0]
        label = path.name if path.is_dir() else path.parent.name
        RUNS[label] = str(candidate)
else:
    RUNS = {
        "0.5B baseline": "ly相关/0.5B/baseline/per_question.shard-000.jsonl",
        "0.5B baseline 256": "outputs/suite_0p5b_256/baseline/per_question.shard-000.jsonl",
        "0.5B fewshot3 256": "outputs/suite_0p5b_256/fewshot3/per_question.shard-000.jsonl",
        "0.5B strict": "ly相关/0.5B/strict/per_question.shard-000.jsonl",
        "1.5B baseline": "ly相关/1.5B/baseline/per_question.shard-000.jsonl",
        "1.5B baseline 256": "outputs/maxtok_1p5b_256/per_question.shard-000.jsonl",
        "1.5B strict": "ly相关/1.5B/strict/per_question.shard-000.jsonl",
        "1.5B fewshot3": "ly相关/1.5B/fewshot3/per_question.shard-000.jsonl",
        "1.5B selfcheck": "ly相关/1.5B/selfcheck/per_question.shard-000.jsonl",
    }

OUT = Path(args.output_dir) if args.output_dir else ROOT / "outputs" / "rescore_v2"
if not OUT.is_absolute():
    OUT = ROOT / OUT
OUT.mkdir(parents=True, exist_ok=True)

rows_out = []
examples = []

for label, rel in RUNS.items():
    path = ROOT / rel
    if not path.exists():
        print(f"[skip] {label}: {path} not found")
        continue
    rows = [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]
    stats = {
        "label": label,
        "n": len(rows),
        "old_valid": 0,
        "new_valid": 0,
        "old_correct": 0,
        "new_correct": 0,
        "fixed": 0,
        "broken": 0,
        "newly_valid": 0,
        "newly_valid_wrong": 0,
        "still_invalid": 0,
        "still_invalid_truncated": 0,
    }
    for row in rows:
        text = row.get("raw_output") or ""
        if not text and row.get("raw_outputs"):
            text = row["raw_outputs"][-1]
        new = parse_answer_v2(text, row.get("options"))
        ref = row["reference"]
        old = row.get("extracted")
        old_ok = bool(row.get("correct"))
        new_ok = new == ref

        stats["old_valid"] += old is not None
        stats["new_valid"] += new is not None
        stats["old_correct"] += old_ok
        stats["new_correct"] += new_ok
        stats["fixed"] += (not old_ok) and new_ok
        stats["broken"] += old_ok and (not new_ok)
        stats["newly_valid"] += (old is None) and (new is not None)
        stats["newly_valid_wrong"] += (old is None) and (new is not None) and (not new_ok)
        if new is None:
            stats["still_invalid"] += 1
            stats["still_invalid_truncated"] += bool(row.get("truncated"))
        if (old is None) and (new is not None) and new_ok:
            examples.append(
                {
                    "run": label,
                    "sample_id": row["sample_id"],
                    "old": old,
                    "new": new,
                    "reference": ref,
                    "text": text[-160:].replace("\n", " | "),
                }
            )
    stats["old_acc"] = stats["old_correct"] / stats["n"]
    stats["new_acc"] = stats["new_correct"] / stats["n"]
    stats["old_valid_rate"] = stats["old_valid"] / stats["n"]
    stats["new_valid_rate"] = stats["new_valid"] / stats["n"]
    rows_out.append(stats)

lines = [
    "# parsing_v2 重打分",
    "",
    "同一批 raw_output，只换解析器；模型没有重跑。",
    "",
    "| 运行 | n | 旧有效 | 新有效 | 旧正确 | 新正确 | 旧 acc | 新 acc | 修正 | 改错 | 仍无效 |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for s in rows_out:
    lines.append(
        f"| {s['label']} | {s['n']} | {s['old_valid']} | {s['new_valid']} | "
        f"{s['old_correct']} | {s['new_correct']} | {s['old_acc']:.1%} | {s['new_acc']:.1%} | "
        f"{s['fixed']} | {s['broken']} | {s['still_invalid']} |"
    )
lines += [
    "",
    "说明：修正 = 旧判错、新判对；改错 = 旧判对、新判错。",
    "",
    "## 被新解析器救回的样例",
    "",
    "| 运行 | sample_id | 参考答案 | 新抽取 | 输出结尾 |",
    "|---|---|---|---|---|",
]
for e in examples[:20]:
    lines.append(
        f"| {e['run']} | {e['sample_id']} | {e['reference']} | {e['new']} | `{e['text']}` |"
    )
lines.append("")

OUT.joinpath("summary.md").write_text("\n".join(lines), encoding="utf-8")
OUT.joinpath("summary.json").write_text(
    json.dumps({"runs": rows_out, "examples": examples}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print("\n".join(lines[:20]))
print(f"wrote {OUT}")
