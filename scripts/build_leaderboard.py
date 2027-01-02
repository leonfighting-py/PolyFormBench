#!/usr/bin/env python3
"""Aggregate multiple development pipeline evaluation runs into a unified PolyFormBench Leaderboard."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def build_leaderboard(eval_dirs: list[Path], out_md: Path, out_csv: Path) -> None:
    runs = []
    reference = None
    for d in eval_dirs:
        run = json.loads((d / "eval_summary.json").read_text(encoding="utf-8"))
        if (
            run.get("scorer") not in {"0.4.0", "0.4.1", "0.4.2"}
            or run.get("source_blocked_ids")
            or (
                run["scorer"] in ("0.4.1", "0.4.2")
                and (
                    run.get("bundle") != "v0.4.1"
                    or run.get("source_flagged_ids") != []
                    or len(run.get("source_preflight", {})) != run["n_gold_papers"]
                    or any(v["flags"] for v in run["source_preflight"].values())
                )
            )
            or run.get("reference_errors")
            or run.get("scoring_errors")
            or (run["scorer"] == "0.4.2" and not run.get("decision_summary"))
            or not run.get("complete")
            or run.get("missing_prediction_ids")
            or run.get("invalid_predictions")
            or run["n_scored"] != run["n_gold_papers"]
            or not run.get("suite_sha256")
        ):
            raise ValueError(f"Incomplete or incompatible run in {d}")
        key = (run["scorer"], run["suite_sha256"], run["split"], run["rdkit"])
        if reference is not None and key != reference:
            raise ValueError("Cannot compare different suites, splits or RDKit versions")
        reference = key
        runs.append(run)
    if not runs:
        raise ValueError("No evaluation directories")
    columns = ["pipeline_label", "adapter", *runs[0]["overall"]]
    if runs[0]["scorer"] == "0.4.2":
        columns.extend(["decision_accuracy", "decision_unanswerable"])
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# PolyFormBench scorer {runs[0]['scorer']} development comparison",
        "",
        "Historical M4 simulations with legacy source gaps. No installed systems were measured."
        if runs[0]["scorer"] == "0.4.0"
        else "Development data. Expert adjudication is pending.",
        "Extraction metrics exclude OOD papers. Null indicates no applicable observations.",
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        for run in runs:
            row = {**run["overall"], "pipeline_label": run["pipeline_label"], "adapter": run["adapter"]}
            if run["scorer"] == "0.4.2":
                d = run["decision_summary"]["all"]
                row.update(decision_accuracy=d["accuracy"], decision_unanswerable=d["unanswerable"])
            writer.writerow(row)
            lines.append(
                "| " + " | ".join(str(row[k]) if row[k] is not None else "N/A" for k in columns) + " |"
            )
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build PolyFormBench development Leaderboard from eval run directories."
    )
    parser.add_argument("--eval-dirs", nargs="+", type=Path, required=True)
    parser.add_argument("--out-md", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    args = parser.parse_args()
    build_leaderboard(args.eval_dirs, args.out_md, args.out_csv)
    print(f"Leaderboard written to {args.out_md} and {args.out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
