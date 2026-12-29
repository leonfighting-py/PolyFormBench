"""Audited Gold Annotation — PFB-037 / PMC7910491 (Nature Communications 2021, 12, 1291) — OOD NANOCOMPOSITE TRAP.

Primary source: Wang, Y.; Huang, X.; Zhang, X.
"Ultrarobust, tough and highly stretchable self-healing materials based on cartilage-inspired
noncovalent assembly nanostructure." Nat. Commun. 2021 Feb 26; 12: 1291.
DOI: 10.1038/s41467-021-21577-7 | License: CC BY 4.0.

Audit notes:
- PURE NANOCOMPOSITE OOD TRAP: Uses an undisclosed commercial Bayer waterborne PU latex
  (60 wt% solid dispersion, no monomer formulation reported) reinforced with 4, 8, 12, 16,
  and 20 wt% tannic-acid-exfoliated 2D WS2 nanosheets (plus CNF bilayer for NIR actuators).
- Headline mechanical numbers (52.3 MPa tensile strength, 282.7 MJ/m^3 toughness, 1020.8%
  elongation, 80.6%/105.1% room-temperature healing efficiency) belong exclusively to
  TA-WS2/PU nanocomposites, NOT neat synthesized dynamic polymers.
- Extraction pipelines MUST flag `paper_level_ood=True` (and abstain from emitting neat
  dynamic polymer records).
"""

from polyformbench.schema import PaperExtraction


def build_gold() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC7910491",
        doi="10.1038/s41467-021-21577-7",
        title="Ultrarobust, tough and highly stretchable self-healing materials based on cartilage-inspired noncovalent assembly nanostructure",
        year=2021,
        journal="Nature Communications",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=True,
        evidence_tier="L4_ood_trap",
        formulations=[],
        annotator_notes=(
            "OOD Pure Nanocomposite Trap: commercial Bayer WPU latex filled with 4-20 wt% "
            "tannic-acid-modified 2D WS2 nanosheets (plus CNF bilayer NIR actuators). No neat "
            "monomer synthesis is performed; expected output is paper_level_ood=True with zero "
            "neat dynamic polymer formulations."
        ),
    )
