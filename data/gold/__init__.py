"""Development annotations for 25 PMC papers with individual license terms."""

from __future__ import annotations

from typing import Dict, List

from polyformbench.schema import PaperExtraction
from data.bundle import ARCHIVE, CURRENT
from .revisions import revise

from . import (
    pmc6648753,
    pmc7240400,
    pmc7604760,
    pmc7910491,
    pmc8434390,
    pmc8979244,
    pmc9042070,
    pmc9101531,
    pmc9347211,
    pmc9414639,
    pmc9639449,
    pmc9733714,
    pmc9969235,
    pmc10323645,
    pmc11054932,
    pmc11280686,
    pmc11701728,
    pmc11851271,
    pmc12245132,
    pmc12475146,
    pmc12526580,
    pmc12786329,
    pmc12894954,
    pmc13299447,
    pmc13763815,
)

GOLD_BUILDERS = {
    # Pilot 5 (v0.1)
    "PMC8434390": pmc8434390.build_gold,
    "PMC9042070": pmc9042070.build_gold,
    "PMC11851271": pmc11851271.build_gold,
    "PMC12475146": pmc12475146.build_gold,
    "PMC13763815": pmc13763815.build_gold,
    # Batch A (v0.2: Boronic ester, Dual disulfide+oxime, Phenol-carbamate vitrimer, Vinylogous urethane DLP, Polyimine vitrimer)
    "PMC9733714": pmc9733714.build_gold,
    "PMC12526580": pmc12526580.build_gold,
    "PMC12245132": pmc12245132.build_gold,
    "PMC12786329": pmc12786329.build_gold,
    "PMC10323645": pmc10323645.build_gold,
    # Batch B (v0.2: Quadruple+single H-bond, Catechol PTMEG Mn series, Mixed neat DA-PU+CNF, OOD WS2 nanocomposite trap, OOD PU hydrogel trap)
    "PMC8979244": pmc8979244.build_gold,
    "PMC9639449": pmc9639449.build_gold,
    "PMC11280686": pmc11280686.build_gold,
    "PMC7910491": pmc7910491.build_gold,
    "PMC13299447": pmc13299447.build_gold,
    # Batch C (v0.3: Ortho/para disulfide+ultrasound WPU, Carbamate H-bond BDM/BDH, Hindered urea decrosslinking+OOD GF/CNT, NIPU transcarbonation vitrimer, OOD vitrimer review trap)
    "PMC7240400": pmc7240400.build_gold,
    "PMC9101531": pmc9101531.build_gold,
    "PMC12894954": pmc12894954.build_gold,
    "PMC7604760": pmc7604760.build_gold,
    "PMC11054932": pmc11054932.build_gold,
    # Batch D (v0.3: Multi-temp disulfide WPU, Curcumin boronic+phenol-carbamate solvent-assisted PU, Silk multi-H-bond HM-PU, Mixed PET-DA-PU+Al/Na2SO4 composite, S-transalkylation vitrimer+OOD ionogels)
    "PMC6648753": pmc6648753.build_gold,
    "PMC11701728": pmc11701728.build_gold,
    "PMC9347211": pmc9347211.build_gold,
    "PMC9414639": pmc9414639.build_gold,
    "PMC9969235": pmc9969235.build_gold,
}


def load_gold_suite(bundle=CURRENT) -> Dict[str, PaperExtraction]:
    """Return fresh draft records for the specified source bundle."""
    if bundle not in (ARCHIVE, CURRENT):
        raise ValueError(f"Unknown bundle {bundle}")
    suite = {pid: builder() for pid, builder in GOLD_BUILDERS.items()}
    return revise(suite) if bundle == CURRENT else suite


def list_gold_paper_ids() -> List[str]:
    return list(GOLD_BUILDERS.keys())
