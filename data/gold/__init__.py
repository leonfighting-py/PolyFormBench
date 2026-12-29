"""Audited Gold Benchmark Suite loader (Pilot v0.1 — 5 primary PMC CC-BY papers)."""

from __future__ import annotations

from typing import Dict, List

from polyformbench.schema import PaperExtraction

from . import pmc8434390, pmc9042070, pmc11851271, pmc12475146, pmc13763815

GOLD_BUILDERS = {
    "PMC8434390": pmc8434390.build_gold,
    "PMC9042070": pmc9042070.build_gold,
    "PMC11851271": pmc11851271.build_gold,
    "PMC12475146": pmc12475146.build_gold,
    "PMC13763815": pmc13763815.build_gold,
}


def load_gold_suite() -> Dict[str, PaperExtraction]:
    """Return all audited Gold PaperExtraction objects keyed by paper_id."""
    return {pid: builder() for pid, builder in GOLD_BUILDERS.items()}


def list_gold_paper_ids() -> List[str]:
    return list(GOLD_BUILDERS.keys())
