"""Materialize the development input directory separately from review material."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE), str(BASE / "src")]
from polyformbench.audit_sheet import has_human_signoff
from polyformbench.verifier import verify_paper
from scripts.run_eval import (
    CURRENT,
    ROOT,
    _fingerprint,
    audit_sources,
    load_gold_suite,
    load_inputs,
)


def prepare(dest):
    suite, inputs = load_gold_suite(), load_inputs()
    if suite.keys() != inputs.keys():
        raise ValueError("Source and reference paper IDs differ")
    review = {}
    totals = Counter()
    for pid, paper in suite.items():
        evidence = audit_sources(paper, inputs[pid])
        report = verify_paper(paper)
        signed = has_human_signoff(
            (ROOT / "data/gold/audit_sheets" / f"{pid}_audit.md").read_text(encoding="utf-8")
        )
        review[pid] = {
            **evidence,
            "signed": signed,
            "errors": [i.message for i in report.errors],
            "warnings": [i.message for i in report.warnings],
        }
        totals.update(evidence["sources"])
        totals.update(evidence["text_checks"])
        totals.update(
            papers=1,
            samples=len(paper.formulations),
            errors=len(report.errors),
            warnings=len(report.warnings),
            gaps=len(evidence["review"]),
            signed=int(signed),
        )
        for f in paper.formulations:
            totals.update(
                components=len(f.components),
                branches=len(f.branches),
                measurements=sum(len(b.measurements) for b in f.branches),
            )
    dest.mkdir(parents=True, exist_ok=True)
    summary = {
        "bundle": CURRENT,
        "suite_sha256": _fingerprint(suite, inputs),
        "counts": totals,
        "review": review,
    }
    (dest / "review.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if totals["gaps"] or totals["errors"]:
        raise ValueError("Unresolved evidence or verifier errors. Inspect review.json")
    target = dest / "inputs"
    target.mkdir(exist_ok=True)
    unexpected = [p.name for p in target.iterdir() if p.name not in {f"{pid}.md" for pid in inputs}]
    if unexpected:
        raise ValueError(f"Unexpected files in extraction inputs: {unexpected}")
    for pid, md in inputs.items():
        (target / f"{pid}.md").write_bytes(md.encode())
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / CURRENT)
    result = prepare(parser.parse_args().out_dir)
    print(result["suite_sha256"], dict(result["counts"]))
