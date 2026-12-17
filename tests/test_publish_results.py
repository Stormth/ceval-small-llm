from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.publish_results import (  # noqa: E402
    copy_run,
    discover_run_dirs,
    merge_shards,
    write_manifest,
)


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )


def make_row(sample_id: str, subject: str, source_id: int, correct: bool, **extra) -> dict:
    row = {
        "sample_id": sample_id,
        "subject": subject,
        "source_id": source_id,
        "correct": correct,
        "format_valid": True,
        "truncated": False,
        "latency_sec": 2.0,
        "num_calls": 1,
        "output_tokens": 10,
    }
    row.update(extra)
    return row


def test_discover_and_filter_outputs(tmp_path: Path) -> None:
    outputs = tmp_path / "outputs"
    for rel in [
        "exp00_baseline/per_question.jsonl",
        "exp01_strict_prompt/per_question.shard-000.jsonl",
        "_probe_baseline/per_question.jsonl",
        "smoke_test/per_question.jsonl",
        "experts_group_v2/wenke/per_question.jsonl",
    ]:
        path = outputs / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}\n", encoding="utf-8")

    found = discover_run_dirs(outputs, include_prefixed=False, only=set(), exclude=set())
    names = [rel.as_posix() for _, rel in found]
    assert names == [
        "exp00_baseline",
        "exp01_strict_prompt",
        "experts_group_v2/wenke",
    ]

    all_found = discover_run_dirs(outputs, include_prefixed=True, only=set(), exclude=set())
    assert len(all_found) == 5

    only = discover_run_dirs(outputs, include_prefixed=False, only={"wenke"}, exclude=set())
    assert [rel.as_posix() for _, rel in only] == ["experts_group_v2/wenke"]

    excluded = discover_run_dirs(
        outputs, include_prefixed=False, only=set(), exclude={"exp00_baseline"}
    )
    assert "exp00_baseline" not in [rel.as_posix() for _, rel in excluded]


def test_merge_shards_dedupes_and_sorts(tmp_path: Path) -> None:
    run_dir = tmp_path / "exp"
    write_jsonl(
        run_dir / "per_question.shard-000.jsonl",
        [
            make_row("b:val:2", "b", 2, False),
            make_row("a:val:1", "a", 1, True),
        ],
    )
    write_jsonl(
        run_dir / "per_question.shard-001.jsonl",
        [
            make_row("a:val:1", "a", 1, True),  # duplicate sample_id from another shard
            make_row("b:val:0", "b", 0, True),
        ],
    )

    rows = merge_shards(run_dir)
    assert [row["sample_id"] for row in rows] == ["a:val:1", "b:val:0", "b:val:2"]


def test_copy_and_manifest(tmp_path: Path) -> None:
    repo_root = tmp_path
    outputs = repo_root / "outputs"
    results = repo_root / "results"

    # run A: shards only, nested directory, summary written by pipeline
    a_dir = outputs / "experts_group_v2" / "wenke"
    write_jsonl(
        a_dir / "per_question.shard-000.jsonl",
        [make_row("a:val:1", "a", 1, True), make_row("a:val:0", "a", 0, False)],
    )
    (a_dir / "summary.json").write_text(
        json.dumps(
            {
                "experiment_id": "exp_nested",
                "model": "Qwen/Qwen2.5-0.5B-Instruct",
                "overall": {
                    "n": 2,
                    "accuracy": 0.5,
                    "format_valid_rate": 1.0,
                    "truncation_rate": 0.0,
                    "avg_latency_sec": 2.0,
                    "avg_calls_per_question": 1.0,
                    "avg_output_tokens": 10.0,
                },
            }
        ),
        encoding="utf-8",
    )
    (a_dir / "run_meta.json").write_text(
        json.dumps({"experiment_id": "exp_nested", "git_commit": "abc123"}),
        encoding="utf-8",
    )
    (a_dir / "model.safetensors").write_bytes(b"should not be copied")

    # run B: already merged, no summary (metrics fall back to rows)
    b_dir = outputs / "exp00_baseline"
    write_jsonl(
        b_dir / "per_question.jsonl",
        [
            make_row("x:val:0", "x", 0, True),
            make_row("x:val:1", "x", 1, False, truncated=True, format_valid=False),
        ],
    )

    found = discover_run_dirs(outputs, include_prefixed=False, only=set(), exclude=set())
    for run_dir, rel in found:
        copy_run(run_dir, results / rel.as_posix().replace("/", "__"))

    runs = write_manifest(repo_root, results)
    assert [run["name"] for run in runs] == ["exp00_baseline", "experts_group_v2__wenke"]

    nested = results / "experts_group_v2__wenke"
    assert (nested / "per_question.jsonl").exists()
    assert (nested / "summary.json").exists()
    assert (nested / "run_meta.json").exists()
    assert not (nested / "model.safetensors").exists()

    baseline = runs[0]
    assert baseline["n_questions"] == 2
    assert baseline["accuracy"] == 0.5
    assert baseline["format_valid_rate"] == 0.5
    assert baseline["truncation_rate"] == 0.5

    nested_run = runs[1]
    assert nested_run["model"] == "Qwen/Qwen2.5-0.5B-Instruct"
    assert nested_run["git_commit"] == "abc123"
    assert nested_run["accuracy"] == 0.5
    assert all(file["sha256"] for file in nested_run["files"])

    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["runs"]) == 2
    assert "exp00_baseline" in (results / "README.md").read_text(encoding="utf-8")
