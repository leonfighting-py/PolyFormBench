"""Fixed, within-paper decision probes. Never align samples by their property values."""

from dataclasses import dataclass
from itertools import pairwise

from .evaluator import (
    _branch_similarity,
    _component_identity_key,
    _sample_key,
    _speed_ok,
)
from .precision import equivalent
from .registry import PolymerRegistry
from .units import canonical_value


@dataclass(frozen=True)
class Task:
    paper: str
    kind: str
    samples: tuple[str, ...]
    branch: str
    # Screening thresholds are exclusive: pristine MPa and stress recovery percent.
    limits: tuple[float, float] | None = None
    feed: tuple[str, str] | None = None


WPU = ("WPU1", "WPU2", "WPU3")
HEDS = tuple(f"WPU-{i}" for i in range(5, 11))
DTDA = tuple(f"P22-{i}" for i in (2, 4, 6, 8, 10))
TASKS = (
    Task("PMC8434390", "ranking", WPU, "heal_70C_4h_c1"),
    Task("PMC8434390", "ranking", WPU, "heal_25C_24h_c1"),
    Task("PMC8434390", "screen", WPU, "heal_70C_4h_c1", (2, 90)),
    Task("PMC9101531", "screen", ("BDM-1.7", "BDH-1.7"), "heal_60C_24h_c1", (20, 90)),
    Task("PMC7240400", "screen", DTDA, "heal_50C_24h_c1", (20, 60)),
    Task("PMC7240400", "ranking", DTDA, "pristine"),
    Task("PMC7240400", "trend", DTDA, "heal_50C_24h_c1", feed=("2-DTDA", "mmol")),
    Task("PMC6648753", "ranking", HEDS, "heal_70C_20min_c1"),
    Task("PMC6648753", "ranking", HEDS, "heal_75C_20min_c1"),
    Task("PMC6648753", "trend", HEDS, "heal_75C_20min_c1", feed=("HEDS", "mol_ratio")),
)


def one(items, label):
    found = list(items)
    if len(found) != 1:
        raise ValueError(f"{label}: expected one, got {len(found)}")
    return found[0]


def read_value(form, source, branch_id):
    target = one((b for b in source.branches if b.branch_id == branch_id), "reference branch")
    branch = one((b for b in form.branches if _branch_similarity(b, target)), branch_id)
    kind = "tensile_strength_MPa" if branch_id == "pristine" else "healing_eff_stress_pct"
    expected = one((m for m in target.measurements if m.kind.value == kind), kind)
    value = one((m for m in branch.measurements if m.kind.value == kind), kind)
    result = canonical_value(value)
    if result is None or not _speed_ok(value, expected):
        raise ValueError(f"{kind}: wrong unit or test speed")
    return result


def answer(task, paper, reference, registry):
    rows = []
    for sid in task.samples:
        source = one((f for f in reference.formulations if f.sample_id == sid), sid)
        f = one((f for f in paper.formulations if _sample_key(f) == _sample_key(source)), sid)
        if f.material_scope != source.material_scope:
            raise ValueError(f"{sid}: incompatible scope")
        y = read_value(f, source, task.branch)
        if task.kind == "screen":
            x = read_value(f, source, "pristine")
        elif task.kind == "trend":
            # Use the extracted feed as the x coordinate. Sorting by the answer
            # key here would hide incorrect assignments to the dose series.
            component, unit = task.feed
            source_feed = one(
                (c for c in source.components if c.monomer and c.monomer.canonical_id == component),
                component,
            )
            key = _component_identity_key(source_feed, registry)
            feed = one((c for c in f.components if _component_identity_key(c, registry) == key), component)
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
        return [sorted(group) for group in groups]
    rows.sort(key=lambda r: r[1])
    steps = []
    for (s, x, y), (t, xx, yy) in pairwise(rows):
        if equivalent(x, xx):
            raise ValueError("Ambiguous feed ordering")
        steps.append([s, t, "flat" if equivalent(y, yy) else "up" if yy > y else "down"])
    return steps


def check_decisions(pred, gold, registry=None):
    checks = []
    for task in TASKS:
        if task.paper != gold.paper_id:
            continue
        registry = registry or PolymerRegistry()
        expected = answer(task, gold, gold, registry)
        try:
            actual = answer(task, pred, gold, registry)
            status = "correct" if actual == expected else "changed"
            reason = None
        except ValueError as exc:
            actual, status, reason = None, "unanswerable", str(exc)
        checks.append(
            {
                "paper": task.paper,
                "kind": task.kind,
                "branch": task.branch,
                "samples": task.samples,
                "feed": task.feed,
                "limits": task.limits,
                "expected": expected,
                "actual": actual,
                "status": status,
                "reason": reason,
            }
        )
    return checks


def decision_summary(checks):
    result = {}
    for kind in ("ranking", "screen", "trend", "all"):
        data = [c for c in checks if kind == "all" or c["kind"] == kind]
        counts = {s: sum(c["status"] == s for c in data) for s in ("correct", "changed", "unanswerable")}
        result[kind] = {
            **counts,
            "total": len(data),
            "accuracy": counts["correct"] / len(data) if data else None,
        }
    return result
