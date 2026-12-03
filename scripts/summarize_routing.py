from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path  # noqa: E402


def load_run(run_dir: Path) -> dict[str, dict]:
    rows = read_jsonl(run_dir / "per_question.jsonl")
    return {row["sample_id"]: row for row in rows}


def accuracy(rows: dict[str, dict]) -> tuple[int, int, float]:
    n = len(rows)
    correct = sum(1 for row in rows.values() if row["correct"])
    return correct, n, correct / n if n else 0.0


def mcnemar(a: dict[str, dict], b: dict[str, dict]) -> tuple[int, int, float, float]:
    shared = set(a) & set(b)
    fixed = sum(1 for key in shared if not a[key]["correct"] and b[key]["correct"])
    broken = sum(1 for key in shared if a[key]["correct"] and not b[key]["correct"])
    discordant = fixed + broken
    if discordant == 0:
        return fixed, broken, 0.0, 1.0
    statistic = (abs(broken - fixed) - 1) ** 2 / discordant
    p_value = math.erfc(math.sqrt(statistic / 2.0))
    return fixed, broken, statistic, p_value


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate per-subject expert eval into routed result.")
    parser.add_argument("--experts-dir", default="outputs/experts3")
    parser.add_argument("--strict-run", default="outputs/exp01_strict_prompt")
    parser.add_argument("--vote5-run", default="outputs/abl_vote5")
    parser.add_argument("--baseline-run", default="outputs/exp00_baseline")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    experts_dir = resolve_path(args.experts_dir)
    eval_dirs = sorted(experts_dir.glob("eval_*/per_question.jsonl"))
    if not eval_dirs:
        raise SystemExit(f"No eval_*/per_question.jsonl under {experts_dir}")

    routed: dict[str, dict] = {}
    subjects = []
    for path in eval_dirs:
        subject = path.parent.name.removeprefix("eval_")
        subjects.append(subject)
        routed.update(load_run(path.parent))
    subjects = sorted(subjects)

    strict = load_run(resolve_path(args.strict_run))
    vote5 = load_run(resolve_path(args.vote5_run))
    baseline = load_run(resolve_path(args.baseline_run))

    lines = [
        "# 多专家路由汇总（heldout 选 checkpoint）",
        "",
        f"- 专家目录：`{experts_dir}`",
        f"- 评测：同一 200 题子集，strict 提示，按 subject 路由",
        "",
        "## 分学科准确率",
        "",
        "| 学科 | strict | vote5 | expert |",
        "|---|---:|---:|---:|",
    ]
    for subject in subjects:
        def subset(run: dict[str, dict]) -> dict[str, dict]:
            return {k: v for k, v in run.items() if v["subject"] == subject}

        s_acc = accuracy(subset(strict))[2]
        v_acc = accuracy(subset(vote5))[2]
        e_acc = accuracy(subset(routed))[2]
        lines.append(f"| {subject} | {s_acc:.1%} | {v_acc:.1%} | {e_acc:.1%} |")

    lines += ["", "## 总体（200 题）", "", "| 方法 | 准确率 |", "|---|---:|"]
    for name, run in (
        ("baseline", baseline),
        ("strict", strict),
        ("vote5", vote5),
        ("routing experts", routed),
    ):
        c, n, acc = accuracy(run)
        lines.append(f"| {name} | {acc:.1%} ({c}/{n}) |")

    fixed, broken, statistic, p_value = mcnemar(strict, routed)
    lines += [
        "",
        "## McNemar（expert vs strict）",
        "",
        f"- 改对 {fixed} / 改错 {broken}，chi2={statistic:.2f}，p={p_value:.4f}",
    ]
    fixed5, broken5, stat5, p5 = mcnemar(vote5, routed)
    lines += [
        f"- vs vote5：改对 {fixed5} / 改错 {broken5}，chi2={stat5:.2f}，p={p5:.4f}",
        "",
    ]

    output = resolve_path(args.output or (experts_dir / "summary_routed.md"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
