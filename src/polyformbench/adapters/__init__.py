"""External extraction pipeline adapters for PolyFormBench."""

from typing import Dict, Type

from .base import (
    ABSTENTION_REASON_KEYS,
    ABSTENTION_SIGNAL_KEYS,
    BasePipelineAdapter,
    ExtractionRunResult,
    NativePolyFormAdapter,
    resolve_abstention_signal,
)
from .knowmat2 import KnowMat2Adapter
from .lematsynth import LeMatSynthAdapter
from .polyreader import PolyReaderAdapter

ADAPTER_REGISTRY: Dict[str, Type[BasePipelineAdapter]] = {
    "native": NativePolyFormAdapter,
    "polyreader": PolyReaderAdapter,
    "knowmat2": KnowMat2Adapter,
    "lematsynth": LeMatSynthAdapter,
}

__all__ = [
    "ABSTENTION_REASON_KEYS",
    "ABSTENTION_SIGNAL_KEYS",
    "ADAPTER_REGISTRY",
    "BasePipelineAdapter",
    "ExtractionRunResult",
    "KnowMat2Adapter",
    "LeMatSynthAdapter",
    "NativePolyFormAdapter",
    "PolyReaderAdapter",
    "resolve_abstention_signal",
]
