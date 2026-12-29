#!/usr/bin/env python3
"""Score pipeline extractions against PolyFormBench gold annotations.

This is the reproducible entry point for the M1 evaluator: given a directory of gold
``PaperExtraction`` JSON files and a directory of predictions produced by any adapter,
it prints per-paper metrics plus macro-averaged benchmark scores.

Examples
--------
    python scripts/evaluate_extractions.py --gold data/gold --pred runs/polyreader
    python scripts/evaluate_extractions.py --gold data/gold --pred runs/x --json out.json
    python scripts/evaluate_extractions.py --gold-file g.json --pred-file p.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from pydantic import ValidationError  # noqa: E402

from polyformbench import (  # noqa: E402
    PaperExtraction,
    PaperEvalMetrics,
    aggregate_benchmark_metrics,
    evaluate_paper,
)

AXES = [
    "formulation_f1",
    "component_f1",
    "lineage_f1",
    "measurement_f1",
    "ood_scope_accuracy",
    "provenance_recall",
    "scientific_validity_rate",
]


def _load(path: Path) -> Tuple[Optional[PaperExtraction], Optional[str]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, f"unreadable JSON: {exc}"
    try:
        return PaperExtraction.model_validate(payload), None
    except ValidationError as exc:
        return None, f"schema validation failed: {exc.error_count()} error(s)"


def _empty_prediction(gold: PaperExtraction) -> PaperExtraction:
    """Stand-in for a pipeline that produced no output for this paper."""
    return PaperExtraction(
        paper_id=gold.paper_id,
        doi=gold.doi,
        title=gold.title,
        year=gold.year,
        journal=gold.journal,
        license=gold.license,
        formulations=[],
    )


def evaluate_files(
    pairs: List[Tuple[Path, Optional[Path]]],
    on_missing: str = "empty",
) -> Tuple[List[PaperEvalMetrics], List[str]]:
    results: List[PaperEvalMetrics] = []
    notes: List[str] = []
    for gold_path, pred_path in pairs:
        gold, err = _load(gold_path)
        if gold is None:
            notes.append(f"{gold_path.name}: GOLD INVALID ({err}) - skipped")
            continue

        if pred_path is None:
            if on_missing == "skip":
                notes.append(f"{gold.paper_id}: no prediction - skipped")
                continue
            if on_missing == "error":
                raise SystemExit(f"missing prediction for {gold.paper_id}")
            notes.append(f"{gold.paper_id}: no prediction - scored as an empty extraction")
            pred = _empty_prediction(gold)
        else:
            pred, err = _load(pred_path)
            if pred is None:
                notes.append(f"{pred_path.name}: PREDICTION INVALID ({err}) - scored as empty")
                pred = _empty_prediction(gold)
            elif pred.paper_id != gold.paper_id:
                notes.append(
                    f"{pred_path.name}: paper_id '{pred.paper_id}' != gold '{gold.paper_id}' - scored anyway"
                )

        results.append(evaluate_paper(pred, gold))
    return results, notes


def _collect(gold_dir: Path, pred_dir: Path) -> List[Tuple[Path, Optional[Path]]]:
    pairs = []
    for gold_path in sorted(gold_dir.glob("*.json")):
        cand = pred_dir / gold_path.name
        pairs.append((gold_path, cand if cand.exists() else None))
    return pairs


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gold", type=Path, help="directory of gold PaperExtraction JSON files")
    ap.add_argument("--pred", type=Path, help="directory of predicted PaperExtraction JSON files")
    ap.add_argument("--gold-file", type=Path, help="single gold JSON file")
    ap.add_argument("--pred-file", type=Path, help="single prediction JSON file")
    ap.add_argument(
        "--on-missing",
        choices=["empty", "skip", "error"],
        default="empty",
        help="how to treat a gold paper with no prediction file (default: score as empty extraction)",
    )
    ap.add_argument("--json", type=Path, help="write machine-readable results to this path")
    args = ap.parse_args(argv)

    if args.gold_file:
        if not args.pred_file:
            ap.error("--gold-file requires --pred-file")
        pairs = [(args.gold_file, args.pred_file)]
    else:
        if not (args.gold and args.pred):
            ap.error("provide --gold and --pred directories (or --gold-file/--pred-file)")
        if not args.gold.is_dir():
            ap.error(f"gold directory not found: {args.gold}")
        pairs = _collect(args.gold, args.pred)

    if not pairs:
        print("no gold files found", file=sys.stderr)
        return 1

    results, notes = evaluate_files(pairs, on_missing=args.on_missing)
    for n in notes:
        print(f"! {n}")
    if not results:
        print("nothing scored", file=sys.stderr)
        return 1

    header = f"{'paper_id':22s} " + " ".join(f"{a.replace('_f1','').replace('_accuracy','_acc')[:9]:>9s}" for a in AXES) + f" {'composite':>9s}"
    print()
    print(header)
    print("-" * len(header))
    for r in results:
        cells = " ".join(f"{getattr(r, a):9.3f}" for a in AXES)
        print(f"{r.paper_id:22s} {cells} {r.composite_score:9.3f}")

    agg = aggregate_benchmark_metrics(results)
    print()
    print("=== macro average (axes averaged only over papers where they apply) ===")
    for k, v in agg.items():
        print(f"  {k:26s}: {v}")

    if args.json:
        payload: Dict[str, Any] = {
            "aggregate": agg,
            "papers": [
                {
                    "paper_id": r.paper_id,
                    **{a: getattr(r, a) for a in AXES},
                    "composite_score": r.composite_score,
                    "n_pred_formulations": r.n_pred_formulations,
                    "n_gt_formulations": r.n_gt_formulations,
                    "n_matched_formulations": r.n_matched_formulations,
                    "n_verifier_errors": r.n_verifier_errors,
                    "axis_weights": r.axis_weights,
                    "structure_states": r.structure_states,
                    "matched_pairs": r.matched_pairs,
                }
                for r in results
            ],
            "notes": notes,
        }
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
