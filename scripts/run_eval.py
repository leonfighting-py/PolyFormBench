#!/usr/bin/env python3
"""Offline scoring for the v0.4 development split. No model or network required."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, fields
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.bundle import ARCHIVE, CURRENT, load_inputs
from data.gold import load_gold_suite
from polyformbench.adapters import ADAPTER_REGISTRY
from polyformbench.adapters.diagnostics import conversion_counts, retention
from polyformbench.audit_sheet import has_human_signoff
from polyformbench.decisions import check_decisions, decision_summary
from polyformbench.evaluator import (
    PaperEvalMetrics,
    aggregate_benchmark_metrics,
    evaluate_paper,
)
from polyformbench.evidence import audit_sources
from polyformbench.precision import CURRENT_SCORER, LEGACY_SCORERS, absolute_bound
from polyformbench.registry import PolymerRegistry
from polyformbench.verifier import verify_paper


def _fingerprint(suite, inputs):
    digest = hashlib.sha256()
    for pid, gold in sorted(suite.items()):
        digest.update(gold.model_dump_json().encode())
        digest.update(inputs[pid].encode())
    for path in sorted((ROOT / "data/registry").glob("*.csv")):
        digest.update(path.read_bytes())
    return digest.hexdigest()


def run_evaluation(
    adapter_name: str,
    pred_dir: Path,
    out_dir: Path,
    pipeline_label: str | None = None,
    *,
    bundle: str = CURRENT,
    scorer: str | None = None,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    # A failed rerun must never leave an eligible summary in this directory.
    for name in ("eval_summary.json", "per_paper_metrics.csv", "eval_report.md"):
        (out_dir / name).unlink(missing_ok=True)
    if adapter_name not in ADAPTER_REGISTRY:
        raise ValueError(f"Unknown adapter {adapter_name}")
    import rdkit

    reg = PolymerRegistry()
    adapter = ADAPTER_REGISTRY[adapter_name]()
    receipt = pred_dir / "input_bundle.txt"
    if receipt.exists() and receipt.read_text(encoding="utf-8").strip() != bundle:
        raise ValueError("Prediction bundle differs from scoring bundle")
    archive = bundle == ARCHIVE
    if scorer is None:
        scorer = "0.4.0" if archive else CURRENT_SCORER
    if scorer not in (("0.4.0",) if archive else ("0.4.1", CURRENT_SCORER)):
        raise ValueError(f"Scorer {scorer} is incompatible with {bundle}")
    if not archive and pred_dir.resolve().is_relative_to((ROOT / "results/m4_v0.3/preds").resolve()):
        raise ValueError("Archived M4 predictions require --bundle v0.4")
    suite = load_gold_suite(bundle)
    inputs = load_inputs(bundle)
    if inputs.keys() != suite.keys():
        raise ValueError("Source and reference paper IDs differ")
    evidence = {pid: audit_sources(g, inputs[pid]) for pid, g in suite.items()}
    flagged = [pid for pid, report in evidence.items() if report["flags"]]
    blocked = [] if archive else flagged
    results, missing, invalid = [], [], {}
    by_tier = defaultdict(list)
    errors, warnings, checked, counts = Counter(), Counter(), Counter(), Counter()
    diagnostics = {}
    events, decisions = [], []
    reference_errors, scoring_errors = {}, {}

    def issue(pid, stage, reason):
        events.append({"paper_id": pid, "stage": stage, "reason": reason})

    for pid, gt in suite.items():
        if pid in blocked:
            issue(pid, "source_or_gold", evidence[pid]["flags"])
            continue
        if scorer == CURRENT_SCORER:
            try:
                errors_gt = [i.rule_id for i in verify_paper(gt, registry=reg).errors]
                if errors_gt:
                    raise ValueError(f"Gold verifier errors {errors_gt}")
                for f in gt.formulations:
                    for b in f.branches:
                        for m in b.measurements:
                            absolute_bound(pid, f, b, m)
                check_decisions(gt, gt, reg)
            except (ValueError, KeyError, TypeError, IndexError) as exc:
                reference_errors[pid] = str(exc)
                issue(pid, "gold_or_task", str(exc))
                continue
        path = pred_dir / f"{pid}.json"
        if not path.is_file():
            issue(pid, "submission", "missing_file")
            missing.append(pid)
            continue
        meta = {key: getattr(gt, key) for key in ("paper_id", "doi", "title", "year", "journal", "license")}
        stage = "submission"
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            stage = "submission" if adapter_name == "native" else "adapter_or_schema"
            pred = adapter.adapt_raw_output(raw, meta)
            if pred.paper_level_ood and pred.formulations:
                raise ValueError("Contradictory rejection with extracted samples")
            converted = conversion_counts(adapter_name, raw, pred)
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
            invalid[pid] = f"{type(exc).__name__}: {exc}"[:300]
            issue(pid, stage, invalid[pid])
            continue
        lost = {
            key: converted[key + "_in"] - converted[key + "_out"]
            for key in ("samples", "components", "feeds", "properties")
            if converted[key + "_in"] > converted[key + "_out"]
        }
        if converted["unmapped_plot_series"]:
            lost["plot_series"] = converted["unmapped_plot_series"]
        if lost:
            issue(pid, "adapter_retention", lost)
        try:
            rep = verify_paper(pred, registry=reg)
            result = evaluate_paper(pred, gt, reg, scorer=scorer)
            if scorer == CURRENT_SCORER:
                checks = check_decisions(pred, gt, reg)
                decisions.extend(checks)
                for check in checks:
                    if check["status"] != "correct":
                        issue(
                            pid, "decision", {k: check[k] for k in ("kind", "branch", "status", "reason")}
                        )
        except (ValueError, KeyError, IndexError, ArithmeticError, TypeError, RuntimeError) as exc:
            scoring_errors[pid] = f"{type(exc).__name__}: {exc}"[:300]
            issue(pid, "scorer", scoring_errors[pid])
            continue
        axes = (
            ["ood_scope_accuracy"]
            if gt.paper_level_ood
            else [
                "sample_f1",
                "formulation_f1",
                "feed_f1",
                "component_f1",
                "lineage_f1",
                "measurement_f1",
                "protocol_f1",
                "complete_record_f1",
                "dynamic_bond_f1",
                "ood_scope_accuracy",
            ]
        )
        failed = [axis for axis in axes if getattr(result, axis) not in (1.0, None)]
        if failed:
            issue(pid, "output_mismatch", failed)
        errors.update(i.rule_id for i in rep.errors)
        warnings.update(i.rule_id for i in rep.warnings)
        checked.update(rep.rule_coverage)
        counts.update(converted)
        diagnostics[pid] = {
            "status": "rejected" if pred.paper_level_ood else "extracted" if pred.formulations else "empty",
            "conversion": dict(converted),
            "retention": retention(converted),
            "checked_formulations": rep.rule_coverage,
            "issues": [asdict(i) for i in rep.issues],
        }
        results.append(result)
        by_tier[gt.evidence_tier].append(result)

    complete = not missing and not invalid and len(results) == len(suite)
    overall = aggregate_benchmark_metrics(results) if complete else {}
    signed = [
        pid
        for pid in suite
        if has_human_signoff(
            (ROOT / "data/gold/audit_sheets" / f"{pid}_audit.md").read_text(encoding="utf-8")
        )
    ]
    summary = {
        "source_preflight": evidence,
        "bundle": bundle,
        "scorer": scorer,
        "review_events": events,
        "review_counts": dict(Counter(e["stage"] for e in events)),
        "reference_errors": reference_errors,
        "scoring_errors": scoring_errors,
        "decision_checks": decisions,
        "decision_summary": decision_summary(decisions) if complete and scorer == CURRENT_SCORER else {},
        "source_flagged_ids": flagged,
        "source_blocked_ids": blocked,
        "archive_diagnostic": archive,
        "split": "development",
        "suite_sha256": _fingerprint(suite, inputs),
        "rdkit": rdkit.__version__,
        "human_signed_ids": [] if archive else signed,
        "pipeline_label": pipeline_label or pred_dir.name,
        "adapter": adapter_name,
        "n_gold_papers": len(suite),
        "n_scored": len(results),
        "complete": complete,
        "n_missing_prediction_files": len(missing),
        "missing_prediction_ids": missing,
        "invalid_predictions": invalid,
        "overall": overall,
        "by_tier": {k: aggregate_benchmark_metrics(v) for k, v in sorted(by_tier.items())}
        if complete
        else {},
        "conversion": dict(counts),
        "retention": retention(counts),
        "verifier_error_taxonomy": dict(errors),
        "verifier_warning_taxonomy": dict(warnings),
        "checked_formulations": dict(checked),
        "diagnostics": diagnostics,
        "per_paper": [asdict(m) for m in results],
    }
    cols = [f.name for f in fields(PaperEvalMetrics) if f.name != "matched_pairs"]
    with (out_dir / "per_paper_metrics.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, cols, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(summary["per_paper"])
    lines = [
        "# PolyFormBench development assessment",
        "",
        f"Scorer {scorer}. Bundle {bundle}. Scored {len(results)} of {len(suite)} papers. Human sign-offs {len(summary['human_signed_ids'])}.",
        "Historical diagnostics only. Includes legacy source gaps."
        if archive
        else "Source gaps block aggregation.",
        "Development only. Archived v0.3 outputs are prompt simulations.",
        "",
    ]
    if not complete:
        lines += [
            "**Incomplete run. Aggregation disabled.**",
            *blocked,
            *reference_errors,
            *scoring_errors,
            *missing,
            *invalid,
        ]
    if summary["decision_summary"]:
        lines += [
            "## Within-paper decisions",
            "",
            "| Task | Correct | Changed | Unanswerable | Total |",
            "|---|---:|---:|---:|---:|",
        ]
        for kind, d in summary["decision_summary"].items():
            lines.append(
                f"| {kind} | {d['correct']} | {d['changed']} | {d['unanswerable']} | {d['total']} |"
            )
        lines.append("")
    for title, values in [
        ("Review signals by stage (may overlap)", summary["review_counts"]),
        ("Macro scores", overall),
        ("Conversion retention", summary["retention"]),
        ("Formulations checked per rule", dict(checked)),
        ("Hard errors", dict(errors)),
    ]:
        lines += [f"## {title}", "", "| Metric | Value |", "|---|---:|"]
        lines += [f"| {k} | {v if v is not None else 'N/A'} |" for k, v in values.items()] + [""]
    if decisions:
        lines += ["## Decision exceptions", ""]
        for check in decisions:
            if check["status"] != "correct":
                lines.append(
                    f"- {check['paper']} / {check['kind']} / {check['branch']} — "
                    f"{check['status']}. Expected {check['expected']}, "
                    f"observed {check['actual'] if check['actual'] is not None else check['reason']}."
                )
        if all(c["status"] == "correct" for c in decisions):
            lines.append("None among scored papers.")
        lines.append("")
    lines += [
        "## Source flags for human review",
        "",
        "Counts cover ingredient and measurement anchors. Cell matches and text tokens require expert review.",
        "",
    ]
    lines += [f"- {pid} {d['flags']}" for pid, d in evidence.items() if d["flags"]]
    (out_dir / "eval_report.md").write_text("\n".join(lines), encoding="utf-8")
    (out_dir / "eval_summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8"
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", required=True, choices=sorted(ADAPTER_REGISTRY))
    parser.add_argument("--pred-dir", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--label")
    parser.add_argument("--bundle", choices=[CURRENT, ARCHIVE], default=CURRENT)
    parser.add_argument("--scorer", choices=(*LEGACY_SCORERS, CURRENT_SCORER))
    args = parser.parse_args()
    summary = run_evaluation(
        args.adapter, args.pred_dir, args.out_dir, args.label, bundle=args.bundle, scorer=args.scorer
    )
    if not summary["complete"]:
        print(
            "Incomplete run. See eval_summary.json for source gaps, missing or invalid IDs.",
            file=sys.stderr,
        )
        return 2
    print(json.dumps(summary["overall"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
