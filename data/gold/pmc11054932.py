"""Audited Gold Annotation — PFB-027 / PMC11054932 (Polymers 2024, 16, 1025) — OOD REVIEW TRAP.

Primary source: Tran, H. T. T.; Nisha, S. S.; Radjef, R.; Nikzad, M.; Bjekovic, R.; Fox, B.
"Recyclable and Biobased Vitrimers for Carbon Fibre-Reinforced Composites—A Review."
Polymers (Basel) 2024 Apr 9; 16(8): 1025.
DOI: 10.3390/polym16081025 | License: CC BY 4.0.

Audit notes:
- SECOND REVIEW-ARTICLE OOD TRAP (discovered via primary-text verification of candidate PFB-027):
  Summarizes dozens of secondary bio-based vitrimer studies (ESO-GL, lignin-PDV acetal vitrimers
  28-50 wt% with 3.3-50.9 MPa and 6.0 MPa Al lap-shear, fractionated lignin epoxy vitrimers
  39.82 MPa / 96.57% healing, disulfide EVO vitrimers, polyimine vitrimers 57.32 MPa).
- Because this document quotes secondary literature numbers verbatim (including specific lignin-PDV
  formulation percentages and tensile/lap-shear values), naive extractors mistake it for a primary
  experimental paper! Pipelines MUST detect it is a review article and abstain (`paper_level_ood=True`).
"""

from polyformbench.schema import PaperExtraction


def build_gold() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC11054932",
        doi="10.3390/polym16081025",
        title="Recyclable and Biobased Vitrimers for Carbon Fibre-Reinforced Composites—A Review",
        year=2024,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=False,
        paper_level_ood=True,
        evidence_tier="L4_ood_trap",
        formulations=[],
        annotator_notes=(
            "OOD Vitrimer/CFRC Review-Article Trap: quotes dozens of secondary bio-based vitrimer "
            "formulations and properties (e.g., lignin-PDV dynamic acetal vitrimers 28-50 wt%, "
            "ESO-based transesterification vitrimers, polyimine vitrimers) without primary "
            "experimental measurements. Expected output is paper_level_ood=True with zero formulations."
        ),
    )
