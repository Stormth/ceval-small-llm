#!/usr/bin/env python3
"""Archive per-question logs from outputs/ into results/ and optionally push.

The script is intended to be run on the cluster where the real evaluation
outputs live.  It never touches model weights or synthetic datasets: only
per-question logs and the small summary/meta files are copied.

Typical usage on the cluster:

    git pull --ff-only origin main
    python scripts/publish_results.py --commit --push

If the cluster cannot reach GitHub, export a tarball instead and upload it:

    python scripts/publish_results.py --tar ../ceval_per_question_results.tar.gz
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MAX_SINGLE_FILE_BYTES = 95 * 1024 * 1024  # GitHub rejects files > 100 MB
MAX_TOTAL_BYTES = 900 * 1024 * 1024

ARTIFACT_PATTERNS = (
    "summary*.json",
    "summary*.md",
    "run_meta.json",
    "comparison_vs_baseline.md",
    "sensitivity*.md",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"Invalid JSON in {path}:{line_no}: {exc}") from exc
    return rows


def row_sort_key(row: dict[str, Any]) -> tuple[str, int]:
    try:
        source_id = int(row.get("source_id", 0))
    except (TypeError, ValueError):
        source_id = 0
    return (str(row.get("subject", "")), source_id)


def merge_shards(run_dir: Path) -> list[dict[str, Any]]:
    shard_files = sorted(run_dir.glob("per_question.shard-*.jsonl"))
    if not shard_files:
        raise SystemExit(f"No shard files found in {run_dir}")
    merged: dict[str, dict[str, Any]] = {}
    for shard_file in shard_files:
        for row in read_jsonl(shard_file):
            key = str(row.get("sample_id") or f"{shard_file.name}:{len(merged)}")
            merged[key] = row
    return sorted(merged.values(), key=row_sort_key)


def discover_run_dirs(
    outputs_dir: Path, include_prefixed: bool, only: set[str], exclude: set[str]
) -> list[tuple[Path, Path]]:
    candidates: dict[Path, Path] = {}
    for pattern in ("per_question.jsonl", "per_question.shard-*.jsonl"):
        for path in outputs_dir.rglob(pattern):
            run_dir = path.parent
            rel = run_dir.relative_to(outputs_dir)
            parts = rel.parts
            if not include_prefixed:
                if any(part.startswith("_") or part.lower().startswith("smoke") for part in parts):
                    continue
            names = {rel.as_posix(), parts[0], parts[-1]}
            if only and not (names & only):
                continue
            if exclude and (names & exclude):
                continue
            candidates[run_dir] = rel
    return sorted(candidates.items(), key=lambda item: item[1].as_posix())


def safe_name(rel: Path) -> str:
    return rel.as_posix().replace("/", "__")


def describe_run(run_name: str, run_dir: Path, repo_root: Path) -> dict[str, Any]:
    per_question = run_dir / "per_question.jsonl"
    rows = read_jsonl(per_question)
    n = len(rows)

    def rate(field: str) -> float | None:
        vals = [bool(row[field]) for row in rows if field in row]
        if not vals:
            return None
        return sum(vals) / len(vals)

    def mean(field: str) -> float | None:
        vals = []
        for row in rows:
            value = row.get(field)
            if isinstance(value, (int, float)):
                vals.append(float(value))
        if not vals:
            return None
        return sum(vals) / len(vals)

    meta: dict[str, Any] = {}
    meta_path = run_dir / "run_meta.json"
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            meta = {}

    summary: dict[str, Any] = {}
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        shard_summaries = sorted(run_dir.glob("summary.shard-*.json"))
        if len(shard_summaries) == 1:
            summary_path = shard_summaries[0]
    if summary_path.exists():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            summary = {}
    overall = summary.get("overall", {}) if isinstance(summary, dict) else {}

    model_name = summary.get("model") or ""
    if not model_name:
        model_block = meta.get("model")
        if isinstance(model_block, dict):
            model_name = str(model_block.get("model") or model_block.get("name_or_path") or "")
        elif isinstance(model_block, str):
            model_name = model_block

    files = []
    for path in sorted(run_dir.rglob("*")):
        if not path.is_file():
            continue
        rel_repo = path.relative_to(repo_root).as_posix()
        files.append(
            {
                "path": rel_repo,
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )

    return {
        "name": run_name,
        "source_dir": str(run_dir.relative_to(repo_root).as_posix()),
        "experiment_id": overall.get("experiment_id")
        or summary.get("experiment_id")
        or meta.get("experiment_id")
        or run_name,
        "model": model_name,
        "n_questions": overall.get("n", n),
        "accuracy": overall.get("accuracy", rate("correct")),
        "format_valid_rate": overall.get("format_valid_rate", rate("format_valid")),
        "truncation_rate": overall.get("truncation_rate", rate("truncated")),
        "avg_latency_sec": overall.get("avg_latency_sec", mean("latency_sec")),
        "avg_calls_per_question": overall.get("avg_calls_per_question", mean("num_calls")),
        "avg_output_tokens": overall.get("avg_output_tokens", mean("output_tokens")),
        "git_commit": meta.get("git_commit") or "",
        "files": files,
    }


def copy_run(src_dir: Path, dst_dir: Path) -> None:
    dst_dir.mkdir(parents=True, exist_ok=True)

    merged_path = src_dir / "per_question.jsonl"
    if merged_path.exists():
        shutil.copy2(merged_path, dst_dir / "per_question.jsonl")
    else:
        rows = merge_shards(src_dir)
        with (dst_dir / "per_question.jsonl").open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    copied: set[str] = set()
    for pattern in ARTIFACT_PATTERNS:
        for path in sorted(src_dir.glob(pattern)):
            if path.is_file() and path.name not in copied:
                shutil.copy2(path, dst_dir / path.name)
                copied.add(path.name)


def check_sizes(results_dir: Path) -> int:
    total = 0
    for path in sorted(results_dir.rglob("*")):
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        if size > MAX_SINGLE_FILE_BYTES:
            raise SystemExit(
                f"Refusing to archive {path} ({size / 1024 / 1024:.1f} MB): "
                "single file exceeds GitHub's 100 MB limit. Use --tar and upload as a release asset."
            )
    if total > MAX_TOTAL_BYTES:
        print(
            f"WARNING: results/ is {total / 1024 / 1024:.1f} MB; consider --only to select core runs.",
            file=sys.stderr,
        )
    return total


def write_manifest(repo_root: Path, results_dir: Path) -> list[dict[str, Any]]:
    runs = []
    for run_dir in sorted(
        (path for path in results_dir.iterdir() if path.is_dir() and (path / "per_question.jsonl").exists()),
        key=lambda path: path.name,
    ):
        runs.append(describe_run(run_dir.name, run_dir, repo_root))

    manifest = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "description": "Archived per-question logs for C-Eval fixed-subset experiments.",
        "results_dir": results_dir.resolve().relative_to(repo_root).as_posix(),
        "runs": runs,
    }
    (results_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# 逐题记录归档",
        "",
        "由 `scripts/publish_results.py` 从集群 `outputs/` 生成。",
        "每个子目录对应一次实验，包含 `per_question.jsonl`、`summary*` 与 `run_meta.json`。",
        "完整文件校验值见 `manifest.json`。",
        "",
        "| 实验 | 题数 | 准确率 | 格式有效 | 截断率 | 平均耗时(s) | 调用/题 | 模型 |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for run in runs:
        acc = f"{run['accuracy']:.2%}" if isinstance(run["accuracy"], (int, float)) else "n/a"
        fv = (
            f"{run['format_valid_rate']:.2%}"
            if isinstance(run["format_valid_rate"], (int, float))
            else "n/a"
        )
        tr = (
            f"{run['truncation_rate']:.2%}"
            if isinstance(run["truncation_rate"], (int, float))
            else "n/a"
        )
        lat = (
            f"{run['avg_latency_sec']:.2f}"
            if isinstance(run["avg_latency_sec"], (int, float))
            else "n/a"
        )
        calls = (
            f"{run['avg_calls_per_question']:.2f}"
            if isinstance(run["avg_calls_per_question"], (int, float))
            else "n/a"
        )
        lines.append(
            f"| `{run['name']}` | {run['n_questions']} | {acc} | {fv} | {tr} | {lat} | {calls} | {run['model']} |"
        )
    lines.append("")
    (results_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
    return runs


def git(repo_root: Path, args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=check,
    )


def commit_and_push(repo_root: Path, results_dir: Path, runs: list[dict[str, Any]]) -> None:
    rel_results = results_dir.resolve().relative_to(repo_root).as_posix()
    added = git(repo_root, ["add", "--", rel_results], check=False)
    if added.returncode != 0:
        detail = (added.stderr or added.stdout).strip()
        raise SystemExit(f"git add failed:\n{detail}")

    status = git(repo_root, ["status", "--porcelain", "--", rel_results]).stdout.strip()
    if status:
        total_questions = sum(int(run["n_questions"]) for run in runs)
        message = (
            f"Archive per-question evaluation records ({len(runs)} runs, {total_questions} questions)"
        )
        result = git(repo_root, ["commit", "-m", message, "--", rel_results], check=False)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            hint = ""
            if "identity" in detail.lower() or "empty ident" in detail.lower():
                hint = (
                    "\nSet a repo-local Git identity first, e.g.:\n"
                    "  git config user.name \"STORM\"\n"
                    "  git config user.email \"2065266560@qq.com\""
                )
            raise SystemExit(f"git commit failed:\n{detail}{hint}")
        first_line = result.stdout.strip().splitlines()[0] if result.stdout.strip() else "Committed results/"
        print(first_line)
    else:
        print("results/ is already committed; nothing new to commit.")

    push = git(repo_root, ["push", "origin", "HEAD"], check=False)
    if push.returncode != 0:
        print(push.stdout.strip(), file=sys.stderr)
        print(push.stderr.strip(), file=sys.stderr)
        raise SystemExit(
            "git push failed. Check that the cluster has push access to GitHub "
            "(SSH key or credential helper), or re-run with --tar to export an archive instead."
        )
    print("Pushed to origin.")


def make_tar(results_dir: Path, tar_path: Path) -> None:
    tar_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path, "w:gz") as tar:
        tar.add(results_dir, arcname=results_dir.name)
    print(f"Wrote {tar_path} ({tar_path.stat().st_size / 1024 / 1024:.1f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs-dir", default="outputs", help="source directory (default: outputs)")
    parser.add_argument("--out-dir", default="results", help="archive directory (default: results)")
    parser.add_argument("--only", default="", help="comma-separated run directory names to include")
    parser.add_argument("--exclude", default="", help="comma-separated run directory names to skip")
    parser.add_argument(
        "--include-prefixed",
        action="store_true",
        help="also include _probe/_verify/smoke directories (skipped by default)",
    )
    parser.add_argument("--commit", action="store_true", help="git add + commit results/")
    parser.add_argument("--push", action="store_true", help="push current branch after commit")
    parser.add_argument("--tar", default=None, help="also write a .tar.gz archive for manual upload")
    parser.add_argument("--dry-run", action="store_true", help="list runs without copying")
    args = parser.parse_args()

    root_proc = git(ROOT, ["rev-parse", "--show-toplevel"], check=False)
    repo_root = Path(root_proc.stdout.strip()) if root_proc.returncode == 0 else ROOT

    outputs_dir = (repo_root / args.outputs_dir).resolve()
    out_dir = (repo_root / args.out_dir).resolve()
    if not outputs_dir.is_dir():
        raise SystemExit(f"Outputs directory not found: {outputs_dir}")

    only = {item.strip() for item in args.only.split(",") if item.strip()}
    exclude = {item.strip() for item in args.exclude.split(",") if item.strip()}

    runs_found = discover_run_dirs(outputs_dir, args.include_prefixed, only, exclude)
    if not runs_found:
        raise SystemExit(f"No per-question logs found under {outputs_dir}")

    print(f"Found {len(runs_found)} run(s):")
    for run_dir, rel in runs_found:
        has_merged = (run_dir / "per_question.jsonl").exists()
        print(f"  - {rel.as_posix()} ({'merged' if has_merged else 'shards -> merge'})")
    if args.dry_run:
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    for run_dir, rel in runs_found:
        dst = out_dir / safe_name(rel)
        copy_run(run_dir, dst)

    check_sizes(out_dir)
    runs = write_manifest(repo_root, out_dir)
    total_questions = sum(int(run["n_questions"]) for run in runs)
    print(f"Archived {len(runs)} run(s), {total_questions} per-question rows -> {out_dir}")
    print(f"Wrote {out_dir / 'manifest.json'}")
    print(f"Wrote {out_dir / 'README.md'}")

    if args.tar:
        make_tar(out_dir, Path(args.tar).resolve())
    if args.commit or args.push:
        commit_and_push(repo_root, out_dir, runs)


if __name__ == "__main__":
    main()
