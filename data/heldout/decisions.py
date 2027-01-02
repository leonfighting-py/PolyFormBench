"""Fixed within-paper downstream scientific decision probes for the v0.5 held-out pilot split."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise

from polyformbench.decisions import decision_summary, one
from polyformbench.evaluator import (
    _branch_similarity,
    _component_identity_key,
    _sample_key,
    _speed_ok,
)
from polyformbench.precision import equivalent
from polyformbench.registry import PolymerRegistry
from polyformbench.units import canonical_value


@dataclass(frozen=True)
class HeldoutTask:
    paper: str
    kind: str  # "ranking" | "screen" | "trend"
    samples: tuple[str, ...]
    branch: str
    prop: str
    screen_prop: str | None = None
    limits: tuple[float, float] | None = None  # (pristine_limit, branch_limit)
    feed: tuple[str, str] | None = None  # (canonical_id, feed_unit)


EOTB = ("EOtB1P", "EOtB1.5P", "EOtB2P", "EOtB2.5P", "EOtB3P")
BDB_NEAT_CTRL = ("PTE-BDB0", "PTE-BDB25", "PTE-BDB50")
ASB_SERIES = ("0.4-ASB-ECO", "0.6-ASB-ECO", "0.8-ASB-ECO", "1.0-ASB-ECO", "1.2-ASB-ECO")

HELDOUT_TASKS = (
    # PMC13568437: monotonic tensile strength, non-monotonic scratch healing peaking at EOtB2P,
    # joint strength>15 MPa & scratch healing>90% screen -> ["EOtB2P"], and PTMG dose trend.
    HeldoutTask("PMC13568437", "ranking", EOTB, "pristine", "tensile_strength_MPa"),
    HeldoutTask("PMC13568437", "ranking", EOTB, "heal_180C_30min_c1", "healing_eff_unspecified_pct"),
    HeldoutTask(
        "PMC13568437",
        "screen",
        EOTB,
        "heal_180C_30min_c1",
        "healing_eff_unspecified_pct",
        screen_prop="tensile_strength_MPa",
        limits=(15.0, 90.0),
    ),
    HeldoutTask("PMC13568437", "trend", EOTB, "pristine", "tensile_strength_MPa", feed=("PTMG", "mmol")),
    # PMC9222776: DSC Tg ranking & BDB ratio dose trend (enforcing strict scope & DSC vs DMA separation).
    HeldoutTask("PMC9222776", "ranking", BDB_NEAT_CTRL, "pristine", "Tg_DSC_C"),
    # PMC11991231: DMA Tg ranking & ASB mass dose trend across 5 formulations.
    HeldoutTask("PMC11991231", "ranking", ASB_SERIES, "pristine", "Tg_DMA_C"),
    HeldoutTask("PMC11991231", "trend", ASB_SERIES, "pristine", "Tg_DMA_C", feed=("ASB_VAN_MDA", "g")),
)


def _read_prop(form, source, branch_id: str, kind: str) -> float:
    target = one((b for b in source.branches if b.branch_id == branch_id), "reference branch")
    branch = one((b for b in form.branches if _branch_similarity(b, target)), branch_id)
    expected = one((m for m in target.measurements if m.kind.value == kind), kind)
    value = one((m for m in branch.measurements if m.kind.value == kind), kind)
    result = canonical_value(value)
    if result is None or not _speed_ok(value, expected):
        raise ValueError(f"{kind}: wrong unit or test speed")
    return result


def answer_heldout_task(task: HeldoutTask, paper, reference, registry: PolymerRegistry):
    rows = []
    for sid in task.samples:
        source = one((f for f in reference.formulations if f.sample_id == sid), sid)
        f = one((f for f in paper.formulations if _sample_key(f) == _sample_key(source)), sid)
        if f.material_scope != source.material_scope:
            raise ValueError(f"{sid}: incompatible scope")
        y = _read_prop(f, source, task.branch, task.prop)
        if task.kind == "screen":
            x = _read_prop(f, source, "pristine", task.screen_prop or "tensile_strength_MPa")
        elif task.kind == "trend":
            cid, unit = task.feed
            source_feed = one(
                (c for c in source.components if (c.monomer or c.oligomer) and (c.monomer or c.oligomer).canonical_id == cid),
                cid,
            )
            key = _component_identity_key(source_feed, registry)
            feed = one((c for c in f.components if _component_identity_key(c, registry) == key), cid)
            if feed.unit != unit or feed.amount is None:
                raise ValueError(f"{sid}: unavailable feed")
            x = feed.amount
        else:
            x = None
        rows.append((sid, x, y))

    if task.kind == "screen":
        lo, hi = task.limits
        return sorted(
            s for s, x, y in rows if x > lo and not equivalent(x, lo) and y > hi and not equivalent(y, hi)
        )
    if task.kind == "ranking":
        groups = []
        last = None
        for sid, _, y in sorted(rows, key=lambda r: -r[2]):
            if not equivalent(y, last):
                groups.append([])
                last = y
            groups[-1].append(sid)
        return [sorted(g) for g in groups]

    rows.sort(key=lambda r: r[1])
    steps = []
    for (s, x, y), (t, xx, yy) in pairwise(rows):
        if equivalent(x, xx):
            raise ValueError("Ambiguous feed ordering")
        steps.append([s, t, "flat" if equivalent(y, yy) else "up" if yy > y else "down"])
    return steps


def check_heldout_decisions(pred, gold, registry: PolymerRegistry | None = None) -> list[dict]:
    reg = registry or PolymerRegistry()
    checks = []
    for task in HELDOUT_TASKS:
        if task.paper != gold.paper_id:
            continue
        expected = answer_heldout_task(task, gold, gold, reg)
        try:
            actual = answer_heldout_task(task, pred, gold, reg)
            status = "correct" if actual == expected else "changed"
            reason = None
        except ValueError as exc:
            actual, status, reason = None, "unanswerable", str(exc)
        checks.append(
            {
                "paper": task.paper,
                "kind": task.kind,
                "branch": task.branch,
                "prop": task.prop,
                "samples": task.samples,
                "expected": expected,
                "actual": actual,
                "status": status,
                "reason": reason,
            }
        )
    return checks


__all__ = ["HELDOUT_TASKS", "HeldoutTask", "answer_heldout_task", "check_heldout_decisions", "decision_summary"]
