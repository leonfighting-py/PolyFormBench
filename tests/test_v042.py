"""Reliability controls use only offline draft annotations."""

import json

import pytest

from data.gold import load_gold_suite
from polyformbench.decisions import check_decisions, decision_summary
from polyformbench.evaluator import evaluate_paper
from polyformbench.precision import (
    APPROXIMATE,
    CHART_BOUNDS,
    absolute_bound,
    duration_equal,
)
from polyformbench.schema import EvidenceModality
from scripts import run_eval
from scripts.build_leaderboard import build_leaderboard
from scripts.check_reliability import rank_swap, run

SUITE = load_gold_suite()
WPU = SUITE["PMC8434390"]


def test_all_paired_controls():
    report = run()
    assert report["failures"] == []
    assert report["undetected"] == {"0.4.1": 8, "0.4.2": 0}
    assert report["decisions"]["all"]["correct"] == len(report["decision_controls"]) == 10
    rank = report["rank_swap"]
    assert rank["scores"]["0.4.1"]["composite_score"] == 1
    assert rank["scores"]["0.4.2"]["complete_record_f1"] == pytest.approx(35 / 37, abs=1e-6)
    assert rank["checks"][0]["expected"][0] == ["WPU3"]
    assert rank["checks"][0]["actual"][0] == ["WPU2"]


def test_reference_only_bounds_and_chart_calibration(monkeypatch):
    exercised = set()
    for pid, paper in SUITE.items():
        for f in paper.formulations:
            for b in f.branches:
                for m in b.measurements:
                    if absolute_bound(pid, f, b, m):
                        exercised.add((pid, f.sample_id, b.branch_id, m.kind.value))
    assert exercised == set(APPROXIMATE)
    gold = SUITE["PMC11851271"].model_copy(deep=True)
    pred = gold.model_copy(deep=True)
    tg = pred.formulations[0].branches[0].measurements[-1]
    tg.value += 2.5
    assert evaluate_paper(pred, gold).measurement_f1 == 1
    tg.value += 0.01
    tg.provenance.modality = EvidenceModality.MAIN_CHART_FIGURE
    assert evaluate_paper(pred, gold).measurement_f1 < 1
    form = gold.formulations[0]
    branch = form.branches[0]
    target = branch.measurements[-1]
    target.provenance = target.provenance.model_copy(
        update={"modality": EvidenceModality.MAIN_CHART_FIGURE}
    )
    with pytest.raises(ValueError, match="Uncalibrated"):
        evaluate_paper(pred, gold)
    key = (gold.paper_id, form.sample_id, branch.branch_id, target.kind.value)
    monkeypatch.setitem(CHART_BOUNDS, key, 3.0)
    assert evaluate_paper(pred, gold).measurement_f1 == 1


def test_precise_feed_and_treatment():
    pred = WPU.model_copy(deep=True)
    pred.formulations[0].components[0].amount += 0.01
    assert evaluate_paper(pred, WPU, scorer="0.4.1").feed_f1 == 1
    assert evaluate_paper(pred, WPU).feed_f1 < 1
    pred.formulations[0].branches[1].temperature_C += 1
    assert evaluate_paper(pred, WPU).lineage_f1 < 1
    assert duration_equal(20 / 60, 0.3333) and duration_equal(24 + 1 / 3, 24.33)
    assert not duration_equal(23.9, 24)
    with pytest.raises(ValueError):
        evaluate_paper(pred, WPU, scorer="0.4.99")


def test_alias_equivalence_and_isomer_difference():
    gold = SUITE["PMC6648753"]
    pred = gold.model_copy(deep=True)
    f = pred.formulations[0]
    f.sample_id = " WPU–5 "
    c = next(c for c in f.components if c.monomer and c.monomer.canonical_id == "HEDS")
    c.monomer.canonical_id = "BHEDS"
    c.monomer.smiles = None
    assert evaluate_paper(pred, gold).composite_score == 1
    assert all(c["status"] == "correct" for c in check_decisions(pred, gold))
    other = SUITE["PMC7240400"]
    pred = other.model_copy(deep=True)
    pred.formulations[1].components[-1] = pred.formulations[2].components[-1]
    assert evaluate_paper(pred, other).formulation_f1 < 1


