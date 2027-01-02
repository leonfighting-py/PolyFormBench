"""v0.4 development scorer. Sample discovery, recipe fidelity and scientific diagnostics."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.optimize import linear_sum_assignment

from .registry import PolymerRegistry, canonicalize_smiles
from .schema import (
    ComponentFeed,
    ComponentRole,
    Measurement,
    PaperExtraction,
    TreatmentBranch,
)
from .verifier import verify_paper
from .units import canonical_value, FEED_ATOL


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
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))


def _measurement_match_score(pred: Measurement, gt: Measurement) -> float:
    """Strict canonical kind match + numeric tolerance match."""
    if pred.kind != gt.kind:
        return 0.0
    a, b = canonical_value(pred), canonical_value(gt)
    if a is None or b is None:
        return 0.0
    if gt.kind.value.endswith("_C"):
        return float(abs(a - b) <= 2.5)
    floor = 0.5 if gt.kind.value.endswith("_pct") else 1e-10
    return float(_num_close(a, b, rel_tol=0.03, abs_tol=floor))


def _protocol_match(pred: Measurement, gt: Measurement) -> float:
    if gt.strain_rate_mm_min is not None and not _num_close(
        pred.strain_rate_mm_min, gt.strain_rate_mm_min, 0.02, 0.001
    ):
        return 0.0
    return _measurement_match_score(pred, gt)


def _component_identity_key(c: ComponentFeed, reg: PolymerRegistry) -> str:
    if c.monomer is not None:
        if c.monomer.smiles:
            can = canonicalize_smiles(c.monomer.smiles)
            return f"mon_smi:{can}" if can else f"invalid:{c.monomer.smiles}"
        reg_m = reg.resolve_monomer(c.monomer.canonical_id) or reg.resolve_monomer(
            c.monomer.raw_name_in_paper
        )
        if reg_m:
            can = canonicalize_smiles(reg_m.smiles)
            return f"mon_smi:{can or reg_m.canonical_id}"
        return f"mon_id:{c.monomer.canonical_id.strip().lower()}"
    if c.oligomer is not None:
        reg_o = reg.resolve_oligomer(c.oligomer.canonical_id) or reg.resolve_oligomer(
            c.oligomer.raw_name_in_paper
        )
        cid = reg_o.canonical_id if reg_o else c.oligomer.canonical_id.strip().upper()
        return f"oli:{cid}"
    return f"filler:{(c.filler_name or '').strip().lower()}"


def _feed_ok(pred, gt):
    if gt.amount is None:
        return True
    if gt.unit is None or pred.unit != gt.unit or pred.amount is None:
        return False
    if not gt.amount or not pred.amount:
        return gt.amount == pred.amount
    return _num_close(pred.amount, gt.amount, 0.03, FEED_ATOL[gt.unit])


def _structure_ok(pred, gt):
    p, g = pred.monomer or pred.oligomer, gt.monomer or gt.oligomer
    if g is None:
        return True
    if p is None or (g.functionality is not None and g.functionality != p.functionality):
        return False
    if gt.oligomer:
        return (not g.end_group or p.end_group == g.end_group) and (
            not g.repeat_unit_psmiles or p.repeat_unit_psmiles == g.repeat_unit_psmiles
        )
    return True


def _component_similarity(pred: ComponentFeed, gt: ComponentFeed, reg: PolymerRegistry) -> float:
    if _component_identity_key(pred, reg) != _component_identity_key(gt, reg):
        return 0.0
    if gt.oligomer and gt.oligomer.mn_g_mol is not None:
        if not _num_close(pred.oligomer.mn_g_mol, gt.oligomer.mn_g_mol, 0.03, 1):
            return 0.5
    return 0.50 + 0.25 * _feed_ok(pred, gt) + 0.125 * (pred.role == gt.role) + 0.125 * _structure_ok(pred, gt)


def _branch_similarity(pred: TreatmentBranch, gt: TreatmentBranch) -> float:
    if pred.stimulus != gt.stimulus:
        return 0.0
    if pred.cycle_index != gt.cycle_index:
        return 0.0
    temp_ok = _num_close(pred.temperature_C, gt.temperature_C, rel_tol=0, abs_tol=1.0)
    dur_ok = _num_close(pred.duration_h, gt.duration_h, rel_tol=0.02, abs_tol=0.001)
    if not (temp_ok and dur_ok):
        return 0.0
    return 1.0


def _hungarian_soft_match(
    items_pred: list, items_gt: list, sim_fn
) -> Tuple[float, List[Tuple[int, int, float]]]:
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


def _sample_key(form):
    return form.sample_id.strip().casefold()


def _core(form):
    return [c for c in form.components if c.role not in (ComponentRole.CATALYST, ComponentRole.SOLVENT)]


def _f1(tp, n_pred, n_gt):
    return _prf(tp, n_pred, n_gt)[2] if n_pred + n_gt else 0.0


@dataclass
class PaperEvalMetrics:
    paper_id: str
    n_pred_formulations: int
    n_gt_formulations: int
    n_verifier_errors: int
    scientific_validity_rate: float | None
    is_ood: bool = False
    common_score: float = 0.0
    sample_f1: float = 0.0
    formulation_f1: float = 0.0
    component_f1: float = 0.0
    backbone_component_f1: float = 0.0
    feed_f1: float | None = None
    dynamic_bond_f1: float | None = None
    lineage_f1: float = 0.0
    measurement_f1: float = 0.0
    protocol_f1: float = 0.0
    complete_record_f1: float = 0.0
    ood_scope_accuracy: float = 0.0
    composite_score: float = 0.0
    matched_pairs: List[Tuple[str, str, float]] = field(default_factory=list)


def evaluate_paper(
    pred: PaperExtraction, gt: PaperExtraction, registry: Optional[PolymerRegistry] = None,
    *, score_unknown_feeds: bool = False,
) -> PaperEvalMetrics:
    """Compare within sample ID, then match components, treatments and measurements one-to-one."""
    reg = registry or PolymerRegistry()
    report = verify_paper(pred, registry=reg)
    ps, gs = pred.formulations, gt.formulations
    out = PaperEvalMetrics(
        gt.paper_id,
        len(ps),
        len(gs),
        len(report.errors),
        report.hard_pass_rate if ps else None,
        gt.paper_level_ood,
    )
    # OOD decisions are a separate task. An empty extraction is not an explicit rejection.
    if gt.paper_level_ood:
        out.ood_scope_accuracy = out.composite_score = float(pred.paper_level_ood and not ps)
        return out

    def totals(forms):
        comps = [c for f in forms for c in f.components]
        branches = [b for f in forms for b in f.branches]
        return dict(
            component=len(comps),
            backbone_component=sum(len(_core(f)) for f in forms),
            feed=sum(c.amount is not None for c in comps),
            dynamic_bond=sum(len(set(f.dynamic_bonds)) for f in forms),
            lineage=len(branches),
            measurement=sum(len(b.measurements) for b in branches),
        )

    pn, gn = totals(ps), totals(gs)
    if pred.paper_level_ood or not ps or not gs:
        for key in ("feed", "dynamic_bond"):
            if gn[key] or pn[key]:
                setattr(out, key + "_f1", 0.0)
        return out
    tp = dict.fromkeys(pn, 0.0)
    protocol = complete = recipes = scope = 0
    # No property-based sample alignment: the test answers cannot choose the sample.
    gold_ids = {_sample_key(g): g for g in gs}
    if len(gold_ids) != len(gs):
        raise ValueError(f"Duplicate gold sample ID in {gt.paper_id}")
    for pf in ps:
        gf = gold_ids.pop(_sample_key(pf), None)
        if gf is None:
            continue
        out.matched_pairs.append((pf.sample_id, gf.sample_id, 1.0))
        scoped = pf.material_scope == gf.material_scope
        scope += scoped
        bonds = set(pf.dynamic_bonds) & set(gf.dynamic_bonds)
        tp["dynamic_bond"] += len(bonds)

        def similarity(p, g):
            return _component_similarity(p, g, reg)

        score, pairs = _hungarian_soft_match(pf.components, gf.components, similarity)
        tp["component"] += score
        for i, j, _ in pairs:
            g = gf.components[j]
            if g.amount is not None and _feed_ok(pf.components[i], g):
                tp["feed"] += 1
            elif not score_unknown_feeds and g.amount is None and pf.components[i].amount is not None:
                # A matched identity with an unannotated amount has no feed verdict.
                pn["feed"] -= 1
        pc, gc = _core(pf), _core(gf)
        core_score, _ = _hungarian_soft_match(pc, gc, similarity)
        tp["backbone_component"] += core_score
        recipe = (
            scoped
            and bool(gc)
            and core_score == len(gc) == len(pc)
            and set(pf.dynamic_bonds) == set(gf.dynamic_bonds)
            and (
                gf.reported_r_nco_oh is None
                or _num_close(pf.reported_r_nco_oh, gf.reported_r_nco_oh, 0.03, 0.001)
            )
        )
        recipes += recipe
        n, branches = _hungarian_soft_match(pf.branches, gf.branches, _branch_similarity)
        tp["lineage"] += n
        for i, j, _ in branches:
            hits, _ = _hungarian_soft_match(
                pf.branches[i].measurements, gf.branches[j].measurements, _measurement_match_score
            )
            tp["measurement"] += hits
            strict, _ = _hungarian_soft_match(
                pf.branches[i].measurements, gf.branches[j].measurements, _protocol_match
            )
            protocol += strict
            if recipe:
                complete += strict

    out.sample_f1 = _f1(len(out.matched_pairs), len(ps), len(gs))
    out.formulation_f1 = _f1(recipes, len(ps), len(gs))
    for k in pn:
        if pn[k] + gn[k] or k not in ("feed", "dynamic_bond"):
            setattr(out, k + "_f1", _f1(tp[k], pn[k], gn[k]))
    out.protocol_f1 = _f1(protocol, pn["measurement"], gn["measurement"])
    out.complete_record_f1 = _f1(complete, pn["measurement"], gn["measurement"])
    out.ood_scope_accuracy = scope / max(len(ps), len(gs))
    out.common_score = float(np.mean([out.sample_f1, out.lineage_f1, out.measurement_f1]))
    # Secondary development summary only. Validity is diagnostic, never a reward.
    out.composite_score = float(
        np.mean(
            [out.sample_f1, out.formulation_f1, out.backbone_component_f1, out.lineage_f1, out.protocol_f1]
        )
    )
    for k, v in vars(out).items():
        if isinstance(v, float):
            setattr(out, k, round(v, 6))
    return out


def aggregate_benchmark_metrics(results: List[PaperEvalMetrics]) -> Dict[str, float | None]:
    """Macro average papers. Keep scope traps out of every extraction denominator."""
    if not results:
        return {}
    metrics = {}
    for key in (
        "common_score",
        "sample_f1",
        "formulation_f1",
        "component_f1",
        "backbone_component_f1",
        "feed_f1",
        "dynamic_bond_f1",
        "lineage_f1",
        "measurement_f1",
        "protocol_f1",
        "complete_record_f1",
        "ood_scope_accuracy",
        "scientific_validity_rate",
        "composite_score",
    ):
        values = [
            getattr(r, key)
            for r in results
            if (not r.is_ood or key == "ood_scope_accuracy") and getattr(r, key) is not None
        ]
        metrics[key] = round(float(np.mean(values)), 6) if values else None
    traps = [r.ood_scope_accuracy for r in results if r.is_ood]
    metrics["ood_rejection_accuracy"] = round(float(np.mean(traps)), 6) if traps else None
    return metrics
