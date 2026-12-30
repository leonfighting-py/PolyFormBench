"""Offline v0.4 acceptance probes. No original extraction systems are invoked."""

from pathlib import Path
import json

import pytest

from data.gold import load_gold_suite
from polyformbench import (
    ComponentRole,
    Measurement,
    MeasurementKind,
    evaluate_paper,
    verify_paper,
    StimulusType,
    aggregate_benchmark_metrics,
)
from polyformbench.adapters import PolyReaderAdapter, KnowMat2Adapter, LeMatSynthAdapter
from polyformbench.adapters.diagnostics import conversion_counts
from polyformbench.audit_sheet import has_human_signoff, render_paper_audit_sheet
from polyformbench.evaluator import _measurement_match_score
from scripts.run_eval import run_evaluation
from scripts.build_leaderboard import build_leaderboard

ROOT = Path(__file__).resolve().parents[1]
META = {"paper_id": "test"}
SUITE = load_gold_suite()


@pytest.fixture
def wpu():
    gold = SUITE["PMC6648753"]
    pred = gold.model_copy(deep=True)
    return gold, pred, next(f for f in pred.formulations if f.sample_id == "WPU-8")


def test_feed_swap_is_detected_even_if_total_is_conserved(wpu):
    gold, pred, form = wpu
    by_id = {c.monomer.canonical_id: c for c in form.components if c.monomer}
    a, b = by_id["BDO"], by_id["HEDS"]
    assert (a.amount, b.amount) == (0.04, 0.16)
    a.amount, b.amount = b.amount, a.amount
    r = evaluate_paper(pred, gold)
    assert r.sample_f1 == r.measurement_f1 == 1
    assert r.formulation_f1 == 7 / 8
    assert max(r.feed_f1, r.component_f1, r.complete_record_f1, r.composite_score) < 1


@pytest.mark.parametrize("field", ["end_group", "functionality", "role", "bonds", "mn", "cycle", "protocol"])
def test_scientific_mutations(wpu, field):
    gold, pred, f = wpu
    oli = f.components[0].oligomer
    if field == "end_group":
        oli.end_group = "NH2"
    if field == "functionality":
        oli.functionality = 3
    if field == "mn":
        oli.mn_g_mol = 2000
    if field == "role":
        f.components[0].role = ComponentRole.CHAIN_EXTENDER
    if field == "bonds":
        f.dynamic_bonds = []
    if field == "cycle":
        f.branches[-1].cycle_index = 2
    if field == "protocol":
        f.branches[-1].measurements[0].kind = MeasurementKind.HEALING_EFF_STRAIN_PCT
    score = evaluate_paper(pred, gold)
    assert score.complete_record_f1 < 1 and score.composite_score < 1


@pytest.mark.parametrize(
    "kind,x,unit,y,target",
    [
        ("tensile_strength_MPa", 1500, "kPa", 1.5, "MPa"),
        ("Tg_DMA_C", 273.15, "K", 0, "°C"),
        ("Ea_kJ_mol", 40000, "J/mol", 40, "kJ/mol"),
        ("toughness_MJ_m3", 5, "J/cm³", 5, "MJ/m^3"),
        ("healing_eff_stress_pct", 0.95, "fraction", 95, "%"),
        ("crosslink_density_mol_cm3", 50, "mol/m³", 0.00005, "mol/cm^3"),
    ],
)
def test_unit_conversion(kind, x, unit, y, target):
    m = Measurement(kind=kind, value=x, unit=unit)
    g = Measurement(kind=kind, value=y, unit=target)
    assert _measurement_match_score(m, g) == 1
    assert _measurement_match_score(g.model_copy(update={"unit": "kg"}), g) == 0


def test_wrong_dimensions_and_swapped_treatments(wpu):
    gold, pred, f = wpu
    a, b = f.branches[1], f.branches[-1]
    a.measurements, b.measurements = b.measurements, a.measurements
    assert evaluate_paper(pred, gold).measurement_f1 < 1
    for form in pred.formulations:
        for branch in form.branches:
            for m in branch.measurements:
                m.unit = "kg"
    r = evaluate_paper(pred, gold)
    assert r.measurement_f1 == r.complete_record_f1 == 0
    assert r.n_verifier_errors >= 55


def test_empty_run_never_gets_ood_credit():
    rs = [
        evaluate_paper(g.model_copy(update={"paper_level_ood": False, "formulations": []}), g)
        for g in SUITE.values()
    ]
    stats = aggregate_benchmark_metrics(rs)
    assert stats["composite_score"] == stats["ood_rejection_accuracy"] == 0
    assert stats["scientific_validity_rate"] is None
    trap = SUITE["PMC7910491"]
    assert aggregate_benchmark_metrics([evaluate_paper(trap, trap)])["measurement_f1"] is None


def test_missing_rdkit_and_duplicate(wpu, monkeypatch):
    from polyformbench import verifier

    gold, pred, f = wpu
    pred.formulations.append(f)
    assert verify_paper(pred).hard_pass_rate < 1
    monkeypatch.setattr(verifier, "HAS_RDKIT", False)
    with pytest.raises(RuntimeError, match="RDKit"):
        evaluate_paper(gold, gold)


def test_partial_feed_and_ion_pair(wpu):
    _, pred, f = wpu
    pred.formulations = [f]
    f.components[0].amount = None
    c = next(c for c in f.components if c.role == ComponentRole.CATALYST)
    c.monomer.smiles = "[Na+].[Cl-]"
    report = verify_paper(pred)
    assert "V06" not in report.rule_coverage
    assert report.passed
    c.monomer.smiles = "CCO.O"
    assert any(e.rule_id.startswith("V02") for e in verify_paper(pred).errors)


