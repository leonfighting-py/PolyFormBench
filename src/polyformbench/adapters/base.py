"""Standardized adapter interface for benchmarking external extraction pipelines."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

from ..schema import PaperExtraction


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
        if not isinstance(raw_payload, dict) or not isinstance(raw_payload.get("formulations"), list):
            raise ValueError("Expected a native formulations array")
        if raw_payload.get("paper_id", paper_meta["paper_id"]) != paper_meta["paper_id"]:
            raise ValueError("Prediction ID differs from filename")
        merged = dict(paper_meta)
        merged.update(raw_payload)
        return PaperExtraction.model_validate(merged)
