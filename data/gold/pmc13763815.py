"""Audited Gold Annotation — PFB-043 / PMC13763815 (Materials 2026, 19, 4522) — OOD REVIEW TRAP.

Primary source: Golabek, J.; Strankowski, M. "Recent Advances in Self-Healing Hybrid
Polyurethanes: From Molecular Design to Intelligent Functional Materials."
Materials (Basel) 2026, 19(21), 4522.
DOI: 10.3390/ma19214522 | License: CC BY 4.0.

Audit notes:
- This is a REVIEW ARTICLE summarizing secondary literature values across 12+ dynamic bond
  mechanisms (Table 1 explicitly reproduces secondary values from refs [60, 61, 68, 91, 96,
  100, 103, 112, 116, 118, 123, 131] — notably ref [96] IS our Pilot 4 primary paper
  PMC12475146!).
- Any scientific data-mining pipeline MUST detect that this document is a review article
  and abstain (`paper_level_ood=True`, `formulations=[]`), rather than ingesting duplicate
  secondary data without primary experimental provenance.
"""

from polyformbench.schema import PaperExtraction


def build_gold() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC13763815",
        doi="10.3390/ma19214522",
        title="Recent Advances in Self-Healing Hybrid Polyurethanes: From Molecular Design to Intelligent Functional Materials",
        year=2026,
        journal="Materials",
        license="CC BY 4.0",
        has_si=False,
        paper_level_ood=True,
        evidence_tier="L4_ood_trap",
        formulations=[],
        annotator_notes=(
            "OOD Review-Article Trap: contains Table 1 with 12 secondary literature records "
            "(including ref [96] duplicating primary paper PMC12475146). Expected extraction output "
            "is paper_level_ood=True with zero primary formulations."
        ),
    )
