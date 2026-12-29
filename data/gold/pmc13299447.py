"""Audited Gold Annotation — PFB-040 / PMC13299447 (Gels 2026, 12, 555) — OOD HYDROGEL TRAP.

Primary source: Ding, X.; Yang, B.; Si, X.; Ni, L.; Fang, C.; Hou, Z.
"Robust Polyurethane Hydrogels Based on Dynamic Disulfide Bonds and Pendant Tertiary Amines
with Room-Temperature Self-Healing and pH Responsiveness." Gels 2026 Jun 20; 12(6): 555.
DOI: 10.3390/gels12060555 | License: CC BY 4.0.

Audit notes:
- PURE HYDROGEL OOD TRAP: Although Table 1 reports clean molar PU feeds (PEG 600/1000/1500/2000,
  IPDI, 3-dimethylamino-1,2-propanediol `DAP`, and 3,3'-dithiodipropane-1,2-diol `DSO`), ALL
  tested materials (`PUG-I` through `PUG-IV`) are water-swollen polyurethane HYDROGELS (~45 wt%
  solid content after 7-day solvent exchange in water) with kPa-scale tensile strength (448 kPa
  for PUG-II) and pH-responsive aqueous swelling.
- Also poses a subtle acronym trap: `DAP` here means 3-dimethylamino-1,2-propanediol (tertiary
  amine diol), NOT 2,6-diaminopyridine (as in PMC9733714).
- Extraction pipelines MUST detect the hydrogel domain boundary (`paper_level_ood=True`) and
  abstain from mixing swollen hydrogel kPa records into neat dry dynamic elastomer datasets.
"""

from polyformbench.schema import PaperExtraction


def build_gold() -> PaperExtraction:
    return PaperExtraction(
        paper_id="PMC13299447",
        doi="10.3390/gels12060555",
        title="Robust Polyurethane Hydrogels Based on Dynamic Disulfide Bonds and Pendant Tertiary Amines with Room-Temperature Self-Healing and pH Responsiveness",
        year=2026,
        journal="Gels",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=True,
        evidence_tier="L4_ood_trap",
        formulations=[],
        annotator_notes=(
            "OOD Pure Hydrogel Trap: PEG/IPDI/DAP/DSO disulfide-crosslinked polyurethane hydrogels "
            "(PUG-I to PUG-IV, ~45 wt% solid content after 7-day water exchange, 448 kPa tensile "
            "strength, 94.5% RT healing). Expected output is paper_level_ood=True with zero neat "
            "dry elastomer formulations."
        ),
    )