def test_all_legacy_feeds_preserve_the_exact_number_and_unit():
    files = sorted((ROOT / "results/m4_v0.3/preds/polyreader").glob("*.json"))
    assert len(files) == 25
    n = 0
    adapter = PolyReaderAdapter()
    for path in files:
        raw = json.loads(path.read_text())
        obj = adapter.adapt_raw_output(raw, META)
        for sample, form in zip(raw["samples"], obj.formulations, strict=True):
            for source, dest in zip(sample["monomers"], form.components, strict=True):
                if source.get("amount") is not None:
                    assert (dest.amount, dest.unit.value) == (source["amount"], source["unit"])
                    n += 1
    assert n == 434


def test_polyreader_native_fields_and_condition():
    payload = {
        "sample_id": "P",
        "constituents": [{"name": "BDO", "mole_fraction": 0.4}],
        "properties": [
            {
                "property_name": "tensile_strength",
                "value": 12.5,
                "unit": "MPa",
                "conditions": {"healing_temperature_C": 80, "healing_time_h": 2, "cycle_index": 2},
            }
        ],
    }
    sample = PolyReaderAdapter().adapt_raw_output(payload, META).formulations[0]
    assert sample.components[0].amount == 40
    branch = sample.branches[0]
    assert (branch.stimulus, branch.temperature_C, branch.duration_h, branch.cycle_index) == (
        StimulusType.THERMAL,
        80,
        2,
        2,
    )
    assert branch.measurements[0].value == 12.5


def test_knowmat_and_lemat_shapes():
    prop = {"property_name": "tensile strength", "value_numeric": 3, "unit": "MPa"}
    km = {"compositions": [{"composition": "A", "properties_of_composition": [prop]}]}
    assert KnowMat2Adapter().adapt_raw_output(km, META).formulations[0].branches[0].measurements[0].value == 3
    lm = {
        "material": "Ru/MgO(110)",
        "performance": {
            "plot_data": [{"coordinates": [[350, 12.4], [400, 41.9]], "y_axis_label": "NH3 conversion"}]
        },
    }
    result = LeMatSynthAdapter().adapt_raw_output(lm, META)
    assert not result.formulations[0].branches
    assert conversion_counts("lematsynth", lm, result)["unmapped_plot_series"] == 1


def test_missing_and_invalid_run_cannot_be_ranked(tmp_path):
    p = tmp_path / "preds"
    p.mkdir()
    out = tmp_path / "scores"
    (p / "PMC6648753.json").write_text("not JSON")
    (p / "PMC7240400.json").write_text("{}")
    report = run_evaluation("native", p, out)
    assert not report["complete"] and report["overall"] == {}
    assert report["n_missing_prediction_files"] == 23
    assert set(report["invalid_predictions"]) == {"PMC7240400", "PMC6648753"}
    with pytest.raises(ValueError):
        build_leaderboard([out], tmp_path / "x.md", tmp_path / "x.csv")


def test_signoff_requires_checked_status_and_checklist(wpu):
    sheet, _ = render_paper_audit_sheet(wpu[0])
    assert not has_human_signoff(sheet)
    checked = sheet.replace("[ ]", "[x]")
    assert not has_human_signoff(checked)
    assert has_human_signoff(checked.split("PILOT_DRAFT")[0] + "HUMAN_SIGNED_OFF`")


def test_table_preflight_does_not_infer_values_from_mentions():
    from polyformbench.evidence import audit_sources
    from scripts.fetch_pmc_corpus import jats_xml_to_markdown

    g = SUITE["PMC7240400"]
    gaps = audit_sources(g, (ROOT / "data/papers/PMC7240400.md").read_text())["review"]
    assert sum("/measurements/" in r["field"] and r["reason"] == "no_markdown_tables" for r in gaps) == 97
    source = b"""<article xmlns="urn:jats"><body><sec><p>More
    <table-wrap><label>Table 2</label><table><tr><th colspan="2">75 C</th></tr>
    <tr><td>12</td><td>43</td></tr></table></table-wrap> tests.</p></sec></body></article>"""
    md = jats_xml_to_markdown(source, "test")
    assert md.count("| 12 | 43 |") == 1 and "| 75 C | 75 C |" in md
    assert "tests." in md and "no_markdown_tables" not in audit_sources(g, md)["flags"]


def test_protocol_score_distinguishes_rate_omission(wpu):
    _, pred, f = wpu
    f.branches[-1].measurements[0].strain_rate_mm_min = 50
    gold = pred.model_copy(deep=True)
    f.branches[-1].measurements[0].strain_rate_mm_min = None
    r = evaluate_paper(pred, gold)
    assert r.measurement_f1 == r.common_score == 1
    assert r.complete_record_f1 == r.protocol_f1 < 1 and r.composite_score < 1


def test_strict_scope_and_mismatched_comparisons(tmp_path):
    dirs = []
    for fingerprint in ("a", "b"):
        d = tmp_path / fingerprint
        d.mkdir()
        dirs.append(d)
        summary = dict(
            scorer="0.4.0",
            complete=True,
            n_scored=25,
            n_gold_papers=25,
            split="development",
            rdkit="test",
            suite_sha256=fingerprint,
        )
        (d / "eval_summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="different suites"):
        build_leaderboard(dirs, tmp_path / "x.md", tmp_path / "x.csv")
