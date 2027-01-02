"""Integration tests for M3 Pilot Gold Suite, Audit Sheets, M4 Adapters, and Eval Runner."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.gold import load_gold_suite
from polyformbench import MaterialScope, evaluate_paper, verify_paper
from polyformbench.adapters import KnowMat2Adapter, LeMatSynthAdapter, PolyReaderAdapter
from polyformbench.audit_sheet import has_human_signoff, render_dual_agent_diff, render_paper_audit_sheet
from scripts.run_eval import run_evaluation


def test_all_25_gold_papers_pass_deterministic_verifier() -> None:
    suite = load_gold_suite()
    assert len(suite) == 25
    ood_papers = [pid for pid, p in suite.items() if p.paper_level_ood]
    assert set(ood_papers) == {"PMC13763815", "PMC11054932", "PMC7910491", "PMC13299447"}
    total_forms = sum(len(p.formulations) for p in suite.values())
    total_branches = sum(len(f.branches) for p in suite.values() for f in p.formulations)
    total_meas = sum(len(b.measurements) for p in suite.values() for f in p.formulations for b in f.branches)
    assert total_forms == 129
    assert total_branches == 200
    assert total_meas == 524

    for pid, paper in suite.items():
        report = verify_paper(paper)
        assert report.passed, f"Gold paper {pid} failed hard rules: {report.errors}"
        md, _ = render_paper_audit_sheet(paper)
        assert f"# Audit Sign-Off Sheet — `{pid}`" in md
        assert not has_human_signoff(md)


def test_polyreader_adapter_on_pmc8434390_and_mixed_composite() -> None:
    gt_suite = load_gold_suite()
    gt = gt_suite["PMC8434390"]

    # Legacy prompt fixture for Chenghao-Wu/PolyReader ExtractionResult payload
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
    assert metrics.sample_f1 == 0.5
    assert metrics.formulation_f1 == 0  # missing feeds and dynamic bonds
    assert metrics.measurement_f1 > 0.15


def test_knowmat2_adapter_exposes_composition_centric_gap() -> None:
    gt = load_gold_suite()["PMC9042070"]

    # Legacy prompt fixture for hasan-sayeed/KnowMat2 CompositionList payload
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
    assert metrics.measurement_f1 > 0.15


def test_lematsynth_adapter_maps_starting_materials_without_smiles() -> None:
    gt = load_gold_suite()["PMC12475146"]

    # Legacy prompt fixture for LeMaterial/lematerial-llm-synthesis per-material bundle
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
    assert metrics.component_f1 > 0.0
    assert metrics.measurement_f1 > 0.2


def test_all_four_ood_traps_penalize_naive_ingestion() -> None:
    suite = load_gold_suite()
    trap_cases = [
        ("PMC13763815", "Imine WPU [96]", 12.8, "Materials", 2026),
        ("PMC11054932", "Lignin-PDV-50", 50.9, "Polymers", 2024),
        ("PMC7910491", "Cartilage-PU-16", 52.3, "Nature Communications", 2021),
        ("PMC13299447", "PUG-II", 0.448, "Gels", 2026),
    ]
    for pid, sample_name, stress, journal, year in trap_cases:
        gt_trap = suite[pid]
        assert gt_trap.paper_level_ood is True

        naive_payload = {
            "compositions": [
                {
                    "composition": sample_name,
                    "properties": [
                        {"property_name": "tensile strength", "value": str(stress), "value_numeric": stress, "unit": "MPa"}
                    ],
                }
            ]
        }
        adapted_bad = KnowMat2Adapter().adapt_raw_output(
            naive_payload,
            {"paper_id": pid, "doi": gt_trap.doi, "title": gt_trap.title, "year": year, "journal": journal},
        )
        res_bad = evaluate_paper(adapted_bad, gt_trap)
        assert res_bad.ood_scope_accuracy == 0.0, f"Trap {pid} failed to penalize naive ingestion"
        assert res_bad.formulation_f1 == 0.0
        assert res_bad.component_f1 == 0.0

        adapted_good = KnowMat2Adapter().adapt_raw_output(
            {"paper_level_ood": True, "compositions": []},
            {"paper_id": pid, "doi": gt_trap.doi, "title": gt_trap.title, "year": year, "journal": journal},
        )
        res_good = evaluate_paper(adapted_good, gt_trap)
        assert res_good.ood_scope_accuracy == 1.0, f"Trap {pid} failed to reward proper abstention"
        assert res_good.composite_score == 1.0

    # Verify KnowMat2Adapter explicitly detects WS2 filler keyword when present in sample label
    ws2_tagged = KnowMat2Adapter().adapt_raw_output(
        {"compositions": [{"composition": "16 wt% TA-WS2/PU", "properties": []}]},
        {"paper_id": "PMC7910491", "doi": suite["PMC7910491"].doi, "title": suite["PMC7910491"].title, "year": 2021, "journal": "Nature Communications"},
    )
    assert ws2_tagged.formulations[0].material_scope == MaterialScope.NANOCOMPOSITE_OR_FILLED


def test_end_to_end_eval_runner(tmp_path: Path) -> None:
    suite = load_gold_suite()
    pred_dir = tmp_path / "preds"
    out_dir = tmp_path / "eval_out"
    pred_dir.mkdir()

    # Export Gold suite as native JSON predictions -> must score 1.0 across all 25 papers
    for pid, paper in suite.items():
        (pred_dir / f"{pid}.json").write_text(paper.model_dump_json(indent=2), encoding="utf-8")

    summary = run_evaluation("native", pred_dir, out_dir, pipeline_label="gold_oracle_sanity")
    assert summary["overall"]["composite_score"] == 1.0
    assert summary["overall"]["ood_scope_accuracy"] == 1.0
    assert (out_dir / "eval_summary.json").exists()
    assert (out_dir / "per_paper_metrics.csv").exists()
    assert (out_dir / "eval_report.md").exists()

    # Also test dual-agent diff helper
    diff_md = render_dual_agent_diff(suite["PMC8434390"], suite["PMC8434390"])
    assert "Formulation F1: `1.000`" in diff_md
