"""PolyFormBench: Auditable benchmark for dynamic polymer formulation extraction."""

from .evaluator import PaperEvalMetrics, aggregate_benchmark_metrics, evaluate_paper
from .registry import PolymerRegistry, canonicalize_smiles
from .schema import (
    ComponentFeed,
    ComponentRole,
    DynamicBondType,
    EvidenceModality,
    FeedUnit,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MeasurementKind,
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    Provenance,
    StimulusType,
    TreatmentBranch,
)
from .verifier import Severity, VerificationIssue, VerificationReport, verify_formulation, verify_paper

__all__ = [
    "ComponentFeed",
    "ComponentRole",
    "DynamicBondType",
    "EvidenceModality",
    "FeedUnit",
    "FormulationRecord",
    "MaterialScope",
    "Measurement",
    "MeasurementKind",
    "MonomerSpec",
    "OligomerSpec",
    "PaperEvalMetrics",
    "PaperExtraction",
    "PolymerRegistry",
    "Provenance",
    "Severity",
    "StimulusType",
    "TreatmentBranch",
    "VerificationIssue",
    "VerificationReport",
    "aggregate_benchmark_metrics",
    "canonicalize_smiles",
    "evaluate_paper",
    "verify_formulation",
    "verify_paper",
]
