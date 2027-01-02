"""Tests for v0.5 preparation: upstream pins, license governance, and strictly CC-BY-4.0 held-out pilot."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from data.gold import load_gold_suite
from data.heldout import HELDOUT_BUNDLE, load_heldout_inputs, load_heldout_suite
from data.heldout.decisions import HELDOUT_TASKS, check_heldout_decisions, decision_summary
from polyformbench.adapters.diagnostics import conversion_counts
from polyformbench.adapters.knowmat2 import KnowMat2Adapter
from polyformbench.adapters.lematsynth import LeMatSynthAdapter
from polyformbench.evaluator import evaluate_paper
from polyformbench.evidence import audit_sources
from polyformbench.precision import CURRENT_SCORER
from polyformbench.registry import PolymerRegistry
from polyformbench.schema import MaterialScope
from polyformbench.verifier import verify_paper
from scripts.check_reliability import equivalents
from scripts.run_upstream import run_harness


def test_pinned_upstream_adapters_accept_real_upstream_wrappers():
    meta = {"paper_id": "PMC_TEST", "doi": "10.0/test", "year": 2026}
    # KnowMat2 pinned ManagerFeedback wrapper (hasan-sayeed/KnowMat2@48958c15)
    km_raw = {
        "final_extracted_data": {
            "compositions": [
                {
                    "composition": "WPU1",
                    "properties": [
                        {
                            "property_name": "tensile strength",
                            "value": "2.85",
                            "value_numeric": 2.85,
                            "value_type": "exact",
                            "unit": "MPa",
                        },
                        {
                            "property_name": "tensile strength",
                            "value": "brittle",
                            "value_numeric": None,
                            "value_type": "qualitative",
                            "unit": None,
                        },
                    ],
                }
            ]
        },
        "aggregation_rationale": "merged",
        "human_review_guide": "none",
    }
    km = KnowMat2Adapter().adapt_raw_output(km_raw, meta)
    assert len(km.formulations) == 1
    assert len(km.formulations[0].branches[0].measurements) == 1
    assert conversion_counts("knowmat2", km_raw, km)["samples_in"] == 1

    # LeMat-Synth direct GeneralSynthesisOntology (LeMaterial/lematerial-llm-synthesis@e4bacbcb)
    ls_raw = {
        "target_compound": "PU-CNT-2",
        "target_compound_type": "composites",
        "synthesis_method": "solution-based",
        "starting_materials": [{"name": "IPDI", "amount": 2.0, "unit": "mmol"}],
        "steps": [],
    }
    ls = LeMatSynthAdapter().adapt_raw_output(ls_raw, meta)
    assert len(ls.formulations) == 1
    assert ls.formulations[0].sample_id == "PU-CNT-2"
    assert ls.formulations[0].material_scope == MaterialScope.NANOCOMPOSITE_OR_FILLED
    assert conversion_counts("lematsynth", ls_raw, ls)["components_in"] == 1


def test_upstream_harness_dry_run_records_pin_and_bundle_receipt(tmp_path):
    in_dir = tmp_path / "inputs"
    in_dir.mkdir()
    (in_dir / "PMC9570760.md").write_text("# Demo\n", encoding="utf-8")
    out_dir = tmp_path / "out"
    manifest = run_harness(
        "polyreader",
        in_dir,
        out_dir,
        HELDOUT_BUNDLE,
        "echo {input} {output}",
        model="test-model",
        dry_run=True,
    )
    assert manifest["pinned_commit_sha"] == "91000a6e7b02a8af42bb72e868964319be422353"
    assert (out_dir / "input_bundle.txt").read_text(encoding="utf-8").strip() == HELDOUT_BUNDLE
    assert (out_dir / "run_manifest.json").is_file()


def test_dev_license_audit_records_exact_pmc_xml_breakdown():
    lic = json.loads((ROOT / "data" / "licenses_v041.json").read_text(encoding="utf-8"))
    assert lic["n_papers"] == 25
    assert lic["n_unrestricted_cc_by"] == 16
    assert lic["counts_by_spdx"]["CC-BY-4.0"] == 16
    assert set(lic["gold_declaration_mismatches"]) == {
        "PMC8979244",
        "PMC9347211",
        "PMC9733714",
        "PMC9969235",
    }


def test_heldout_split_disjoint_cc_by_verified_and_zero_verifier_or_evidence_flags():
    dev_ids = set(load_gold_suite().keys())
    heldout = load_heldout_suite()
    inputs = load_heldout_inputs()
    reg = PolymerRegistry()

    assert len(heldout) == 6
    assert dev_ids.isdisjoint(heldout.keys())
    assert set(heldout.keys()) == set(inputs.keys())

    for pid, paper in heldout.items():
        assert paper.license == "CC-BY-4.0"
        rep = verify_paper(paper, registry=reg)
        assert rep.errors == [], f"{pid} hard verifier errors: {rep.errors}"
        ev = audit_sources(paper, inputs[pid])
        assert ev["flags"] == {}, f"{pid} evidence flags: {ev}"


def test_heldout_equivalents_and_decision_probes_pass_controls():
    heldout = load_heldout_suite()
    reg = PolymerRegistry()
    all_checks = []
    for pid, gold in heldout.items():
        if gold.paper_level_ood:
            continue
        eq = equivalents(gold)
        res = evaluate_paper(eq, gold, reg, scorer=CURRENT_SCORER)
        assert res.measurement_f1 == 1.0
        assert res.protocol_f1 == 1.0
        assert res.complete_record_f1 == 1.0
        checks = check_heldout_decisions(eq, gold, reg)
        all_checks.extend(checks)
        assert all(c["status"] == "correct" for c in checks), checks

        # Mutation + omission control for every held-out decision probe
        for idx, task in enumerate(t for t in HELDOUT_TASKS if t.paper == pid):
            pred = gold.model_copy(deep=True)
            targets = {}
            for f in pred.formulations:
                if f.sample_id in task.samples:
                    b = next(br for br in f.branches if br.branch_id == task.branch)
                    m = next(mm for mm in b.measurements if mm.kind.value == task.prop)
                    targets[f.sample_id] = (b, m)
            if task.kind == "screen":
                sid = checks[idx]["expected"][0]
                targets[sid][1].value = task.limits[1]
            else:
                s0, s1 = task.samples[:2]
                a, b = targets[s0][1], targets[s1][1]
                a.value, b.value = b.value, a.value
                sid = s0
            assert check_heldout_decisions(pred, gold, reg)[idx]["status"] == "changed"
            targets[sid][0].measurements.remove(targets[sid][1])
            assert check_heldout_decisions(pred, gold, reg)[idx]["status"] == "unanswerable"

    summary = decision_summary(all_checks)
    assert summary["all"]["total"] == 7
    assert summary["all"]["accuracy"] == 1.0
