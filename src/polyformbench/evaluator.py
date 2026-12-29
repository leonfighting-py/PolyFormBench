"""Hierarchical Hungarian bipartite matching evaluator for PolyFormBench.

Evaluates predicted PaperExtraction against audited Ground Truth across 5 scientific axes:
1. Sample / Formulation Discovery F1 (optimal Hungarian matching)
2. Component & Chemical Structure F1 (RDKit canonical SMILES + oligomer repeat/Mn + feed match)
3. Dynamic Treatment Lineage F1 (pristine vs. healing/reprocessing branches: stimulus, T, t, cycle)
4. Protocol-Disambiguated Measurement F1 (strict canonical MeasurementKind + relative/absolute tolerance)
5. OOD Scope Rejection F1 & Deterministic Scientific Validity Rate
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.optimize import linear_sum_assignment

from .registry import PolymerRegistry, canonicalize_smiles
from .schema import (
    ComponentFeed,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MeasurementKind,
    PaperExtraction,
    TreatmentBranch,
)
from .verifier import verify_paper


def _prf(tp: float, pred_total: int, gt_total: int) -> Tuple[float, float, float]:
    prec = float(tp) / pred_total if pred_total > 0 else (1.0 if gt_total == 0 else 0.0)
    rec = float(tp) / gt_total if gt_total > 0 else (1.0 if pred_total == 0 else 0.0)
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return float(prec), float(rec), float(f1)


def _num_close(a: Optional[float], b: Optional[float], rel_tol: float = 0.05, abs_tol: float = 0.25) -> bool:
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(a - b) <= max(abs_tol, rel_tol * max(abs(a), abs(b)))


def _measurement_match_score(pred: Measurement, gt: Measurement) -> float:
    """Strict canonical kind match + numeric tolerance match."""
    if pred.kind != gt.kind:
        return 0.0
    # Temperature measurements use tighter absolute tolerance (2.5 C)
    if gt.kind in (
        MeasurementKind.TG_DSC_C,
        MeasurementKind.TG_DMA_C,
        MeasurementKind.TG_UNSPECIFIED_C,
        MeasurementKind.TD_5PCT_C,
    ):
        return 1.0 if _num_close(pred.value, gt.value, rel_tol=0.05, abs_tol=2.5) else 0.0
    # Percentage / efficiency measurements use 2.0 pp or 3% relative tolerance
    if gt.kind.value.endswith("_pct"):
        return 1.0 if _num_close(pred.value, gt.value, rel_tol=0.03, abs_tol=2.0) else 0.0
    return 1.0 if _num_close(pred.value, gt.value, rel_tol=0.03, abs_tol=0.15) else 0.0


def _component_identity_key(c: ComponentFeed, reg: PolymerRegistry) -> str:
    if c.monomer is not None:
        if c.monomer.smiles:
            can = canonicalize_smiles(c.monomer.smiles)
            if can:
                return f"mon_smi:{can}"
        reg_m = reg.resolve_monomer(c.monomer.canonical_id) or reg.resolve_monomer(c.monomer.raw_name_in_paper)
        if reg_m:
            can = canonicalize_smiles(reg_m.smiles)
            return f"mon_smi:{can or reg_m.canonical_id}"
        return f"mon_id:{c.monomer.canonical_id.strip().lower()}"
    if c.oligomer is not None:
        reg_o = reg.resolve_oligomer(c.oligomer.canonical_id) or reg.resolve_oligomer(c.oligomer.raw_name_in_paper)
        cid = reg_o.canonical_id if reg_o else c.oligomer.canonical_id.strip().upper()
        mn_bucket = int(round(c.oligomer.mn_g_mol / 50.0) * 50) if c.oligomer.mn_g_mol else 0
        return f"oli:{cid}:{mn_bucket}"
    return f"filler:{(c.filler_name or '').strip().lower()}"


def _component_similarity(pred: ComponentFeed, gt: ComponentFeed, reg: PolymerRegistry) -> float:
    p_key = _component_identity_key(pred, reg)
    g_key = _component_identity_key(gt, reg)
    if p_key != g_key:
        # Partial credit if oligomer family matches even when Mn is missing
        if p_key.startswith("oli:") and g_key.startswith("oli:") and p_key.split(":")[1] == g_key.split(":")[1]:
            return 0.5
        return 0.0
    # Identity matches: give 0.7 for identity + 0.3 for feed amount/unit match (or 1.0 if GT has no amount)
    if gt.amount is None:
        return 1.0
    if pred.amount is not None and pred.unit == gt.unit and _num_close(pred.amount, gt.amount, rel_tol=0.05, abs_tol=0.5):
        return 1.0
    return 0.7


def _branch_similarity(pred: TreatmentBranch, gt: TreatmentBranch) -> float:
    if pred.stimulus != gt.stimulus:
        return 0.0
    if pred.cycle_index != gt.cycle_index:
        return 0.0
    temp_ok = _num_close(pred.temperature_C, gt.temperature_C, rel_tol=0.05, abs_tol=2.0)
    dur_ok = _num_close(pred.duration_h, gt.duration_h, rel_tol=0.05, abs_tol=0.1)
    if not (temp_ok and dur_ok):
        return 0.0
    return 1.0


def _hungarian_soft_match(items_pred: list, items_gt: list, sim_fn) -> Tuple[float, List[Tuple[int, int, float]]]:
    if not items_pred or not items_gt:
        return 0.0, []
    mat = np.zeros((len(items_pred), len(items_gt)), dtype=float)
    for i, p in enumerate(items_pred):
        for j, g in enumerate(items_gt):
            mat[i, j] = sim_fn(p, g)
    row_ind, col_ind = linear_sum_assignment(-mat)
    pairs = []
    total = 0.0
    for r, c in zip(row_ind, col_ind):
        if mat[r, c] > 0.0:
            total += mat[r, c]
            pairs.append((int(r), int(c), float(mat[r, c])))
    return total, pairs


def _formulation_similarity(pred: FormulationRecord, gt: FormulationRecord, reg: PolymerRegistry) -> float:
    """Pairwise formulation affinity used to align predicted samples to GT samples."""
    id_match = 1.0 if pred.sample_id.strip().lower() == gt.sample_id.strip().lower() else 0.0

    comp_tp, _ = _hungarian_soft_match(
        pred.components, gt.components, lambda p, g: _component_similarity(p, g, reg)
    )
    _, _, comp_f1 = _prf(comp_tp, len(pred.components), len(gt.components))

    p_meas = [m for b in pred.branches for m in b.measurements]
    g_meas = [m for b in gt.branches for m in b.measurements]
    meas_tp, _ = _hungarian_soft_match(p_meas, g_meas, _measurement_match_score)
    _, _, meas_f1 = _prf(meas_tp, len(p_meas), len(g_meas))

    return 0.40 * id_match + 0.35 * comp_f1 + 0.25 * meas_f1


@dataclass
class PaperEvalMetrics:
    paper_id: str
    formulation_f1: float
    component_f1: float
    lineage_f1: float
    measurement_f1: float
    ood_scope_accuracy: float
    scientific_validity_rate: float
    composite_score: float
    n_pred_formulations: int
    n_gt_formulations: int
    n_verifier_errors: int
    matched_pairs: List[Tuple[str, str, float]] = field(default_factory=list)


def evaluate_paper(
    pred: PaperExtraction,
    gt: PaperExtraction,
    registry: Optional[PolymerRegistry] = None,
) -> PaperEvalMetrics:
    """Compare one predicted PaperExtraction against its audited Ground Truth."""
    reg = registry or PolymerRegistry()
    v_report = verify_paper(pred, registry=reg)

    # Align formulations via Hungarian matching
    _, pairs = _hungarian_soft_match(
        pred.formulations,
        gt.formulations,
        lambda p, g: _formulation_similarity(p, g, reg),
    )

    # Filter out spurious matches with very weak affinity (<0.25)
    valid_pairs = [(i, j, s) for i, j, s in pairs if s >= 0.25]
    _, _, form_f1 = _prf(float(len(valid_pairs)), len(pred.formulations), len(gt.formulations))

    # Aggregate component, branch lineage, measurement, and OOD scope accuracy
    comp_tp = 0.0
    comp_pred_n = sum(len(f.components) for f in pred.formulations)
    comp_gt_n = sum(len(f.components) for f in gt.formulations)

    branch_tp = 0.0
    branch_pred_n = sum(len(f.branches) for f in pred.formulations)
    branch_gt_n = sum(len(f.branches) for f in gt.formulations)

    meas_tp = 0.0
    meas_pred_n = sum(len(b.measurements) for f in pred.formulations for b in f.branches)
    meas_gt_n = sum(len(b.measurements) for f in gt.formulations for b in f.branches)

    scope_correct = 0
    matched_labels: List[Tuple[str, str, float]] = []

    for i, j, sim in valid_pairs:
        pf = pred.formulations[i]
        gf = gt.formulations[j]
        matched_labels.append((pf.sample_id, gf.sample_id, round(sim, 3)))

        if pf.material_scope == gf.material_scope:
            scope_correct += 1

        c_tp, _ = _hungarian_soft_match(
            pf.components, gf.components, lambda p, g: _component_similarity(p, g, reg)
        )
        comp_tp += c_tp

        b_tp, b_pairs = _hungarian_soft_match(pf.branches, gf.branches, _branch_similarity)
        branch_tp += b_tp

        # Measurements ONLY score when assigned to the correct TreatmentBranch!
        for bi, bj, _ in b_pairs:
            m_tp, _ = _hungarian_soft_match(
                pf.branches[bi].measurements,
                gf.branches[bj].measurements,
                _measurement_match_score,
            )
            meas_tp += m_tp

    if len(gt.formulations) == 0 and len(pred.formulations) > 0:
        comp_f1 = 0.0
        lineage_f1 = 0.0
        meas_f1 = 0.0
    else:
        _, _, comp_f1 = _prf(comp_tp, comp_pred_n, comp_gt_n)
        _, _, lineage_f1 = _prf(branch_tp, branch_pred_n, branch_gt_n)
        _, _, meas_f1 = _prf(meas_tp, meas_pred_n, meas_gt_n)

    # OOD scope accuracy on paper-level OOD traps or matched formulations
    if gt.paper_level_ood:
        ood_acc = 1.0 if (pred.paper_level_ood or all(f.material_scope != MaterialScope.NEAT_DYNAMIC_POLYMER for f in pred.formulations)) else 0.0
    elif valid_pairs:
        ood_acc = scope_correct / len(valid_pairs)
    else:
        ood_acc = 1.0 if (len(gt.formulations) == 0 and len(pred.formulations) == 0) else 0.0

    # Weighted composite benchmark score (reflecting polymer formulation scientific priorities)
    composite = (
        0.15 * form_f1
        + 0.25 * comp_f1
        + 0.20 * lineage_f1
        + 0.25 * meas_f1
        + 0.15 * v_report.hard_pass_rate
    )

    return PaperEvalMetrics(
        paper_id=gt.paper_id,
        formulation_f1=round(form_f1, 4),
        component_f1=round(comp_f1, 4),
        lineage_f1=round(lineage_f1, 4),
        measurement_f1=round(meas_f1, 4),
        ood_scope_accuracy=round(ood_acc, 4),
        scientific_validity_rate=round(v_report.hard_pass_rate, 4),
        composite_score=round(composite, 4),
        n_pred_formulations=len(pred.formulations),
        n_gt_formulations=len(gt.formulations),
        n_verifier_errors=len(v_report.errors),
        matched_pairs=matched_labels,
    )


def aggregate_benchmark_metrics(results: List[PaperEvalMetrics]) -> Dict[str, float]:
    """Compute macro-averaged benchmark scores across a set of evaluated papers."""
    if not results:
        return {}
    keys = [
        "formulation_f1",
        "component_f1",
        "lineage_f1",
        "measurement_f1",
        "ood_scope_accuracy",
        "scientific_validity_rate",
        "composite_score",
    ]
    return {k: round(float(np.mean([getattr(r, k) for r in results])), 4) for k in keys}
