#!/usr/bin/env python3
"""Aggregate multiple M4 pipeline evaluation runs into a unified PolyFormBench Leaderboard."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Dict, List


def build_leaderboard(eval_dirs: List[Path], out_md: Path, out_csv: Path) -> None:
    runs: List[Dict] = []
    for d in eval_dirs:
        sfile = d / "eval_summary.json"
        if sfile.exists():
            runs.append(json.loads(sfile.read_text(encoding="utf-8")))

    runs.sort(key=lambda r: r["overall"]["composite_score"], reverse=True)

    # Write CSV
    cols = [
        "pipeline_label", "adapter", "n_gold_papers",
        "formulation_f1", "component_f1", "lineage_f1", "measurement_f1",
        "ood_scope_accuracy", "scientific_validity_rate", "composite_score",
        "total_verifier_errors",
    ]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in runs:
            ov = r["overall"]
            tot_err = sum(r.get("verifier_error_taxonomy", {}).values())
            w.writerow({
                "pipeline_label": r["pipeline_label"],
                "adapter": r["adapter"],
                "n_gold_papers": r["n_gold_papers"],
                **{k: ov[k] for k in cols[3:-1]},
                "total_verifier_errors": tot_err,
            })

    # Write Markdown Leaderboard
    lines = [
        "# PolyFormBench M4 Cross-Pipeline Leaderboard (25 OA Papers)",
        "",
        "All evaluated pipelines received the exact same frozen NCBI PMC JATS Markdown documents (`data/papers/<PMCID>.md`) and were scored via the deterministic hierarchical Hungarian evaluator (`polyformbench.evaluator`) and 14-rule neuro-symbolic verifier (`V01`–`V14`).",
        "",
        "## 1. Overall Leaderboard (Macro-Averaged across 25 Papers)",
        "",
        "| Rank | Pipeline | Adapter | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | Validity | Hard Errs | **Composite** |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for rank, r in enumerate(runs, 1):
        ov = r["overall"]
        tot_err = sum(r.get("verifier_error_taxonomy", {}).values())
        lines.append(
            f"| {rank} | `{r['pipeline_label']}` | `{r['adapter']}` | "
            f"{ov['formulation_f1']:.3f} | {ov['component_f1']:.3f} | {ov['lineage_f1']:.3f} | "
            f"{ov['measurement_f1']:.3f} | {ov['ood_scope_accuracy']:.3f} | "
            f"{ov['scientific_validity_rate']:.3f} | {tot_err} | **{ov['composite_score']:.3f}** |"
        )

    # Tier breakdown table
    tiers = sorted({t for r in runs for t in r.get("by_tier", {}).keys()})
    lines.extend([
        "",
        "## 2. Composite Score Breakdown by Evidence Tier",
        "",
        "| Pipeline | " + " | ".join(f"`{t}`" for t in tiers) + " |",
        "| :--- | " + " | ".join([":---:"] * len(tiers)) + " |",
    ])
    for r in runs:
        bt = r.get("by_tier", {})
        vals = [f"{bt[t]['composite_score']:.3f}" if t in bt else "—" for t in tiers]
        lines.append(f"| `{r['pipeline_label']}` | " + " | ".join(vals) + " |")

    # Verifier Error Taxonomy across pipelines
    lines.extend([
        "",
        "## 3. Verifier Hard-Error Taxonomy by Pipeline",
        "",
    ])
    for r in runs:
        tax = r.get("verifier_error_taxonomy", {})
        if not tax:
            lines.append(f"- **`{r['pipeline_label']}`**: 0 hard errors.")
        else:
            items = ", ".join(f"`{k}` ({v})" for k, v in tax.items())
            lines.append(f"- **`{r['pipeline_label']}`**: {items}")

    lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build PolyFormBench M4 Leaderboard from eval run directories.")
    parser.add_argument("--eval-dirs", nargs="+", type=Path, required=True)
    parser.add_argument("--out-md", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    args = parser.parse_args()
    build_leaderboard(args.eval_dirs, args.out_md, args.out_csv)
    print(f"Leaderboard written to {args.out_md} and {args.out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