def test_missing_duplicate_and_tied_results():
    p = WPU.model_copy(deep=True)
    p.formulations[2].branches[2].measurements[-1].value = 96.14
    checks = check_decisions(p, WPU)
    assert checks[0]["status"] == "changed"
    assert checks[0]["actual"][0] == ["WPU2", "WPU3"]
    p.formulations[2].branches[2].measurements.pop()
    checks = check_decisions(p, WPU)
    assert decision_summary(checks)["all"]["accuracy"] == 1 / 3
    assert decision_summary(checks)["all"]["unanswerable"] == 2
    p.formulations.append(p.formulations[0])
    assert all(c["status"] == "unanswerable" for c in check_decisions(p, WPU))


def test_screen_boundary_and_trend():
    p = WPU.model_copy(deep=True)
    p.formulations[1].branches[2].measurements[-1].value = 90
    result = check_decisions(p, WPU)[-1]
    assert result["actual"] == [] and result["status"] == "changed"
    gold = SUITE["PMC7240400"]
    p = gold.model_copy(deep=True)
    a, b = [
        next(c for c in f.components if c.monomer and c.monomer.canonical_id == "2-DTDA")
        for f in p.formulations
        if f.sample_id in ("P22-2", "P22-4")
    ]
    a.amount, b.amount = b.amount, a.amount
    assert check_decisions(p, gold)[-1]["status"] == "changed"


def test_versions_and_triage(tmp_path, monkeypatch):
    for pid, g in SUITE.items():
        paper = rank_swap(g) if g.paper_id == WPU.paper_id else g
        (tmp_path / f"{pid}.json").write_text(paper.model_dump_json())
    new, old = tmp_path / "new", tmp_path / "old"
    report = run_eval.run_evaluation("native", tmp_path, new)
    assert report["decision_summary"]["all"]["changed"] == 1
    assert report["review_counts"] == {"decision": 1, "output_mismatch": 1}
    assert report["overall"]["measurement_f1"] < 1
    before = run_eval.run_evaluation("native", tmp_path, old, scorer="0.4.1")
    assert before["overall"]["measurement_f1"] == 1
    assert before["suite_sha256"] == report["suite_sha256"]
    with pytest.raises(ValueError, match="different suites"):
        build_leaderboard([old, new], tmp_path / "bad.md", tmp_path / "bad.csv")
    build_leaderboard([new], tmp_path / "ok.md", tmp_path / "ok.csv")
    assert "decision_accuracy" in (tmp_path / "ok.csv").read_text()
    with pytest.raises(ValueError, match="incompatible"):
        run_eval.run_evaluation("native", tmp_path, old, bundle="v0.4", scorer="0.4.2")
    (tmp_path / "PMC7240400.json").write_text("{")
    original = run_eval.evaluate_paper

    def broken(pred, gt, *args, **kwargs):
        if gt.paper_id == WPU.paper_id:
            raise ValueError("synthetic scoring failure")
        return original(pred, gt, *args, **kwargs)

    monkeypatch.setattr(run_eval, "evaluate_paper", broken)
    failed = run_eval.run_evaluation("native", tmp_path, new)
    assert failed["review_counts"] == {"scorer": 1, "submission": 1}
    assert not failed["overall"] and not failed["decision_summary"]
    assert json.loads((new / "eval_summary.json").read_text())["complete"] is False


def test_adapter_retention_and_reference_faults_are_distinct(tmp_path, monkeypatch):
    raw = {
        "samples": [
            {"sample_id": "WPU1", "properties": [{"name": "unknown_property", "value": 42, "unit": "u"}]}
        ]
    }
    (tmp_path / "PMC8434390.json").write_text(json.dumps(raw))
    original = run_eval.check_decisions

    def invalid_task(pred, gt, *args):
        if gt.paper_id == "PMC7240400":
            raise ValueError("invalid reference cohort")
        return original(pred, gt, *args)

    monkeypatch.setattr(run_eval, "check_decisions", invalid_task)
    report = run_eval.run_evaluation("polyreader", tmp_path, tmp_path / "eval")
    assert report["review_counts"]["adapter_retention"] == 1
    assert report["review_counts"]["gold_or_task"] == 1
    assert report["reference_errors"] == {"PMC7240400": "invalid reference cohort"}
    assert "PMC7240400" not in report["missing_prediction_ids"]
    assert not report["overall"]
