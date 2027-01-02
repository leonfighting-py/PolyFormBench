"""Strictly CC-BY-4.0 v0.5 held-out pilot split (disjoint from v0.4.1 dev split)."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path

from polyformbench.schema import PaperExtraction

from .pmc11991231 import build_pmc11991231
from .pmc12694030 import build_pmc12694030
from .pmc13363853 import build_pmc13363853
from .pmc13568437 import build_pmc13568437
from .pmc9222776 import build_pmc9222776
from .pmc9570760 import build_pmc9570760

ROOT = Path(__file__).resolve().parents[2]
HELDOUT_BUNDLE = "v0.5_heldout_draft"
HELDOUT_MANIFEST = ROOT / "data" / "sources_heldout_v05.json"
HELDOUT_PAPERS_DIR = ROOT / "data" / "heldout_papers"

HELDOUT_BUILDERS = {
    "PMC9570760": build_pmc9570760,
    "PMC13568437": build_pmc13568437,
    "PMC9222776": build_pmc9222776,
    "PMC11991231": build_pmc11991231,
    "PMC12694030": build_pmc12694030,
    "PMC13363853": build_pmc13363853,
}


def load_heldout_suite() -> dict[str, PaperExtraction]:
    return {pid: builder() for pid, builder in HELDOUT_BUILDERS.items()}


def load_heldout_inputs() -> dict[str, str]:
    manifest = json.loads(HELDOUT_MANIFEST.read_text(encoding="utf-8"))
    if set(manifest) != set(HELDOUT_BUILDERS):
        raise ValueError("Held-out manifest IDs differ from held-out builders")
    inputs = {}
    for pid, meta in sorted(manifest.items()):
        if not meta.get("unrestricted_cc_by") or meta.get("license") != "CC-BY-4.0":
            raise ValueError(f"{pid} is not verified unrestricted CC-BY-4.0")
        text = (HELDOUT_PAPERS_DIR / f"{pid}.md").read_text(encoding="utf-8")
        if sha256(text.encode("utf-8")).hexdigest() != meta["input_sha256"]:
            raise ValueError(f"Input digest mismatch for held-out paper {pid}")
        inputs[pid] = text
    return inputs
