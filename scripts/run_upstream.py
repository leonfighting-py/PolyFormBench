#!/usr/bin/env python3
"""Reproducible v0.5 runner harness for pinned upstream extraction pipelines.

Wraps an installed upstream CLI command per paper, writes `input_bundle.txt`,
records pinned upstream git SHA, model config, wall-clock seconds, exit code,
and preserves unmodified raw outputs without hidden LLM post-processing.
"""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS_PATH = ROOT / "data" / "upstream_pins.json"


def verify_checkout_sha(repo_dir: Path, expected_sha: str) -> str:
    actual = subprocess.check_output(
        ["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != expected_sha:
        raise ValueError(
            f"Upstream repo {repo_dir} is at {actual}, expected pinned SHA {expected_sha}"
        )
    dirty = subprocess.check_output(
        ["git", "-C", str(repo_dir), "status", "--porcelain"], text=True
    ).strip()
    if dirty:
        raise ValueError(f"Upstream repo {repo_dir} has uncommitted local modifications")
    return actual


def run_harness(
    pipeline: str,
    input_dir: Path,
    out_dir: Path,
    bundle: str,
    command_template: str,
    *,
    repo_dir: Path | None = None,
    model: str = "unspecified",
    dry_run: bool = False,
) -> dict:
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    if pipeline not in pins["pipelines"]:
        raise ValueError(f"Unknown pipeline {pipeline!r}; expected one of {sorted(pins['pipelines'])}")
    pin = pins["pipelines"][pipeline]
    verified_sha = verify_checkout_sha(repo_dir, pin["commit_sha"]) if repo_dir else None

    papers = sorted(input_dir.glob("PMC*.md"))
    if not papers:
        raise ValueError(f"No PMC*.md inputs found in {input_dir}")

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "input_bundle.txt").write_text(bundle + "\n", encoding="utf-8")

    records = []
    for paper_path in papers:
        pid = paper_path.stem
        out_file = out_dir / f"{pid}.json"
        cmd_str = command_template.format(
            input=shlex.quote(str(paper_path)),
            output=shlex.quote(str(out_file)),
            paper_id=pid,
        )
        entry = {
            "paper_id": pid,
            "input_path": str(paper_path),
            "output_path": str(out_file),
            "command": cmd_str,
        }
        if dry_run:
            entry["status"] = "dry_run"
        else:
            t0 = time.monotonic()
            proc = subprocess.run(cmd_str, shell=True, capture_output=True, text=True)
            entry.update(
                status="ok" if proc.returncode == 0 and out_file.is_file() else "failed",
                returncode=proc.returncode,
                wall_seconds=round(time.monotonic() - t0, 3),
                stderr_tail=proc.stderr[-500:] if proc.stderr else "",
            )
        records.append(entry)

    manifest = {
        "pipeline": pipeline,
        "adapter": pin["adapter"],
        "repo": pin["repo"],
        "pinned_commit_sha": pin["commit_sha"],
        "verified_checkout_sha": verified_sha,
        "bundle": bundle,
        "model": model,
        "dry_run": dry_run,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "n_papers": len(records),
        "n_ok": sum(r["status"] == "ok" for r in records),
        "runs": records,
    }
    (out_dir / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pipeline", required=True, choices=["polyreader", "knowmat2", "lematsynth"])
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--bundle", required=True)
    parser.add_argument(
        "--cmd",
        required=True,
        help="Shell template with {input}, {output}, and {paper_id} placeholders.",
    )
    parser.add_argument("--repo-dir", type=Path, default=None)
    parser.add_argument("--model", default="unspecified")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    manifest = run_harness(
        args.pipeline,
        args.input_dir,
        args.out_dir,
        args.bundle,
        args.cmd,
        repo_dir=args.repo_dir,
        model=args.model,
        dry_run=args.dry_run,
    )
    print(json.dumps({k: v for k, v in manifest.items() if k != "runs"}, indent=2))


if __name__ == "__main__":
    main()
