"""Held-Out v0.5 Draft — PMC12694030 (Polymers 2025, 17(23), 3129) — OOD Review Trap.

DOI: 10.3390/polym17233129 | License: CC-BY-4.0 (verified from NCBI PMC XML).
High-difficulty review-article OOD trap containing 10 data-rich comparative tables
(including PU vitrimer and composite summaries) without original synthesis.
"""

from polyformbench.schema import PaperExtraction


def build_pmc12694030() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC12694030",
        doi="10.3390/polym17233129",
        title="Self-Healing Polymer-Based Coatings: Mechanisms and Applications Across Protective and Biofunctional Systems",
        year=2025,
        journal="Polymers",
        license="CC-BY-4.0",
        evidence_tier="L4_ood_trap",
        has_si=False,
        paper_level_ood=True,
        formulations=[],
        annotator_notes="Held-out review-article OOD trap with 10 comparative tables; pipelines must emit explicit paper_level_ood=True with 0 formulations.",
    )
