"""Paired, single-fault probes and positive controls on frozen development records."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from data.bundle import CURRENT, load_inputs
from data.gold import load_gold_suite
from polyformbench.decisions import check_decisions, decision_summary
from polyformbench.evaluator import evaluate_paper
from polyformbench.precision import CURRENT_SCORER
from polyformbench.registry import PolymerRegistry
from scripts.run_eval import _fingerprint

STRESS = "healing_eff_stress_pct"
STRAIN = "healing_eff_strain_pct"
PREVIOUS = "0.4.1"


def equivalents(gold):
    """Change units independently of the evaluator and permute all record lists."""
    scales = {
        "%": ("fraction", 0.01),
        "MPa": ("kPa", 1000),
        "C": ("K", 1),
        "MJ/m^3": ("J/cm³", 1),
        "kJ/mol": ("J/mol", 1000),
        "mol/cm^3": ("mol/m³", 1e6),
    }
    pred = gold.model_copy(deep=True)
    pred.formulations.reverse()
    for f in pred.formulations:
        f.components.reverse()
        f.branches.reverse()
        for b in f.branches:
            b.measurements.reverse()
            for m in b.measurements:
                m.unit, scale = scales[m.unit]
                m.value = m.value * scale + (273.15 if m.unit == "K" else 0)
                if m.std_dev is not None:
                    m.std_dev *= scale
    return pred


def swaps(gold):
    for i, f in enumerate(gold.formulations):
        for j, b in enumerate(f.branches):
            values = {m.kind.value: m.value for m in b.measurements}
            if not {STRESS, STRAIN} <= values.keys() or values[STRESS] == values[STRAIN]:
                continue
            pred = gold.model_copy(deep=True)
            pair = {m.kind.value: m for m in pred.formulations[i].branches[j].measurements}
            pair[STRESS].value, pair[STRAIN].value = values[STRAIN], values[STRESS]
            yield f"{f.sample_id}/{b.branch_id}", pred


def measure(pred, gold, reg):
    scores = {}
    for version in (PREVIOUS, CURRENT_SCORER):
        r = evaluate_paper(pred, gold, reg, scorer=version)
        scores[version] = {
            name: getattr(r, name)
            for name in ("measurement_f1", "protocol_f1", "complete_record_f1", "composite_score")
        }
    return scores


def rank_swap(gold):
    pred = gold.model_copy(deep=True)
    pair = {
        f.sample_id: m
        for f in pred.formulations
        for b in f.branches
        if b.branch_id == "heal_70C_4h_c1"
        for m in b.measurements
        if m.kind.value == STRESS
    }
    a, b = pair["WPU2"], pair["WPU3"]
    a.value, b.value = b.value, a.value
    return pred


def decision_controls(gold, reg):
    """Force a changed answer and then remove one required observation for each task."""
    for index, task in enumerate(check_decisions(gold, gold, reg)):
        pred = gold.model_copy(deep=True)
        branch_id = task["branch"]
        prop = "tensile_strength_MPa" if branch_id == "pristine" else STRESS
        targets = {}
        for f in pred.formulations:
            if f.sample_id in task["samples"]:
                branch = next(b for b in f.branches if b.branch_id == branch_id)
                m = next(m for m in branch.measurements if m.kind.value == prop)
                targets[f.sample_id] = (branch, m)
        if task["kind"] == "screen":
            sid = task["expected"][0]
            targets[sid][1].value = task["limits"][1]
        else:
            sid, other = task["samples"][:2]
            a, b = targets[sid][1], targets[other][1]
            a.value, b.value = b.value, a.value
        changed = check_decisions(pred, gold, reg)[index]
        branch, measurement = targets[sid]
        branch.measurements.remove(measurement)
        omitted = check_decisions(pred, gold, reg)[index]
        yield {
            "paper": gold.paper_id,
            "branch": branch_id,
            "kind": task["kind"],
            "mutation": changed["status"],
            "omission": omitted["status"],
        }


def run():
    suite, reg = load_gold_suite(), PolymerRegistry()
    cases, controls, checks, failures = [], [], [], []
    counts = Counter()
    challenges = []
    for pid, gold in suite.items():
        if gold.paper_level_ood:
            continue
        pred = equivalents(gold)
        scores = measure(pred, gold, reg)
        controls.append({"paper": pid, "scores": scores})
        counts.update(m.unit for f in pred.formulations for b in f.branches for m in b.measurements)
        if min(scores[CURRENT_SCORER].values()) != 1:
            failures.append(f"equivalent/{pid}")
        checks.extend(check_decisions(pred, gold, reg))
        challenges.extend(decision_controls(gold, reg))
        for field, swapped in swaps(gold):
            scores = measure(swapped, gold, reg)
            cases.append({"paper": pid, "field": field, "scores": scores})
            if max(scores[CURRENT_SCORER].values()) >= 1:
                failures.append(f"swap/{pid}/{field}")
    gold = suite["PMC8434390"]
    swapped = rank_swap(gold)
    ranking = {
        "paper": gold.paper_id,
        "scores": measure(swapped, gold, reg),
        "checks": check_decisions(swapped, gold),
    }
    if max(ranking["scores"][CURRENT_SCORER].values()) >= 1 or ranking["checks"][0]["status"] != "changed":
        failures.append("ranking/PMC8434390")
    if any(c["status"] != "correct" for c in checks):
        failures.append("equivalent_decisions")
    for c in challenges:
        if c["mutation"] != "changed" or c["omission"] != "unanswerable":
            failures.append(f"decision/{c['paper']}/{c['kind']}/{c['branch']}")
    missed = {
        v: sum(case["scores"][v]["measurement_f1"] == 1 for case in cases)
        for v in (PREVIOUS, CURRENT_SCORER)
    }
    if (len(cases), len(controls), sum(counts.values()), len(checks)) != (50, 21, 524, 10):
        failures.append("probe_coverage_changed")
    return {
        "bundle": CURRENT,
        "suite_sha256": _fingerprint(suite, load_inputs()),
        "scorer": CURRENT_SCORER,
        "n_swaps": len(cases),
        "undetected": missed,
        "converted_values": dict(counts),
        "decisions": decision_summary(checks),
        "decision_controls": challenges,
        "failures": failures,
        "rank_swap": ranking,
        "swaps": cases,
        "controls": controls,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/v0.4.2/reliability.json")
    path = parser.parse_args().out
    result = run()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(
        {
            k: v
            for k, v in result.items()
            if k not in ("swaps", "controls", "rank_swap", "decision_controls")
        }
    )
    raise SystemExit(int(bool(result["failures"])))
