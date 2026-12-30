#!/usr/bin/env python3
"""Verify all Gold papers in data/gold/ and generate human sign-off audit sheets."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.gold import load_gold_suite  # noqa: E402
from polyformbench.audit_sheet import render_paper_audit_sheet  # noqa: E402


def main() -> int:
    out_dir = ROOT / "data" / "gold" / "audit_sheets"
    out_dir.mkdir(parents=True, exist_ok=True)

    suite = load_gold_suite()
    any_hard_error = False

    print(f"=== PolyFormBench M3 Gold Verification & Audit Sheet Generation ({len(suite)} papers) ===")
    print(f"{'Paper ID':14s} | {'Tier':22s} | {'Forms':5s} | {'Branches':8s} | {'Meas':4s} | {'Err':3s} | {'Warn':4s}")
    print("-" * 78)

    for pid, paper in suite.items():
        md, report = render_paper_audit_sheet(paper)
        out_path = out_dir / f"{pid}_audit.md"
        if out_path.exists() and "[x]" in out_path.read_text(encoding="utf-8").lower():
            print(f"Preserving human review edits in {out_path}")
        else:
            out_path.write_text(md, encoding="utf-8")

        n_b = sum(len(f.branches) for f in paper.formulations)
        n_m = sum(len(b.measurements) for f in paper.formulations for b in f.branches)
        print(
            f"{pid:14s} | {paper.evidence_tier:22s} | {len(paper.formulations):5d} | "
            f"{n_b:8d} | {n_m:4d} | {len(report.errors):3d} | {len(report.warnings):4d}"
        )
        if not report.passed:
            any_hard_error = True
            for err in report.errors:
                print(f"   [ERROR] {err.rule_id} @ {err.path}: {err.message}")

    if any_hard_error:
        print("\nFAILED: One or more gold papers have deterministic verifier errors!")
        return 1
    print(f"\nSUCCESS: All {len(suite)} gold papers passed all hard rules. Audit sheets written to {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
