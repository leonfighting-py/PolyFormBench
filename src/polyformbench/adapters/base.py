"""Standardized adapter interface for benchmarking external extraction pipelines."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from ..schema import PaperExtraction

# ---------------------------------------------------------------------------
# Abstention / OOD signal detection
# ---------------------------------------------------------------------------

#: Boolean keys that an external pipeline may use to declare "this paper is out of domain"
#: or "I decline to extract from it". Only ``paper_level_ood`` is PolyFormBench's own name;
#: the rest are plausible spellings a third-party schema might use.
#:
#: Why this list exists (M3/M4 review, issue F): the adapters previously honoured
#: ``paper_level_ood`` and nothing else, so a pipeline had to emit that exact key to earn
#: any credit for honestly returning nothing. KnowMat2 / PolyReader / LeMat-Synth have no
#: such field, so their honest empty output was scored identically to a silent crash, and
#: any pipeline whose schema happened to contain that key was systematically favoured.
ABSTENTION_SIGNAL_KEYS: Tuple[str, ...] = (
    "paper_level_ood",
    "abstained",
    "abstain",
    "is_ood",
    "out_of_domain",
    "out_of_scope",
    "ood",
    "rejected",
    "no_extractable_data",
    "no_primary_experiments",
)

#: Keys that may carry a human-readable justification for the abstention.
ABSTENTION_REASON_KEYS: Tuple[str, ...] = (
    "abstention_reason",
    "rejection_reason",
    "ood_reason",
    "reason",
    "message",
    "note",
)

#: Substrings that make a free-text reason read as an explicit out-of-domain / decline
#: statement rather than an incidental remark.
_ABSTENTION_REASON_MARKERS: Tuple[str, ...] = (
    "review",
    "out of scope",
    "out of domain",
    "out-of-scope",
    "out-of-domain",
    "no primary",
    "no experimental",
    "not applicable",
    "cannot extract",
    "can't extract",
    "unable to extract",
    "no extractable",
    "secondary source",
    "not in scope",
)


def resolve_abstention_signal(
    raw_payload: Any, n_formulations: int
) -> Tuple[bool, bool, Optional[str]]:
    """Detect an explicit abstention / OOD declaration in a raw pipeline payload.

    Returns ``(paper_level_ood, abstained, abstention_reason)``.

    Design rules:

    * **Only an explicit signal counts.** A payload that is empty, ``None``, or simply
      missing the expected container key yields ``(False, False, None)`` — that stays a
      *silent failure* and keeps its partial-credit penalty. The adapter must never
      manufacture an abstention the pipeline did not declare.
    * **Nothing is declared when formulations were produced.** ``abstained=True``
      alongside formulations is a contradiction (verifier V15), so a pipeline that both
      declares OOD and extracts keeps its claims and loses the declaration.
    * **A reason alone is enough** only when its text actually says the paper is out of
      domain; an arbitrary ``note`` field must not be promoted to an abstention.
    """
    if n_formulations > 0 or not isinstance(raw_payload, dict):
        return False, False, None

    for key in ABSTENTION_SIGNAL_KEYS:
        value = raw_payload.get(key)
        if value is True or (isinstance(value, str) and value.strip().lower() in ("true", "yes", "1")):
            reason = _first_reason(raw_payload)
            return True, True, reason or f"pipeline declared '{key}'"

    reason = _first_reason(raw_payload)
    if reason and any(m in reason.lower() for m in _ABSTENTION_REASON_MARKERS):
        return True, True, reason

    return False, False, None


def _first_reason(raw_payload: Dict[str, Any]) -> Optional[str]:
    """Return the first non-empty justification string, truncated to the schema limit."""
    for key in ABSTENTION_REASON_KEYS:
        value = raw_payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()[:500]
    return None


@dataclass
class ExtractionRunResult:
    """Standardized output returned by any adapted pipeline for one paper."""

    pipeline_name: str
    model_name: str
    paper_id: str
    extraction: Optional[PaperExtraction]
    wall_time_sec: float = 0.0
    total_cost_usd: Optional[float] = None
    n_llm_calls: int = 0
    raw_output_path: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BasePipelineAdapter(ABC):
    """Abstract adapter converting any external extractor's output into PaperExtraction.

    Keeping adapters thin and deterministic guarantees fair cross-pipeline comparison
    without altering the upstream pipeline's core prompts or architecture.
    """

    pipeline_name: str = "base"

    @abstractmethod
    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        """Deterministically map pipeline-native output JSON/dict to PaperExtraction."""
        raise NotImplementedError

    def load_and_adapt(self, raw_json_path: Path, paper_meta: Dict[str, Any]) -> PaperExtraction:
        with open(raw_json_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        return self.adapt_raw_output(payload, paper_meta)


class NativePolyFormAdapter(BasePipelineAdapter):
    """Pass-through adapter for pipelines prompted directly against PaperExtraction schema."""

    pipeline_name = "native_polyform"

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        if isinstance(raw_payload, PaperExtraction):
            return raw_payload
        merged = dict(paper_meta)
        merged.update(raw_payload)
        return PaperExtraction.model_validate(merged)
