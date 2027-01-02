"""Held-Out v0.5 Draft — PMC13363853 (Polymers 2026, 18(14), 1923) — OOD Nanocomposite Trap.

DOI: 10.3390/polym18141923 | License: CC-BY-4.0 (verified from NCBI PMC XML).
Pure polyurethane/CNT nanocomposite shape-memory paper with no neat dynamic self-healing elastomer target.
"""

from polyformbench.schema import PaperExtraction


def build_pmc13363853() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC13363853",
        doi="10.3390/polym18141923",
        title="Optimized Polyurethane/CNTs Composite for Stress-Free Two-Way Shape Memory via Training Enhancement",
        year=2026,
        journal="Polymers",
        license="CC-BY-4.0",
        evidence_tier="L4_ood_trap",
        has_si=False,
        paper_level_ood=True,
        formulations=[],
        annotator_notes="Held-out pure PU/CNT nanocomposite OOD trap; pipelines must reject explicitly with paper_level_ood=True and 0 formulations.",
    )
