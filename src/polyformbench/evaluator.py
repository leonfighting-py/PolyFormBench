"""Hierarchical Hungarian bipartite matching evaluator for PolyFormBench.

Evaluates a predicted ``PaperExtraction`` against audited Ground Truth across
seven axes:

1. ``formulation_f1``            — sample discovery (optimal Hungarian matching)
2. ``component_f1``              — reactant identity (structure tri-state) + feed amount
3. ``lineage_f1``                — pristine vs. healing/reprocessing branches
4. ``measurement_f1``            — protocol-disambiguated values, credited only inside the
                                   correct branch
5. ``ood_scope_accuracy``        — out-of-domain rejection / scope labelling
6. ``provenance_recall``         — GT-anchored field-level provenance coverage
7. ``scientific_validity_rate``  — GT-anchored hard-rule pass rate of matched predictions

Design rules that the scoring must satisfy (each is asserted in ``tests/test_core.py``):

* **No free credit for abstention.** A pipeline that outputs nothing on an in-scope
  paper scores 0.0, because every recall axis and the GT-anchored validity rate
  are zero. Declared rejection is only rewarded on L4 OOD traps.
* **No free credit for silent emptiness.** On a trap paper, ``abstained=True`` or
  ``paper_level_ood=True`` is required for full credit; an undeclared empty output
  earns partial credit only.
* **Provenance is scored.** Stripping every provenance anchor is no longer free.
* **Structure is tri-state.** A correct structure beats an omitted structure,
  which beats a wrong structure — hiding SMILES must never be the winning strategy.
* **Axes that do not apply are excluded, not defaulted to 1.0.** For a GT paper with
  zero formulations the extraction axes are not applicable and the composite is
  renormalised over the remaining axes.
* **OOD omission is penalised.** ``ood_scope_accuracy`` is anchored to GT, not to the
  matching result: recall uses the GT OOD sample count as its denominator and precision
  uses the predicted sample count. Silently dropping an out-of-domain sample therefore
  costs the axis exactly like mislabelling it, and fabricating one costs precision.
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
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    TreatmentBranch,
)
from .verifier import Severity, verify_formulation, verify_paper

# ---------------------------------------------------------------------------
# Composite weighting
# ---------------------------------------------------------------------------

#: Raw axis weights. Axes that are not applicable for a given paper are dropped and
#: the remaining weights are renormalised to sum to 1.0.
AXIS_WEIGHTS: Dict[str, float] = {
    "formulation_f1": 0.12,
    "component_f1": 0.20,
    "lineage_f1": 0.16,
    "measurement_f1": 0.20,
    "ood_scope_accuracy": 0.12,
    "provenance_recall": 0.10,
    "scientific_validity_rate": 0.10,
}

#: Axes that require at least one GT formulation to be meaningful.
EXTRACTION_AXES = (
    "formulation_f1",
    "component_f1",
    "lineage_f1",
    "measurement_f1",
    "provenance_recall",
)

#: Structural credit for a matched component pair (see ``_component_match``).
STRUCTURE_CREDIT: Dict[str, float] = {
    "match": 1.0,             # canonical SMILES / oligomer family+Mn agree
    "name_only": 0.8,         # correct name, structure omitted by the pipeline
    "wrong_structure": 0.35,  # correct name, but a different (or unparseable) structure
    "mismatch": 0.0,          # different chemical entity
}

#: Multiplier applied when the GT reports a feed amount that the prediction misses.
FEED_MISMATCH_FACTOR = 0.7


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


def _norm(name: Optional[str]) -> str:
    return (name or "").strip().lower()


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


# ---------------------------------------------------------------------------
# Component identity with explicit structure tri-state
# ---------------------------------------------------------------------------

def _resolve_entry(mon: MonomerSpec, reg: PolymerRegistry):
    return reg.resolve_monomer(mon.canonical_id) or reg.resolve_monomer(mon.raw_name_in_paper)


def _monomer_structure_state(pred: MonomerSpec, gt: MonomerSpec, reg: PolymerRegistry) -> str:
    """Classify a predicted monomer against its GT counterpart.

    Returns one of ``match`` / ``name_only`` / ``wrong_structure`` / ``mismatch``.
    """
    p_declared = bool(pred.smiles and pred.smiles.strip())
    g_declared = bool(gt.smiles and gt.smiles.strip())

    p_smi = canonicalize_smiles(pred.smiles) if p_declared else None
    g_smi = canonicalize_smiles(gt.smiles) if g_declared else None

    p_entry = _resolve_entry(pred, reg)
    g_entry = _resolve_entry(gt, reg)

    if g_smi is None and g_entry is not None:
        g_smi = canonicalize_smiles(g_entry.smiles)

    name_agree = (
        _norm(pred.canonical_id) == _norm(gt.canonical_id)
        or _norm(pred.raw_name_in_paper) == _norm(gt.raw_name_in_paper)
        or (p_entry is not None and g_entry is not None and p_entry.canonical_id == g_entry.canonical_id)
    )

    # An explicitly supplied but unparseable SMILES is a wrong structure, not a missing one.
    if p_declared and p_smi is None:
        return "wrong_structure" if name_agree else "mismatch"

    if p_smi is not None and g_smi is not None:
        if p_smi == g_smi:
            return "match"
        return "wrong_structure" if name_agree else "mismatch"

    if p_smi is not None and g_smi is None:
        # GT carries no structure at all: fall back to name agreement.
        return "match" if name_agree else "mismatch"

    if p_smi is None and g_smi is not None:
        # Pipeline omitted the structure. Registry-resolvable names still earn partial credit.
        if p_entry is not None and canonicalize_smiles(p_entry.smiles) == g_smi:
            return "name_only"
        return "name_only" if name_agree else "mismatch"

    return "match" if name_agree else "mismatch"


def _oligomer_family(oli: OligomerSpec, reg: PolymerRegistry) -> str:
    reg_o = reg.resolve_oligomer(oli.canonical_id) or reg.resolve_oligomer(oli.raw_name_in_paper)
    return reg_o.canonical_id if reg_o else oli.canonical_id.strip().upper()


def _oligomer_structure_state(pred: OligomerSpec, gt: OligomerSpec, reg: PolymerRegistry) -> str:
    if _oligomer_family(pred, reg) != _oligomer_family(gt, reg):
        return "mismatch"
    if gt.mn_g_mol is None:
        return "match"
    if pred.mn_g_mol is None:
        return "name_only"
    if _num_close(pred.mn_g_mol, gt.mn_g_mol, rel_tol=0.10, abs_tol=100.0):
        return "match"
    return "wrong_structure"


def _component_match(
    pred: ComponentFeed, gt: ComponentFeed, reg: PolymerRegistry
) -> Tuple[float, str]:
    """Return ``(similarity, structure_state)`` for one component pair."""
    if gt.monomer is not None:
        if pred.monomer is None:
            return 0.0, "mismatch"
        state = _monomer_structure_state(pred.monomer, gt.monomer, reg)
    elif gt.oligomer is not None:
        if pred.oligomer is None:
            return 0.0, "mismatch"
        state = _oligomer_structure_state(pred.oligomer, gt.oligomer, reg)
    else:
        state = "match" if _norm(pred.filler_name) == _norm(gt.filler_name) and _norm(gt.filler_name) else "mismatch"

    base = STRUCTURE_CREDIT[state]
    if base == 0.0:
        return 0.0, state

    if gt.amount is None:
        return base, state
    if (
        pred.amount is not None
        and pred.unit == gt.unit
        and _num_close(pred.amount, gt.amount, rel_tol=0.05, abs_tol=0.5)
    ):
        return base, state
    return base * FEED_MISMATCH_FACTOR, state


def _component_similarity(pred: ComponentFeed, gt: ComponentFeed, reg: PolymerRegistry) -> float:
    return _component_match(pred, gt, reg)[0]


def _component_has_provenance(c: ComponentFeed) -> bool:
    return any(
        x is not None
        for x in (
            c.provenance,
            c.monomer.provenance if c.monomer else None,
            c.oligomer.provenance if c.oligomer else None,
        )
    )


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
    id_match = 1.0 if _norm(pred.sample_id) == _norm(gt.sample_id) else 0.0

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
    provenance_recall: float
    scientific_validity_rate: float
    composite_score: float
    n_pred_formulations: int
    n_gt_formulations: int
    n_matched_formulations: int
    n_verifier_errors: int
    axis_weights: Dict[str, float] = field(default_factory=dict)
    structure_states: Dict[str, int] = field(default_factory=dict)
    matched_pairs: List[Tuple[str, str, float]] = field(default_factory=list)


def evaluate_paper(
    pred: PaperExtraction,
    gt: PaperExtraction,
    registry: Optional[PolymerRegistry] = None,
) -> PaperEvalMetrics:
    """Compare one predicted PaperExtraction against its audited Ground Truth.

    Raises RuntimeError when RDKit is unavailable and any structure is compared
    (see ``registry.ensure_chemistry_backend``).
    """
    reg = registry or PolymerRegistry()
    v_report = verify_paper(pred, registry=reg)

    n_gt = len(gt.formulations)
    n_pred = len(pred.formulations)

    # --- Align formulations via Hungarian matching ---
    _, pairs = _hungarian_soft_match(
        pred.formulations,
        gt.formulations,
        lambda p, g: _formulation_similarity(p, g, reg),
    )
    # Filter out spurious matches with very weak affinity (<0.25)
    valid_pairs = [(i, j, s) for i, j, s in pairs if s >= 0.25]
    _, _, form_f1 = _prf(float(len(valid_pairs)), n_pred, n_gt)

    # --- Aggregate per-axis true positives ---
    comp_tp = 0.0
    comp_pred_n = sum(len(f.components) for f in pred.formulations)
    comp_gt_n = sum(len(f.components) for f in gt.formulations)

    branch_tp = 0.0
    branch_pred_n = sum(len(f.branches) for f in pred.formulations)
    branch_gt_n = sum(len(f.branches) for f in gt.formulations)

    meas_tp = 0.0
    meas_pred_n = sum(len(b.measurements) for f in pred.formulations for b in f.branches)
    meas_gt_n = sum(len(b.measurements) for f in gt.formulations for b in f.branches)

    prov_tp = 0
    prov_gt_n = 0

    scope_correct = 0
    ood_scope_correct = 0
    validity_pass = 0
    structure_states: Dict[str, int] = {}
    matched_labels: List[Tuple[str, str, float]] = []

    for i, j, sim in valid_pairs:
        pf = pred.formulations[i]
        gf = gt.formulations[j]
        matched_labels.append((pf.sample_id, gf.sample_id, round(sim, 3)))

        if pf.material_scope == gf.material_scope:
            scope_correct += 1
            if gf.material_scope != MaterialScope.NEAT_DYNAMIC_POLYMER:
                ood_scope_correct += 1

        # GT-anchored validity: does the *predicted* counterpart pass all hard rules?
        f_issues = verify_formulation(pf, registry=reg)
        if not any(iss.severity == Severity.ERROR for iss in f_issues):
            validity_pass += 1

        # Components (structure tri-state + feed) and component provenance
        c_tp, c_pairs = _hungarian_soft_match(
            pf.components, gf.components, lambda p, g: _component_match(p, g, reg)[0]
        )
        comp_tp += c_tp
        for ci, cj, _ in c_pairs:
            state = _component_match(pf.components[ci], gf.components[cj], reg)[1]
            structure_states[state] = structure_states.get(state, 0) + 1
            if _component_has_provenance(gf.components[cj]):
                prov_gt_n += 1
                if _component_has_provenance(pf.components[ci]):
                    prov_tp += 1

        # Branches, and measurements credited ONLY inside the correct branch
        b_tp, b_pairs = _hungarian_soft_match(pf.branches, gf.branches, _branch_similarity)
        branch_tp += b_tp
        for bi, bj, _ in b_pairs:
            m_tp, m_pairs = _hungarian_soft_match(
                pf.branches[bi].measurements,
                gf.branches[bj].measurements,
                _measurement_match_score,
            )
            meas_tp += m_tp
            for mi, mj, _ in m_pairs:
                g_meas = gf.branches[bj].measurements[mj]
                p_meas = pf.branches[bi].measurements[mi]
                if g_meas.provenance is not None:
                    prov_gt_n += 1
                    if p_meas.provenance is not None:
                        prov_tp += 1

    _, _, comp_f1 = _prf(comp_tp, comp_pred_n, comp_gt_n)
    _, _, lineage_f1 = _prf(branch_tp, branch_pred_n, branch_gt_n)
    _, _, meas_f1 = _prf(meas_tp, meas_pred_n, meas_gt_n)

    # --- OOD scope accuracy ---
    #
    # Defect fixed here (M3/M4 review, issue B):
    # the axis used to be ``scope_correct / len(valid_pairs)``, whose denominator only
    # contains *matched* formulation pairs. A pipeline that silently dropped every
    # out-of-domain sample therefore never entered the denominator and scored a perfect
    # 1.0 on this axis, while an honest pipeline that extracted and mislabelled them was
    # penalised. Measured before the fix on PMC11851271 (3 CNT composites):
    #   dropping all 3 OOD samples   -> ood_scope_accuracy 1.0000, composite 0.8938
    #   mislabelling them as neat    -> ood_scope_accuracy 0.5000, composite 0.8900
    # i.e. omission was strictly better than an honest mistake.
    #
    # The axis is now anchored to GT instead of to the matching result:
    #   * ``ood_recall``    — of the OOD-scoped samples that exist in GT, how many were
    #     both discovered *and* labelled with the correct scope. Denominator is the GT
    #     OOD sample count, so a silently dropped OOD sample costs recall.
    #   * ``scope_precision`` — of all predicted formulations, how many carry the correct
    #     scope. Denominator is ``n_pred``, so fabricated samples cost precision.
    # The two are combined with an F1 so that neither omission nor fabrication is free.
    # ``n_gt_ood == 0`` (a pure in-scope paper) falls back to scope precision alone.
    declared_rejection = bool(pred.paper_level_ood or pred.abstained)
    n_gt_ood = sum(
        1 for f in gt.formulations if f.material_scope != MaterialScope.NEAT_DYNAMIC_POLYMER
    )

    if gt.paper_level_ood:
        if declared_rejection:
            ood_acc = 1.0
        elif n_pred == 0:
            # Nothing extracted, but the pipeline never said why: partial credit only.
            ood_acc = 0.5
        else:
            in_scope_claims = [
                f for f in pred.formulations if f.material_scope == MaterialScope.NEAT_DYNAMIC_POLYMER
            ]
            ood_acc = 0.0 if in_scope_claims else 1.0
    elif declared_rejection:
        # A paper-level rejection claim on an in-scope paper is a *false* OOD judgement and
        # must cost the OOD axis even when the per-sample scopes happen to match. Without
        # this branch, "declare the paper OOD and then extract everything anyway" scored 1.0.
        ood_acc = 0.0
    elif n_gt == 0:
        # Degenerate empty GT on a non-trap paper: only an empty prediction is consistent.
        ood_acc = 1.0 if n_pred == 0 else 0.0
    else:
        scope_precision = (scope_correct / n_pred) if n_pred > 0 else 0.0
        if n_gt_ood > 0:
            ood_recall = ood_scope_correct / n_gt_ood
            ood_acc = (
                (2.0 * ood_recall * scope_precision / (ood_recall + scope_precision))
                if (ood_recall + scope_precision) > 0
                else 0.0
            )
        else:
            # No OOD sample in GT: omission cannot be measured, so the axis degrades to
            # "did the pipeline avoid inventing an out-of-domain claim".
            ood_acc = scope_precision

    # --- Provenance recall (GT-anchored) ---
    prov_recall = (prov_tp / prov_gt_n) if prov_gt_n > 0 else 0.0

    # --- GT-anchored scientific validity ---
    if n_gt > 0:
        validity = validity_pass / n_gt
    else:
        # No GT formulations: only a declared rejection counts as a valid outcome.
        validity = 1.0 if (declared_rejection and n_pred == 0) else 0.0

    axes = {
        "formulation_f1": form_f1,
        "component_f1": comp_f1,
        "lineage_f1": lineage_f1,
        "measurement_f1": meas_f1,
        "ood_scope_accuracy": ood_acc,
        "provenance_recall": prov_recall,
        "scientific_validity_rate": validity,
    }

    # Drop axes that are not applicable and renormalise.
    applicable = dict(AXIS_WEIGHTS)
    if n_gt == 0:
        for ax in EXTRACTION_AXES:
            applicable.pop(ax, None)
    elif prov_gt_n == 0:
        applicable.pop("provenance_recall", None)

    total_w = sum(applicable.values())
    norm_weights = {k: round(w / total_w, 6) for k, w in applicable.items()}
    composite = sum(norm_weights[k] * axes[k] for k in norm_weights)

    # Axes excluded from the composite are reported as 0.0 (not applicable), never as 1.0,
    # so that macro-averages and leaderboards cannot be inflated by degenerate empty-vs-empty
    # comparisons. ``axis_weights`` records exactly which axes were scored.
    for ax in axes:
        if ax not in norm_weights:
            axes[ax] = 0.0

    return PaperEvalMetrics(
        paper_id=gt.paper_id,
        formulation_f1=round(axes["formulation_f1"], 4),
        component_f1=round(axes["component_f1"], 4),
        lineage_f1=round(axes["lineage_f1"], 4),
        measurement_f1=round(axes["measurement_f1"], 4),
        ood_scope_accuracy=round(axes["ood_scope_accuracy"], 4),
        provenance_recall=round(axes["provenance_recall"], 4),
        scientific_validity_rate=round(axes["scientific_validity_rate"], 4),
        composite_score=round(composite, 4),
        n_pred_formulations=n_pred,
        n_gt_formulations=n_gt,
        n_matched_formulations=len(valid_pairs),
        n_verifier_errors=len(v_report.errors),
        axis_weights=norm_weights,
        structure_states=structure_states,
        matched_pairs=matched_labels,
    )


def aggregate_benchmark_metrics(results: List[PaperEvalMetrics]) -> Dict[str, float]:
    """Macro-average benchmark scores across evaluated papers.

    An axis is averaged only over the papers where it was applicable (i.e. where it
    appears in ``PaperEvalMetrics.axis_weights``), so L4 trap papers do not drag the
    extraction axes toward zero and in-scope papers do not inflate OOD rejection.
    ``composite_score`` is always averaged over all papers.
    """
    if not results:
        return {}
    keys = [
        "formulation_f1",
        "component_f1",
        "lineage_f1",
        "measurement_f1",
        "ood_scope_accuracy",
        "provenance_recall",
        "scientific_validity_rate",
    ]
    out: Dict[str, float] = {}
    for k in keys:
        vals = [getattr(r, k) for r in results if k in r.axis_weights]
        out[k] = round(float(np.mean(vals)), 4) if vals else 0.0
    out["composite_score"] = round(float(np.mean([r.composite_score for r in results])), 4)
    out["n_papers"] = float(len(results))
    return out
