"""Offline evidence, revision isolation and scoring regressions."""

import json

import pytest

from data import bundle
from data.gold import load_gold_suite
from polyformbench.evaluator import evaluate_paper
from polyformbench.evidence import audit_sources
from polyformbench.schema import FeedUnit
from scripts import run_eval
from scripts.build_leaderboard import build_leaderboard
from scripts.fetch_pmc_corpus import jats_xml_to_markdown
from scripts.prepare_inputs import prepare

INPUTS = bundle.load_inputs()
GOLD = load_gold_suite()


def test_back_matter_label_spans_and_tail():
    xml = b"""<article><back><sec><table-wrap id="tab2"><table>
        <tr><th rowspan="2">ID</th><th colspan="2">Strength</th></tr>
        <tr><th>original</th><th>healed</th></tr>
        <tr><td>A</td><td>3</td><td>2</td></tr>
    </table></table-wrap></sec></back></article>"""
    md = jats_xml_to_markdown(xml, "test")
    assert md.count("### Table 2") == 1
    assert "| ID | Strength | Strength |" in md
    assert "| ID | original | healed |" in md


def test_checksummed_offline_export(tmp_path):
    summary = prepare(tmp_path)
    c = summary["counts"]
    assert c["signed"] == c["errors"] == c["gaps"] == 0
    assert (c["main_table"], c["si_table"], c["main_text"]) == (531, 55, 466)
    assert (c["components"], c["measurements"], c["samples"]) == (528, 524, 129)
    assert {p.stem for p in (tmp_path / "inputs").iterdir()} == set(GOLD)
    assert all(
        (tmp_path / "inputs" / (pid + ".md")).read_bytes() == md.encode() for pid, md in INPUTS.items()
    )
    old = load_gold_suite(bundle.ARCHIVE)
    assert sum(len(p.formulations) for p in old.values()) == 122
    assert run_eval._fingerprint(old, bundle.load_inputs(bundle.ARCHIVE)) != summary["suite_sha256"]


@pytest.mark.parametrize("corrupt", ["base", "delta"])
def test_wrong_hash_stops_export(monkeypatch, tmp_path, corrupt):
    pid = "PMC7240400"
    manifest = json.loads((bundle.DATA / "sources_v041.json").read_text())
    text = bundle.load_inputs(bundle.ARCHIVE)[pid]
    if corrupt == "base":
        text += "x"
    else:
        manifest[pid]["edits"][0][2] += "x"
    (tmp_path / "sources_v041.json").write_text(json.dumps({pid: manifest[pid]}))
    (tmp_path / "papers").mkdir()
    (tmp_path / "papers" / (pid + ".md")).write_text(text)
    monkeypatch.setattr(bundle, "DATA", tmp_path)
    with pytest.raises(ValueError, match=pid):
        bundle.load_inputs()


def test_row_and_treatment_alignment():
    pid = "PMC7240400"
    paper, text = GOLD[pid], INPUTS[pid]
    cells = audit_sources(paper, text)["cells"]
    assert sum("/measurements/" in c["field"] for c in cells) == 97
    assert len(cells) == 150
    # Keep both values in the same row but swap the two treatment efficiencies.
    swapped = text.replace("85.2 | 95.8", "95.8 | 85.2")
    assert audit_sources(paper, swapped)["flags"] == {"table_value_mismatch": 2}
    assert audit_sources(paper, text.replace("P44′-4", "P44-4"))["flags"]["unresolved_table_cell"] > 0


def test_si_and_feed_units():
    pid = "PMC11851271"
    paper = GOLD[pid].model_copy(deep=True)
    neat = paper.formulations[:6]
    assert [
        sum(c.amount for c in f.components if getattr(c.monomer, "canonical_id", "") in ("AGM", "DMG"))
        for f in neat
    ] == [22] * 6
    assert len(neat[5].components) == 5 and not neat[5].branches
    assert not any(c.monomer and c.monomer.canonical_id == "DMG" for c in neat[5].components)
    assert audit_sources(paper, bundle.load_inputs(bundle.ARCHIVE)[pid])["flags"]["si_not_in_bundle"] == 34
    neat[1].components[0].unit = FeedUnit.MASS_G
    assert audit_sources(paper, INPUTS[pid])["flags"] == {"unresolved_table_cell": 1}


def test_unknown_feed_has_no_verdict_and_wrong_reported_feed_loses_credit():
    gold = GOLD["PMC12786329"]
    pred = gold.model_copy(deep=True)
    feed = pred.formulations[1].components
    assert feed[1].amount is None
    feed[1].amount, feed[1].unit = 2.2, FeedUnit.MOL_RATIO
    assert evaluate_paper(pred, gold).feed_f1 == 1
    assert evaluate_paper(pred, gold, score_unknown_feeds=True).feed_f1 < 1
    feed[0].amount = 1.0
    assert evaluate_paper(pred, gold).feed_f1 < 1


def test_cannot_mix_bundles_or_score_unresolved_sources(tmp_path, monkeypatch):
    out = tmp_path / "scores"
    with pytest.raises(ValueError, match="Archived M4"):
        run_eval.run_evaluation("native", run_eval.ROOT / "results/m4_v0.3/preds/native_single", out)
    for pid, paper in GOLD.items():
        (tmp_path / f"{pid}.json").write_text(paper.model_dump_json())
    receipt = tmp_path / "input_bundle.txt"
    receipt.write_text(bundle.ARCHIVE)
    with pytest.raises(ValueError, match="differs"):
        run_eval.run_evaluation("native", tmp_path, out)
    receipt.write_text(bundle.CURRENT)
    inputs = INPUTS.copy()
    inputs["PMC7240400"] = bundle.load_inputs(bundle.ARCHIVE)["PMC7240400"]
    monkeypatch.setattr(run_eval, "load_inputs", lambda version: inputs)
    result = run_eval.run_evaluation("native", tmp_path, out)
    assert result["source_blocked_ids"] == ["PMC7240400"]
    assert result["n_scored"] == 24 and not result["complete"]
    assert result["overall"] == result["by_tier"] == result["invalid_predictions"] == {}
    assert result["missing_prediction_ids"] == []
    with pytest.raises(ValueError, match="Incomplete"):
        build_leaderboard([out], tmp_path / "x.md", tmp_path / "x.csv")
