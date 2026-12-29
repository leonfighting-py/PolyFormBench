#!/usr/bin/env python3
"""Unified CLI evaluation runner for PolyFormBench (M4).

Evaluates any adapted extraction pipeline's JSON predictions against the audited Gold Suite,
producing per-paper metrics, difficulty-tier breakdowns, verifier failure taxonomies,
and Markdown/CSV/JSON summary reports.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.gold import (  # noqa: E402
    gold_eligibility,
    internal_only_gold_paper_ids,
    load_gold_suite,
    public_gold_paper_ids,
)
from polyformbench.adapters import ADAPTER_REGISTRY  # noqa: E402
from polyformbench.evaluator import PaperEvalMetrics, aggregate_benchmark_metrics, evaluate_paper  # noqa: E402
from polyformbench.registry import PolymerRegistry  # noqa: E402
from polyformbench.schema import PaperExtraction  # noqa: E402
from polyformbench.verifier import verify_paper  # noqa: E402


def run_evaluation(
    adapter_name: str,
    pred_dir: Path,
    out_dir: Path,
    pipeline_label: str | None = None,
) -> Dict:
    if adapter_name not in ADAPTER_REGISTRY:
        raise ValueError(f"Unknown adapter '{adapter_name}'. Choose from {sorted(ADAPTER_REGISTRY)}")

    reg = PolymerRegistry()
    adapter = ADAPTER_REGISTRY[adapter_name]()
    gold_suite = load_gold_suite()

    # Issue A: cross-check publication eligibility against the M2 corpus manifest. Papers
    # that may not be redistributed must not silently enter the headline aggregate.
    eligibility = gold_eligibility()
    public_ids = set(public_gold_paper_ids())
    internal_ids = internal_only_gold_paper_ids()

    out_dir.mkdir(parents=True, exist_ok=True)
    label = pipeline_label or adapter_name

    per_paper: List[PaperEvalMetrics] = []
    by_tier: Dict[str, List[PaperEvalMetrics]] = defaultdict(list)
    error_taxonomy: Counter = Counter()
    missing_preds: List[str] = []

    for pid, gt in gold_suite.items():
        pred_file = pred_dir / f"{pid}.json"
        meta = {
            "paper_id": gt.paper_id,
            "doi": gt.doi,
            "title": gt.title,
            "year": gt.year,
            "journal": gt.journal,
            "license": gt.license,
        }
        if not pred_file.exists():
            missing_preds.append(pid)
            pred = PaperExtraction(**meta, formulations=[])
        else:
            pred = adapter.load_and_adapt(pred_file, meta)

        v_rep = verify_paper(pred, registry=reg)
        for err in v_rep.errors:
            error_taxonomy[err.rule_id] += 1

        metrics = evaluate_paper(pred, gt, registry=reg)
        per_paper.append(metrics)
        by_tier[gt.evidence_tier].append(metrics)

    # The headline aggregate is computed over publishable papers only; the internal-only
    # papers are still scored and reported, but separately, so nothing publishable is
    # contaminated by a paper that cannot be released.
    public_metrics = [m for m in per_paper if m.paper_id in public_ids]
    internal_metrics = [m for m in per_paper if m.paper_id not in public_ids]

    overall = aggregate_benchmark_metrics(public_metrics)
    overall_all = aggregate_benchmark_metrics(per_paper)
    overall_internal_only = aggregate_benchmark_metrics(internal_metrics)
    tier_summary = {tier: aggregate_benchmark_metrics(ms) for tier, ms in sorted(by_tier.items())}

    summary = {
        "pipeline_label": label,
        "adapter": adapter_name,
        "n_gold_papers": len(gold_suite),
        "n_public_papers": len(public_metrics),
        "n_internal_only_papers": len(internal_metrics),
        "public_paper_ids": sorted(public_ids),
        "internal_only_paper_ids": sorted(internal_ids),
        "eligibility": {pid: dict(rec) for pid, rec in eligibility.items()},
        "n_missing_prediction_files": len(missing_preds),
        "missing_prediction_ids": missing_preds,
        "overall": overall,
        "overall_all_papers": overall_all,
        "overall_internal_only": overall_internal_only,
        "by_tier": tier_summary,
        "verifier_error_taxonomy": dict(error_taxonomy.most_common()),
        "per_paper": [asdict(m) for m in per_paper],
    }

    (out_dir / "eval_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Write per-paper CSV
    csv_cols = [
        "paper_id", "formulation_f1", "component_f1", "lineage_f1",
        "measurement_f1", "ood_scope_accuracy", "scientific_validity_rate",
        "composite_score", "n_pred_formulations", "n_gt_formulations", "n_verifier_errors",
    ]
    with open(out_dir / "per_paper_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols)
        w.writeheader()
        for m in per_paper:
            d = asdict(m)
            w.writerow({k: d[k] for k in csv_cols})

    # Write Markdown report
    md_lines = [
        f"# PolyFormBench Evaluation Report — `{label}` (adapter: `{adapter_name}`)",
        "",
    ]

    # Issue J: a missing prediction file used to be scored as an empty prediction and only
    # surfaced in the JSON and a counter, so a reader of the Markdown table could not tell
    # "the pipeline is weak" from "the file was never submitted". State it up front.
    if missing_preds:
        md_lines.extend([
            "> ⚠️ **Missing prediction files.** The following papers had no prediction file "
            "in the prediction directory and were scored as *empty predictions* (which "
            "earns near-zero on every recall axis). Their scores reflect a missing "
            "submission, not the pipeline's capability:",
            ">",
        ])
        for pid in missing_preds:
            md_lines.append(f"> - `{pid}`")
        md_lines.append("")

    # Issue A: papers that may not be redistributed must be visibly excluded.
    if internal_ids:
        md_lines.extend([
            "> ⚠️ **Publication eligibility.** The headline aggregate below covers only the "
            f"{len(public_metrics)} paper(s) cleared for public release. "
            f"{len(internal_metrics)} paper(s) are scored but reported separately because "
            "the M2 corpus manifest marks them ineligible for a public benchmark:",
            ">",
        ])
        for pid in sorted(internal_ids):
            rec = eligibility[pid]
            md_lines.append(f"> - `{pid}` — {rec['license']} — {rec['reason']}")
        md_lines.append("")

    md_lines.extend([
        "## Overall Macro-Averaged Scores",
        f"*Public-release papers only ({len(public_metrics)} of {len(gold_suite)}).*",
        "",
        "| Metric | Score |",
        "|---|---|",
    ])
    for k, v in overall.items():
        md_lines.append(f"| `{k}` | `{v:.4f}` |")

    if internal_metrics:
        md_lines.extend([
            "",
            "## Internal-Only Papers (not publishable)",
            "| Metric | Score |",
            "|---|---|",
        ])
        for k, v in overall_internal_only.items():
            md_lines.append(f"| `{k}` | `{v:.4f}` |")

    md_lines.extend([
        "",
        "## Breakdown by Evidence Tier",
        "*Covers all evaluated papers, including internal-only ones.*",
        "| Tier | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | Validity | Composite |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for tier, tm in tier_summary.items():
        md_lines.append(
            f"| `{tier}` | {tm['formulation_f1']:.3f} | {tm['component_f1']:.3f} | "
            f"{tm['lineage_f1']:.3f} | {tm['measurement_f1']:.3f} | {tm['ood_scope_accuracy']:.3f} | "
            f"{tm['scientific_validity_rate']:.3f} | **{tm['composite_score']:.3f}** |"
        )

    md_lines.extend([
        "",
        "## Per-Paper Results",
        "| Paper ID | Release | Pred/GT Forms | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | Validity | Errors | Composite |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    missing_set = set(missing_preds)
    for m in per_paper:
        if m.paper_id in missing_set:
            release = "⚠️ no file"
        elif m.paper_id in public_ids:
            release = "public"
        else:
            release = "internal-only"
        md_lines.append(
            f"| `{m.paper_id}` | {release} | {m.n_pred_formulations}/{m.n_gt_formulations} | "
            f"{m.formulation_f1:.3f} | {m.component_f1:.3f} | {m.lineage_f1:.3f} | "
            f"{m.measurement_f1:.3f} | {m.ood_scope_accuracy:.3f} | {m.scientific_validity_rate:.3f} | "
            f"{m.n_verifier_errors} | **{m.composite_score:.3f}** |"
        )

    md_lines.extend(["", "## Verifier Hard-Error Taxonomy"])
    if not error_taxonomy:
        md_lines.append("- None (0 hard verifier errors across evaluated papers).")
    else:
        for rule_id, cnt in error_taxonomy.most_common():
            md_lines.append(f"- `{rule_id}`: {cnt}")
    md_lines.append("")

    (out_dir / "eval_report.md").write_text("\n".join(md_lines), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate an extraction pipeline on PolyFormBench.")
    parser.add_argument("--adapter", required=True, choices=sorted(ADAPTER_REGISTRY.keys()))
    parser.add_argument("--pred-dir", required=True, type=Path, help="Directory containing <paper_id>.json files.")
    parser.add_argument("--out-dir", required=True, type=Path, help="Output directory for JSON/CSV/MD reports.")
    parser.add_argument("--label", default=None, help="Display label for the evaluated pipeline run.")
    args = parser.parse_args()

    summary = run_evaluation(args.adapter, args.pred_dir, args.out_dir, args.label)
    print(json.dumps(summary["overall"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
