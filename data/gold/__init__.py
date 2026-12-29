"""Audited Gold Benchmark Suite loader (Pilot v0.1 — 5 primary PMC papers).

Eligibility note (M3/M4 review, issue A)
----------------------------------------
Two of the five gold papers (PMC9042070, PMC11851271) are licensed **CC BY-NC** and are
marked ``eligible_for_public_bench=False`` / ``verification_status=ineligible`` in the M2
corpus manifest ``data/corpus/oa_candidates_v1.csv``. They are perfectly valid *annotations*
— M3's job is "is it labelled correctly" — but they cannot be redistributed in a public
benchmark release.

Nothing used to cross-check this, so the gold suite could silently contain papers that may
not be published, and ``run_eval.py`` folded them into the headline aggregate. This module
now exposes :func:`gold_eligibility`, which reads the M2 manifest and reports, per gold
paper, whether it may appear in a public release.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional, TypedDict

from polyformbench.schema import PaperExtraction

from . import pmc8434390, pmc9042070, pmc11851271, pmc12475146, pmc13763815

GOLD_BUILDERS = {
    "PMC8434390": pmc8434390.build_gold,
    "PMC9042070": pmc9042070.build_gold,
    "PMC11851271": pmc11851271.build_gold,
    "PMC12475146": pmc12475146.build_gold,
    "PMC13763815": pmc13763815.build_gold,
}

#: M2 corpus manifest, the single source of truth for publication eligibility.
CORPUS_MANIFEST = Path(__file__).resolve().parents[1] / "corpus" / "oa_candidates_v1.csv"


class GoldEligibility(TypedDict):
    """Publication-eligibility record for one gold paper."""

    paper_id: str
    license: str
    eligible_for_public_bench: bool
    verification_status: str
    reason: str


def load_gold_suite() -> Dict[str, PaperExtraction]:
    """Return all audited Gold PaperExtraction objects keyed by paper_id.

    All five papers are returned regardless of publication eligibility — the annotations
    are valid and are needed for internal development. Use :func:`gold_eligibility` (or
    ``run_eval.py``, which applies it automatically) to decide what may be published.
    """
    return {pid: builder() for pid, builder in GOLD_BUILDERS.items()}


def list_gold_paper_ids() -> List[str]:
    return list(GOLD_BUILDERS.keys())


def _read_manifest(manifest_path: Optional[Path] = None) -> Dict[str, Dict[str, str]]:
    path = manifest_path or CORPUS_MANIFEST
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["pmcid"]: row for row in csv.DictReader(f) if row.get("pmcid")}


def _licenses_agree(gold_license: str, manifest_license: str) -> bool:
    """Compare licenses ignoring version numbers and spacing.

    ``"CC BY 4.0"`` (gold) and ``"CC BY"`` (manifest) describe the same license; the
    manifest records the family, the annotation records the version.
    """
    def norm(value: str) -> str:
        return " ".join(value.upper().replace("-", " ").split())

    g, m = norm(gold_license), norm(manifest_license)
    if g == m:
        return True
    # The manifest may carry only the family (e.g. "CC BY" vs "CC BY 4.0").
    return g.startswith(m + " ") or m.startswith(g + " ")


def gold_eligibility(
    manifest_path: Optional[Path] = None,
) -> Dict[str, GoldEligibility]:
    """Cross-check every gold paper against the M2 corpus manifest.

    A paper is eligible only when the manifest says so. Two cases are deliberately
    *not* eligible:

    * ``eligible_for_public_bench`` is ``False`` — e.g. a CC BY-NC paper.
    * the paper is **absent from the manifest** — eligibility is then unverified, and
      unverified must never be treated as eligible for a public release.

    A manifest that cannot be read yields the same conservative result.
    """
    manifest = _read_manifest(manifest_path)
    out: Dict[str, GoldEligibility] = {}

    for pid, builder in GOLD_BUILDERS.items():
        gold_license = builder().license
        row = manifest.get(pid)

        if row is None:
            out[pid] = GoldEligibility(
                paper_id=pid,
                license=gold_license,
                eligible_for_public_bench=False,
                verification_status="not_in_manifest",
                reason=(
                    "paper is absent from the M2 corpus manifest, so its publication "
                    "eligibility is unverified"
                ),
            )
            continue

        raw = str(row.get("eligible_for_public_bench", "")).strip().lower()
        eligible = raw == "true"
        manifest_license = row.get("license", "")
        status = row.get("verification_status", "")

        reason = "eligible for public release"
        if not eligible:
            reason = (
                f"manifest marks it ineligible (license {manifest_license!r}, "
                f"status {status!r})"
            )
        elif manifest_license and gold_license and not _licenses_agree(
            gold_license, manifest_license
        ):
            # A license disagreement between the gold annotation and the manifest is a
            # curation defect in its own right; refuse to publish until it is resolved.
            eligible = False
            status = "license_mismatch"
            reason = (
                f"gold license {gold_license!r} disagrees with manifest license "
                f"{manifest_license!r}"
            )

        out[pid] = GoldEligibility(
            paper_id=pid,
            license=gold_license,
            eligible_for_public_bench=eligible,
            verification_status=status,
            reason=reason,
        )

    return out


def public_gold_paper_ids(manifest_path: Optional[Path] = None) -> List[str]:
    """Gold paper IDs that may be included in a public benchmark release."""
    return [
        pid
        for pid, rec in gold_eligibility(manifest_path).items()
        if rec["eligible_for_public_bench"]
    ]


def internal_only_gold_paper_ids(manifest_path: Optional[Path] = None) -> List[str]:
    """Gold paper IDs that must stay internal (valid annotation, not publishable)."""
    return [
        pid
        for pid, rec in gold_eligibility(manifest_path).items()
        if not rec["eligible_for_public_bench"]
    ]
