from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl  # noqa: E402
from ceval_eval.parsing import parse_answer  # noqa: E402

_FULLWIDTH = str.maketrans({"Ａ": "A", "Ｂ": "B", "Ｃ": "C", "Ｄ": "D", "：": ":"})
_ALT_PATTERNS = [
    re.compile(r"(?:最终答案|正确答案|答案)\s*(?:是|为|选|选择)?\s*:?\s*([ABCD])"),
    re.compile(r"^\s*([ABCD])\s*[.、。)）]", re.MULTILINE),
    re.compile(r"^\s*([ABCD])\s*$", re.MULTILINE),
    re.compile(r"选项\s*([ABCD])"),
]


def alt_parse(text: str) -> str | None:
    if not text:
        return None
    normalized = text.translate(_FULLWIDTH)
    for pattern in _ALT_PATTERNS:
        match = pattern.search(normalized)
        if match:
            return match.group(1).upper()
    return None


def load_run(run_dir: Path) -> list[dict]:
    return read_jsonl(run_dir / "per_question.jsonl")


def mcnemar(broken: int, fixed: int) -> tuple[float, float]:
    discordant = broken + fixed
    if discordant == 0:
        return 0.0, 1.0
    statistic = (abs(broken - fixed) - 1) ** 2 / discordant
    p_value = math.erfc(math.sqrt(statistic / 2.0))
    return statistic, p_value


def main() -> None:
    parser = argparse.ArgumentParser(description="Re-score raw outputs with an alternate parser and run McNemar tests.")
    parser.add_argument("--outputs-dir", default="outputs")
    parser.add_argument("--baseline", default="exp00_baseline")
    parser.add_argument("--output", default="outputs/sensitivity_mcnemar.md")
    args = parser.parse_args()

    outputs_dir = (ROOT / args.outputs_dir).resolve()
    run_dirs = sorted(
        path.parent
        for path in outputs_dir.glob("*/per_question.jsonl")
        if not path.parent.name.startswith("_")
    )
    if not run_dirs:
        raise SystemExit(f"No per_question.jsonl under {outputs_dir}")

    rows = []
    for run_dir in run_dirs:
        records = load_run(run_dir)
        frozen_correct = sum(bool(r.get("correct")) for r in records)
        frozen_valid = sum(bool(r.get("format_valid")) for r in records)
        alt_correct = 0
        alt_valid = 0
        for record in records:
            parsed = alt_parse(str(record.get("raw_output", "")))
            if parsed is not None:
                alt_valid += 1
                if parsed == record.get("reference"):
                    alt_correct += 1
        rows.append(
            {
                "experiment": run_dir.name,
                "n": len(records),
                "frozen_acc": frozen_correct / len(records),
                "frozen_valid": frozen_valid / len(records),
                "alt_acc": alt_correct / len(records),
                "alt_valid": alt_valid / len(records),
            }
        )

    baseline_dir = outputs_dir / args.baseline
    baseline = {r["sample_id"]: r for r in load_run(baseline_dir)}

    lines = [
        "# 解析敏感性 + McNemar 配对检验",
        "",
        "- 冻结解析器：`ceval_eval.parsing.parse_answer`（只看最后一行）",
        "- 备选解析器：`scripts/rescore_sensitivity.py` 的 `alt_parse`（全文首个明确答案）",
        "- 所有实验共用同一份 `data/subset.jsonl`；这里只对已有 `raw_output` 重打分，不重跑模型",
        "",
        "## 1. 双解析口径对比",
        "",
        "| 实验 | N | 冻结准确率 | 冻结格式有效 | 备选准确率 | 备选格式有效 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['experiment']} | {row['n']} | {row['frozen_acc']:.1%} | "
            f"{row['frozen_valid']:.1%} | {row['alt_acc']:.1%} | {row['alt_valid']:.1%} |"
        )

    lines += [
        "",
        "## 2. 改进 vs baseline 的 McNemar 检验（冻结口径）",
        "",
        "| 实验 | 改对 (c) | 改错 (b) | 卡方(连续性校正) | p 值 | 判读 |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        if row["experiment"] == args.baseline:
            continue
        candidate = {r["sample_id"]: r for r in load_run(outputs_dir / row["experiment"])}
        shared = set(baseline) & set(candidate)
        fixed = sum(
            1 for sid in shared if not baseline[sid]["correct"] and candidate[sid]["correct"]
        )
        broken = sum(
            1 for sid in shared if baseline[sid]["correct"] and not candidate[sid]["correct"]
        )
        statistic, p_value = mcnemar(broken, fixed)
        verdict = "显著 (p<0.05)" if p_value < 0.05 else "不显著"
        lines.append(
            f"| {row['experiment']} | {fixed} | {broken} | {statistic:.3f} | "
            f"{p_value:.4f} | {verdict} |"
        )

    lines += [
        "",
        "> McNemar 使用连续性校正：`χ² = (|b-c|-1)² / (b+c)`，df=1；p<0.05 视为改进/退步显著。",
        "",
    ]

    output_path = (ROOT / args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWrote {output_path}")


if __name__ == "__main__":
    main()
