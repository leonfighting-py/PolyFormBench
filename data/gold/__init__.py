"""Audited Gold Benchmark Suite loader (M3 v0.2 — 15 primary PMC CC-BY papers)."""

from __future__ import annotations

from typing import Dict, List

from polyformbench.schema import PaperExtraction

from . import (
    pmc7910491,
    pmc8434390,
    pmc8979244,
    pmc9042070,
    pmc9639449,
    pmc9733714,
    pmc10323645,
    pmc11280686,
    pmc11851271,
    pmc12245132,
    pmc12475146,
    pmc12526580,
    pmc12786329,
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
    # Batch A (v0.2 expansion: Boronic ester, Dual disulfide+oxime, Phenol-carbamate vitrimer, Vinylogous urethane DLP, Polyimine vitrimer)
    "PMC9733714": pmc9733714.build_gold,
    "PMC12526580": pmc12526580.build_gold,
    "PMC12245132": pmc12245132.build_gold,
    "PMC12786329": pmc12786329.build_gold,
    "PMC10323645": pmc10323645.build_gold,
    # Batch B (v0.2 expansion: Quadruple+single H-bond, Catechol PTMEG Mn series, Mixed neat DA-PU+CNF, OOD WS2 nanocomposite trap, OOD PU hydrogel trap)
    "PMC8979244": pmc8979244.build_gold,
    "PMC9639449": pmc9639449.build_gold,
    "PMC11280686": pmc11280686.build_gold,
    "PMC7910491": pmc7910491.build_gold,
    "PMC13299447": pmc13299447.build_gold,
}


def load_gold_suite() -> Dict[str, PaperExtraction]:
    """Return all 15 audited Gold PaperExtraction objects keyed by paper_id."""
    return {pid: builder() for pid, builder in GOLD_BUILDERS.items()}


def list_gold_paper_ids() -> List[str]:
    return list(GOLD_BUILDERS.keys())
