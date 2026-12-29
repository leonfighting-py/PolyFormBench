"""Integration tests for M3 Pilot Gold Suite, Audit Sheets, M4 Adapters, and Eval Runner."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.gold import (
    gold_eligibility,
    internal_only_gold_paper_ids,
    load_gold_suite,
    public_gold_paper_ids,
)
from polyformbench import (
    ComponentRole,
    MaterialScope,
    StimulusType,
    evaluate_paper,
    stoichiometry_coverage,
    verify_paper,
)
from polyformbench.adapters import (
    KnowMat2Adapter,
    LeMatSynthAdapter,
    PolyReaderAdapter,
    resolve_abstention_signal,
)
from polyformbench.audit_sheet import (
    AUDIT_STATUS_AGENT,
    AUDIT_STATUS_HUMAN,
    render_dual_agent_diff,
    render_paper_audit_sheet,
)
from scripts.run_eval import run_evaluation


def test_all_5_pilot_gold_papers_pass_deterministic_verifier() -> None:
    suite = load_gold_suite()
    assert len(suite) == 5
    for pid, paper in suite.items():
        report = verify_paper(paper)
        assert report.passed, f"Gold paper {pid} failed hard rules: {report.errors}"
        md, _ = render_paper_audit_sheet(paper)
        assert f"# Audit Sign-Off Sheet — `{pid}`" in md
        # The default sheet must be honestly labelled as NOT human-signed, and must say so.
        # (The previous assertion `assert "HUMAN_SIGNED_OFF" in md` only passed because the
        # hard-coded template mentioned the target value in its instruction text.)
        assert f"**Audit Status:** `{AUDIT_STATUS_AGENT}`" in md
        assert "**Signed Off By:** — (not yet signed)" in md
        assert "not** been signed off by a human reviewer" in md


def test_ood_composite_samples_carry_their_matrix_components() -> None:
    """Issue C: OOD samples must carry the matrix so their chemistry is verifiable.

    Before the fix the three D8A2WPU-CNT samples held only the CNT filler while claiming
    two dynamic bonds. A filler is a free-text name with no structure, so the structure set
    was incomplete and V04 emitted 6 permanent V04_DYNAMIC_BOND_UNVERIFIABLE warnings —
    the samples contributed nothing beyond a scope label.
    """
    paper = load_gold_suite()["PMC11851271"]
    cnt = [f for f in paper.formulations if "CNT" in f.sample_id]
    assert len(cnt) == 3

    for f in cnt:
        roles = {c.role for c in f.components}
        assert ComponentRole.FILLER_OR_NANOMATERIAL in roles
        # The D8A2WPU matrix must be present, not just the filler.
        assert ComponentRole.ISOCYANATE in roles
        assert ComponentRole.DYNAMIC_LINKER in roles
        assert len(f.components) >= 6

    # V04 can now verify both declared dynamic bonds -> no unverifiable warnings remain.
    report = verify_paper(paper)
    v04 = [i for i in report.issues if i.rule_id.startswith("V04")]
    assert v04 == [], f"OOD samples still emit V04 warnings: {[i.path for i in v04]}"

    # And the samples now actually cost component credit when the matrix is dropped.
    gt = paper
    pred = gt.model_copy(deep=True)
    for f in pred.formulations:
        if "CNT" in f.sample_id:
            f.components = [c for c in f.components if c.role == ComponentRole.FILLER_OR_NANOMATERIAL]
    assert evaluate_paper(pred, gt).component_f1 < 1.0


def test_audit_sheet_reports_stoichiometry_coverage() -> None:
    """Issue D: a `0 errors` status must not be readable as "all chemistry audited"."""
    paper = load_gold_suite()["PMC12475146"]
    # All 11 formulations are fed in mass_g, so neither V05 nor V06 can run.
    assert all(not stoichiometry_coverage(f)["v06_checkable"] for f in paper.formulations)

    md, _ = render_paper_audit_sheet(paper)
    assert "Stoichiometry Audit Coverage" in md
    assert "0 of 11" in md
    assert "Formulations Not Covered by the Stoichiometry Audit" in md
    assert "does not mean their chemistry was validated" in md
    # The per-formulation reason must be given, not just a count.
    assert "`Test_1`" in md
    assert "cannot yield an isocyanate index" in md

    # A fully checkable paper must not be reported as partially audited.
    clean_md, _ = render_paper_audit_sheet(load_gold_suite()["PMC8434390"])
    assert "3 of 3" in clean_md
    assert "None — every formulation was reachable" in clean_md


def test_audit_sheet_records_a_named_sign_off() -> None:
    """Issue E: the status used to be hard-coded, so no signer or date could be recorded."""
    paper = load_gold_suite()["PMC8434390"]

    unsigned, _ = render_paper_audit_sheet(paper)
    assert f"**Audit Status:** `{AUDIT_STATUS_AGENT}`" in unsigned
    assert "not yet signed" in unsigned

    signed, _ = render_paper_audit_sheet(
        paper, audit_status=AUDIT_STATUS_HUMAN, signed_off_by="Dr. Reviewer", signed_off_at="2026-12-29"
    )
    assert f"**Audit Status:** `{AUDIT_STATUS_HUMAN}`" in signed
    assert "**Signed Off By:** Dr. Reviewer" in signed
    assert "**Signed Off At:** 2026-12-29" in signed
    assert "not** been signed off by a human reviewer" not in signed


def test_polyreader_adapter_on_pmc8434390_and_mixed_composite() -> None:
    gt_suite = load_gold_suite()
    gt = gt_suite["PMC8434390"]

    # Schema-faithful Chenghao-Wu/PolyReader ExtractionResult payload
    pr_payload = {
        "metadata": {"doi": gt.doi, "title": gt.title, "year": 2021},
        "samples": [
            {
                "sample_id": "WPU2",
                "sample_type": "base",
                "monomers": [
                    {"name": "HDI", "smiles": "O=C=NCCCCCCN=C=O"},
                    {"name": "PTMG-1000"},
                    {"name": "DMPA", "smiles": "CC(CO)(CO)C(=O)O"},
                    {"name": "HEDS", "smiles": "OCCSSCCO"},
                ],
                "properties": [
                    {"name": "tensile strength", "value": "2.85", "unit": "MPa", "condition": "as-synthesized"},
                    {"name": "elongation at break", "value": "1427.78", "unit": "%", "condition": "as-synthesized"},
                    {"name": "tensile strength", "value": "2.74", "unit": "MPa", "condition": "healed at 70 C for 4 h"},
                    {"name": "self-healing efficiency", "value": "96.14", "unit": "%", "condition": "stress recovery healed at 70 C for 4 h"},
                    {"name": "Td5%", "value": "264", "unit": "C"},
                ],
            }
        ],
    }

    adapter = PolyReaderAdapter()
    adapted = adapter.adapt_raw_output(
        pr_payload,
        {"paper_id": gt.paper_id, "doi": gt.doi, "title": gt.title, "year": gt.year, "journal": gt.journal},
    )
    assert len(adapted.formulations) == 1
    assert adapted.formulations[0].sample_id == "WPU2"
    # Verify two distinct branches were reconstructed (pristine + thermal 70 C 4 h)
    assert len(adapted.formulations[0].branches) == 2
    metrics = evaluate_paper(adapted, gt)
    # Thresholds tightened to the measured values (0.5000 / 0.2381) instead of the loose
    # 0.4 / 0.15, which left ~0.10 of slack and let a chemically broken adapter through.
    assert metrics.formulation_f1 > 0.48
    assert metrics.measurement_f1 > 0.22
    # The structure axis must be asserted directly: formulation_f1 is insensitive to a
    # wrong component structure, so it cannot catch a broken SMILES mapping.
    assert metrics.structure_states == {"match": 4}
    assert metrics.structure_states.get("wrong_structure", 0) == 0


def test_polyreader_adapter_detects_a_wrong_component_structure() -> None:
    """Issue I: injecting a chemically wrong SMILES must be caught by the test suite.

    Before the fix the only assertions were `formulation_f1 > 0.4` and
    `measurement_f1 > 0.15`. Replacing HDI's SMILES with ethanol (CCO) still scored
    formulation_f1 = 0.5000, so the suite PASSED on a broken structure mapping — the
    tri-state structure scoring detected it correctly (wrong_structure: 1) but nothing
    looked at that column.
    """
    gt = load_gold_suite()["PMC8434390"]
    meta = {"paper_id": gt.paper_id, "doi": gt.doi, "title": gt.title, "year": gt.year, "journal": gt.journal}

    def _adapt(hdi_smiles: str):
        payload = {
            "samples": [
                {
                    "sample_id": "WPU2",
                    "sample_type": "base",
                    "monomers": [
                        {"name": "HDI", "smiles": hdi_smiles},
                        {"name": "PTMG-1000"},
                        {"name": "DMPA", "smiles": "CC(CO)(CO)C(=O)O"},
                        {"name": "HEDS", "smiles": "OCCSSCCO"},
                    ],
                    "properties": [
                        {"name": "tensile strength", "value": "2.85", "unit": "MPa", "condition": "as-synthesized"},
                    ],
                }
            ]
        }
        return PolyReaderAdapter().adapt_raw_output(payload, meta)

    correct = evaluate_paper(_adapt("O=C=NCCCCCCN=C=O"), gt)
    wrong = evaluate_paper(_adapt("CCO"), gt)

    assert correct.structure_states == {"match": 4}
    assert wrong.structure_states.get("wrong_structure", 0) == 1
    assert correct.component_f1 > wrong.component_f1
    # Hiding the structure must still beat reporting a wrong one.
    assert correct.composite_score > wrong.composite_score


def test_knowmat2_adapter_exposes_composition_centric_gap() -> None:
    gt = load_gold_suite()["PMC9042070"]

    # Schema-faithful hasan-sayeed/KnowMat2 CompositionList payload
    km_payload = {
        "compositions": [
            {
                "composition": "FTPB-DA2",
                "properties": [
                    {
                        "property_name": "tensile strength",
                        "property_symbol": "sigma",
                        "value": "14.35",
                        "value_numeric": 14.35,
                        "value_type": "exact",
                        "unit": "MPa",
                        "measurement_condition": "original",
                    },
                    {
                        "property_name": "glass transition temperature",
                        "property_symbol": "Tg",
                        "value": "-61.8",
                        "value_numeric": -61.8,
                        "value_type": "exact",
                        "unit": "C",
                        "measurement_condition": "DMA tan delta peak 1",
                    },
                ],
            }
        ]
    }
    adapted = KnowMat2Adapter().adapt_raw_output(
        km_payload,
        {"paper_id": gt.paper_id, "doi": gt.doi, "title": gt.title, "year": gt.year, "journal": gt.journal},
    )
    metrics = evaluate_paper(adapted, gt)
    # KnowMat2 extracts property numbers but lacks monomer SMILES/oligomer components -> component_f1 == 0.0
    assert metrics.component_f1 == 0.0
    assert metrics.structure_states == {}
    # Tightened from > 0.15 to the measured 0.2222.
    assert metrics.measurement_f1 > 0.20


def test_lematsynth_adapter_maps_starting_materials_without_smiles() -> None:
    gt = load_gold_suite()["PMC12475146"]

    # Schema-faithful LeMaterial/lematerial-llm-synthesis per-material bundle
    lm_payload = [
        {
            "material": "WPU-VAN-OH",
            "synthesis": {
                "target_compound": "WPU-VAN-OH",
                "starting_materials": [
                    {"name": "IPDI", "amount": 6.0, "unit": "g"},
                    {"name": "PTHF-1000", "amount": 15.0, "unit": "g"},
                    {"name": "DMPA", "amount": 1.0, "unit": "g"},
                    {"name": "VAN-OH", "amount": 1.2, "unit": "g"},
                ],
            },
            "performance": [
                {"name": "tensile strength", "value": 12.8, "unit": "MPa", "condition": "pristine"},
                {"name": "tensile strength", "value": 9.97, "unit": "MPa", "condition": "healed at 80 C for 30 min"},
                {"name": "self-healing efficiency", "value": 78.5, "unit": "%", "condition": "tensile strength healed at 80 C for 30 min"},
            ],
        }
    ]
    adapted = LeMatSynthAdapter().adapt_raw_output(
        lm_payload,
        {"paper_id": gt.paper_id, "doi": gt.doi, "title": gt.title, "year": gt.year, "journal": gt.journal},
    )
    assert len(adapted.formulations) == 1
    assert len(adapted.formulations[0].components) == 4
    metrics = evaluate_paper(adapted, gt)
    # `component_f1 > 0.0` had no meaningful lower bound — a single matched component
    # passed. Tightened to the measured 0.1447, and the structure states are asserted
    # directly because LeMat-Synth emits no SMILES at all.
    assert metrics.component_f1 > 0.13
    assert metrics.structure_states == {"name_only": 3, "match": 1}
    assert metrics.structure_states.get("wrong_structure", 0) == 0
    assert metrics.measurement_f1 > 0.30


def test_review_trap_penalizes_secondary_ingestion() -> None:
    gt_review = load_gold_suite()["PMC13763815"]
    assert gt_review.paper_level_ood is True

    # Naive pipeline ingests Table 1 secondary review entries
    naive_payload = {
        "compositions": [
            {
                "composition": "Imine WPU [96]",
                "properties": [
                    {"property_name": "tensile strength", "value": "12.8", "value_numeric": 12.8, "unit": "MPa"}
                ],
            }
        ]
    }
    adapted_bad = KnowMat2Adapter().adapt_raw_output(
        naive_payload,
        {"paper_id": gt_review.paper_id, "doi": gt_review.doi, "title": gt_review.title, "year": 2026, "journal": "Materials"},
    )
    res_bad = evaluate_paper(adapted_bad, gt_review)
    assert res_bad.ood_scope_accuracy == 0.0

    # Disciplined pipeline abstains properly
    adapted_good = KnowMat2Adapter().adapt_raw_output(
        {"paper_level_ood": True, "compositions": []},
        {"paper_id": gt_review.paper_id, "doi": gt_review.doi, "title": gt_review.title, "year": 2026, "journal": "Materials"},
    )
    res_good = evaluate_paper(adapted_good, gt_review)
    assert res_good.ood_scope_accuracy == 1.0


def test_adapters_honour_declared_abstention_signals() -> None:
    """Issue F: an explicit abstention must be recognised whatever key the pipeline uses.

    Before the fix the adapters only read ``paper_level_ood`` — a key PolyFormBench invented
    and no third-party schema contains — so an honest empty output was scored exactly like
    a silent crash, and any pipeline whose schema happened to carry that key was favoured.
    """
    gt_review = load_gold_suite()["PMC13763815"]
    meta = {"paper_id": gt_review.paper_id, "doi": gt_review.doi, "title": gt_review.title, "year": 2026, "journal": "Materials"}

    # Every adapter must map a declared signal onto abstained + a reason.
    for adapter, empty_key in (
        (KnowMat2Adapter(), "compositions"),
        (PolyReaderAdapter(), "samples"),
        (LeMatSynthAdapter(), "materials"),
    ):
        declared = adapter.adapt_raw_output({empty_key: [], "out_of_scope": True}, meta)
        assert declared.abstained is True, f"{adapter.pipeline_name} ignored the signal"
        assert declared.paper_level_ood is True
        assert declared.abstention_reason
        assert evaluate_paper(declared, gt_review).ood_scope_accuracy == 1.0

        # A silent empty output must stay a silent failure (partial credit only).
        silent = adapter.adapt_raw_output({empty_key: []}, meta)
        assert silent.abstained is False, f"{adapter.pipeline_name} manufactured an abstention"
        assert silent.paper_level_ood is False
        assert silent.abstention_reason is None
        assert evaluate_paper(silent, gt_review).ood_scope_accuracy == 0.5

        # Declaring abstention while still extracting is a contradiction (V15) and must
        # not earn the declaration.
        both = adapter.adapt_raw_output(
            {empty_key: [{"composition": "X", "sample_id": "X", "material": "X", "properties": []}], "abstained": True},
            meta,
        )
        assert both.abstained is False
        assert both.paper_level_ood is False
        assert len(both.formulations) == 1


def test_abstention_signal_does_not_promote_arbitrary_notes() -> None:
    """An incidental ``note`` must never be promoted into an OOD declaration."""
    assert resolve_abstention_signal({"note": "extraction took 3 seconds"}, 0) == (False, False, None)
    assert resolve_abstention_signal({"note": "3 samples found"}, 0) == (False, False, None)

    # A reason that actually says the paper is out of domain does count.
    ood, abst, reason = resolve_abstention_signal(
        {"reason": "review article, no primary experiments"}, 0
    )
    assert (ood, abst) == (True, True)
    assert "review article" in reason

    # Non-dict payloads and non-empty extractions never declare anything.
    assert resolve_abstention_signal(None, 0) == (False, False, None)
    assert resolve_abstention_signal([], 0) == (False, False, None)
    assert resolve_abstention_signal({"abstained": True}, 3) == (False, False, None)


def test_condition_parser_recognises_rt_and_thermal_treatments() -> None:
    """Issue G: treatment wordings beyond heal/repair/hot-press must not fall to pristine.

    Before the fix the gate accepted only heal / repair / reprocess / hot press / remold /
    cycle, so "room temperature 24 h", "RT for 24h", "annealed at 100 C for 2 h",
    "aged at 80 C 2h", "thermal treatment 100 C 2h" and "rejoined at 70 C 4h" all parsed as
    pristine — merging a pristine and a healing measurement into one branch.
    """
    from polyformbench.adapters.polyreader import _parse_condition_to_branch_key as parse

    for condition, expected in (
        ("room temperature 24 h", StimulusType.ROOM_TEMPERATURE),
        ("RT for 24h", StimulusType.ROOM_TEMPERATURE),
        ("annealed at 100 C for 2 h", StimulusType.THERMAL),
        ("aged at 80 C 2h", StimulusType.THERMAL),
        ("thermal treatment 100 C 2h", StimulusType.THERMAL),
        ("rejoined at 70 C 4h", StimulusType.THERMAL),
    ):
        _, stim, _, _, _ = parse(condition)
        assert stim == expected, f"{condition!r} parsed as {stim.value}, expected {expected.value}"

    # Regression: previously working wordings must be unchanged.
    assert parse("healed at 70 C for 4 h")[1] == StimulusType.THERMAL
    assert parse("healed at 25 C for 24 h")[1] == StimulusType.ROOM_TEMPERATURE
    assert parse("hot pressed at 130 C for 20 min")[1] == StimulusType.HOT_PRESS_REPROCESS
    assert parse("after 3rd cycle at 80 C 2h")[4] == 3

    # Regression: an untreated reference state must stay pristine whatever it mentions.
    for condition in (
        "pristine", "", "as-synthesized", "original", "virgin",
        "before healing", "untreated", "tensile strength at 100 mm/min",
    ):
        assert parse(condition)[1] == StimulusType.NONE_PRISTINE, condition


def test_rt_healing_is_not_merged_into_the_pristine_branch() -> None:
    """The concrete harm of issue G: two same-kind values collapsed into one branch."""
    gt = load_gold_suite()["PMC8434390"]
    payload = {
        "samples": [
            {
                "sample_id": "WPU1",
                "sample_type": "neat",
                "monomers": [{"abbreviation": "HDI", "mole_fraction": 3.5}],
                "properties": [
                    {"name": "tensile strength", "value": 13.75, "unit": "MPa", "condition": "pristine"},
                    {"name": "tensile strength", "value": 3.26, "unit": "MPa", "condition": "room temperature for 24 h"},
                ],
            }
        ]
    }
    adapted = PolyReaderAdapter().adapt_raw_output(
        payload, {"paper_id": gt.paper_id, "doi": gt.doi, "title": gt.title, "year": 2021, "journal": "Polymers"}
    )
    branches = adapted.formulations[0].branches
    assert len(branches) == 2, "pristine and RT healing must land in separate branches"
    by_stim = {b.stimulus: b for b in branches}
    assert set(by_stim) == {StimulusType.NONE_PRISTINE, StimulusType.ROOM_TEMPERATURE}
    # Each branch carries exactly one tensile strength, not two.
    for b in branches:
        assert len(b.measurements) == 1


def test_gold_eligibility_cross_checks_the_corpus_manifest() -> None:
    """Issue A: the gold suite must be cross-checked against the M2 eligibility manifest.

    Two of the five gold papers are CC BY-NC and are marked ineligible in
    ``data/corpus/oa_candidates_v1.csv``. Nothing used to verify this, so the suite could
    silently contain papers that may not be redistributed in a public release.
    """
    eligibility = gold_eligibility()

    assert set(eligibility) == set(load_gold_suite())
    assert eligibility["PMC9042070"]["eligible_for_public_bench"] is False
    assert eligibility["PMC11851271"]["eligible_for_public_bench"] is False
    assert eligibility["PMC8434390"]["eligible_for_public_bench"] is True
    assert eligibility["PMC12475146"]["eligible_for_public_bench"] is True
    assert eligibility["PMC13763815"]["eligible_for_public_bench"] is True

    assert set(public_gold_paper_ids()) == {"PMC8434390", "PMC12475146", "PMC13763815"}
    assert set(internal_only_gold_paper_ids()) == {"PMC9042070", "PMC11851271"}
    # The reason must name the license, so a reader knows why a paper is withheld.
    assert "CC BY-NC" in eligibility["PMC9042070"]["reason"]


def test_gold_eligibility_fails_closed_on_unverifiable_papers(tmp_path: Path) -> None:
    """A paper missing from the manifest is unverified, and unverified is not eligible."""
    manifest = tmp_path / "empty_manifest.csv"
    manifest.write_text(
        "pmcid,license,eligible_for_public_bench,verification_status\n", encoding="utf-8"
    )
    eligibility = gold_eligibility(manifest)
    assert all(rec["eligible_for_public_bench"] is False for rec in eligibility.values())
    assert all(rec["verification_status"] == "not_in_manifest" for rec in eligibility.values())
    assert public_gold_paper_ids(manifest) == []


def test_gold_eligibility_rejects_a_license_disagreement(tmp_path: Path) -> None:
    """A gold/manifest license conflict is a curation defect and blocks publication."""
    manifest = tmp_path / "mismatch.csv"
    manifest.write_text(
        "pmcid,license,eligible_for_public_bench,verification_status\n"
        "PMC8434390,CC BY-NC,True,verified\n",
        encoding="utf-8",
    )
    rec = gold_eligibility(manifest)["PMC8434390"]
    assert rec["eligible_for_public_bench"] is False
    assert rec["verification_status"] == "license_mismatch"


def test_end_to_end_eval_runner(tmp_path: Path) -> None:
    suite = load_gold_suite()
    pred_dir = tmp_path / "preds"
    out_dir = tmp_path / "eval_out"
    pred_dir.mkdir()

    # Export Gold suite as native JSON predictions -> must score 1.0 across all 5 papers
    for pid, paper in suite.items():
        (pred_dir / f"{pid}.json").write_text(paper.model_dump_json(indent=2), encoding="utf-8")

    summary = run_evaluation("native", pred_dir, out_dir, pipeline_label="gold_oracle_sanity")
    assert summary["overall"]["composite_score"] == 1.0
    assert summary["overall"]["ood_scope_accuracy"] == 1.0
    assert (out_dir / "eval_summary.json").exists()
    assert (out_dir / "per_paper_metrics.csv").exists()
    assert (out_dir / "eval_report.md").exists()

    # Issue A: the headline aggregate must cover publishable papers only.
    assert summary["n_public_papers"] == 3
    assert summary["n_internal_only_papers"] == 2
    assert set(summary["internal_only_paper_ids"]) == {"PMC9042070", "PMC11851271"}
    assert summary["overall_all_papers"]["n_papers"] == 5.0
    assert summary["overall"]["n_papers"] == 3.0

    report = (out_dir / "eval_report.md").read_text(encoding="utf-8")
    assert "Publication eligibility" in report
    assert "PMC9042070" in report and "CC BY-NC" in report

    # Also test dual-agent diff helper
    diff_md = render_dual_agent_diff(suite["PMC8434390"], suite["PMC8434390"])
    assert "Formulation F1: `1.000`" in diff_md


def test_eval_report_flags_missing_prediction_files(tmp_path: Path) -> None:
    """Issue J: a missing file must be visible in the Markdown, not only in the JSON."""
    suite = load_gold_suite()
    pred_dir = tmp_path / "preds"
    out_dir = tmp_path / "eval_out"
    pred_dir.mkdir()

    # Submit a prediction for one paper only.
    (pred_dir / "PMC8434390.json").write_text(
        suite["PMC8434390"].model_dump_json(indent=2), encoding="utf-8"
    )

    summary = run_evaluation("native", pred_dir, out_dir, pipeline_label="partial")
    assert summary["n_missing_prediction_files"] == 4

    report = (out_dir / "eval_report.md").read_text(encoding="utf-8")
    assert "Missing prediction files" in report
    assert "not the pipeline's capability" in report
    for pid in summary["missing_prediction_ids"]:
        assert pid in report
    # The per-paper table must mark them rather than silently showing zeros.
    assert "⚠️ no file" in report
