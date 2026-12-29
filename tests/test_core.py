"""Comprehensive unit & integration tests grounded in real polymer extraction failure modes."""

from __future__ import annotations

import pytest

from polyformbench import (
    ComponentFeed,
    ComponentRole,
    DynamicBondType,
    EvidenceModality,
    FeedUnit,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MeasurementKind,
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    PolymerRegistry,
    Provenance,
    StimulusType,
    TreatmentBranch,
    canonicalize_smiles,
    evaluate_paper,
    verify_formulation,
    verify_paper,
)


def _prov(loc: str = "Table 1") -> Provenance:
    return Provenance(document="main", modality=EvidenceModality.MAIN_TABLE, location=loc)


def _make_clean_paper() -> PaperExtraction:
    """Realistic multi-branch dynamic oxime-carbamate + H-bond WPU paper (modeled on PMC11851271)."""
    d8a2 = FormulationRecord(
        sample_id="D8A2WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.5,
        is_waterborne=True,
        components=[
            ComponentFeed(
                role=ComponentRole.ISOCYANATE,
                monomer=MonomerSpec(
                    canonical_id="IPDI",
                    raw_name_in_paper="IPDI",
                    smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                    functionality=2.0,
                ),
                amount=3.0,
                unit=FeedUnit.MOL_RATIO,
            ),
            ComponentFeed(
                role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
                oligomer=OligomerSpec(
                    canonical_id="PTMG",
                    raw_name_in_paper="PTMEG-2000",
                    repeat_unit_psmiles="[*]CCCCO[*]",
                    mn_g_mol=2000.0,
                    functionality=2.0,
                ),
                amount=1.0,
                unit=FeedUnit.MOL_RATIO,
            ),
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DMG",
                    raw_name_in_paper="DMG",
                    smiles="CC(=NO)C(C)=NO",
                    functionality=2.0,
                ),
                amount=0.8,
                unit=FeedUnit.MOL_RATIO,
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="AGM",
                    raw_name_in_paper="AGM",
                    smiles="Cc1nc(N)nc(N)n1",
                    functionality=2.0,
                ),
                amount=0.2,
                unit=FeedUnit.MOL_RATIO,
            ),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=33.04, unit="MPa", provenance=_prov()),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=954.79, unit="%", provenance=_prov()),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=90.66, unit="MJ/m^3", provenance=_prov()),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_80C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=29.77, unit="MPa", provenance=_prov("Fig 5a")),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=90.1, unit="%", provenance=_prov("Fig 5a")),
                ],
            ),
        ],
    )

    d8a2_cnt = FormulationRecord(
        sample_id="D8A2WPU-CNT",
        material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
        dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
        components=[
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name="CNT",
                amount=2.0,
                unit=FeedUnit.WT_PERCENT,
            ),
        ],
        branches=[],
    )

    return PaperExtraction(
        paper_id="PMC11851271_TEST",
        doi="10.1039/d4ra08456j",
        title="Test Oxime-Urethane WPU",
        year=2025,
        journal="RSC Advances",
        has_si=True,
        evidence_tier="L2_cross_si",
        formulations=[d8a2, d8a2_cnt],
    )


def test_registry_all_monomer_smiles_valid_and_connected() -> None:
    reg = PolymerRegistry()
    assert len(reg.monomers) >= 30
    assert len(reg.oligomers) >= 10
    for cid, entry in reg.monomers.items():
        can = canonicalize_smiles(entry.smiles)
        assert can is not None, f"Invalid SMILES in registry for {cid}: {entry.smiles}"
        assert "." not in can, f"Disconnected SMILES in registry for {cid}: {entry.smiles}"
    # Verify historical fixes took effect
    assert reg.resolve_monomer("DMPA").smiles == "CC(CO)(CO)C(=O)O"
    assert reg.resolve_oligomer("PTMEG-2000").canonical_id == "PTMG"


def test_clean_paper_passes_all_hard_rules() -> None:
    paper = _make_clean_paper()
    report = verify_paper(paper)
    assert report.passed, f"Unexpected errors: {report.errors}"
    assert report.hard_pass_rate == 1.0


def test_verifier_catches_real_historical_failure_modes() -> None:
    # 1. Broken disconnected radical SMILES from raw 二硫动态键.csv ('DHDPD')
    bad_smiles_form = FormulationRecord(
        sample_id="PU1_bad_smiles",
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DHDPD",
                    raw_name_in_paper="DHDPD",
                    smiles="OC1=CC=C(SC)C=C1.CC2=CC=C(O)C=C2.[S]",
                ),
            ),
            # 2. Oligomer PTMEG-2000 wrongly placed in MonomerSpec as BDO
            ComponentFeed(
                role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
                monomer=MonomerSpec(
                    canonical_id="PTMEG-2000",
                    raw_name_in_paper="PTMEG-2000",
                    smiles="OCCCCO",
                ),
            ),
        ],
    )
    issues = verify_formulation(bad_smiles_form)
    rule_ids = {i.rule_id for i in issues}
    assert "V02_SMILES_DISCONNECTED_FRAGMENT" in rule_ids
    assert "V02_SMILES_RADICAL" in rule_ids
    assert "V03_OLIGOMER_AS_MONOMER" in rule_ids
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" in rule_ids  # No S-S bond in broken fragment!


def test_verifier_catches_conservation_stoichiometry_and_physics_violations() -> None:
    bad_form = FormulationRecord(
        sample_id="PU_CNT_conflict",  # Contains CNT keyword while marked neat!
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        reported_r_nco_oh=1.0,
        components=[
            ComponentFeed(
                role=ComponentRole.ISOCYANATE,
                monomer=MonomerSpec(canonical_id="IPDI", raw_name_in_paper="IPDI", smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1", functionality=2.0),
                amount=80.0,
                unit=FeedUnit.WT_PERCENT,
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles="OCCCCO", functionality=2.0),
                amount=60.0,
                unit=FeedUnit.WT_PERCENT,
            ),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=10.0, unit="MPa"),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_60C_1h",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=1.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=15.0, unit="MPa"),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=90.0, unit="%"),
                ],
            ),
        ],
    )
    issues = verify_formulation(bad_form)
    rule_ids = {i.rule_id for i in issues}
    assert "V05_FRACTION_CONSERVATION" in rule_ids
    assert "V07_HEALED_EXCEEDS_PRISTINE" in rule_ids
    assert "V08_HEALING_EFF_MISMATCH" in rule_ids
    assert "V10_SCOPE_FILLER_CONFLICT" in rule_ids


def test_evaluator_perfect_vs_branch_collapse_and_protocol_confusion() -> None:
    gt = _make_clean_paper()
    # Perfect match scores 1.0 across all axes
    perfect = evaluate_paper(gt, gt)
    assert perfect.composite_score == 1.0
    assert perfect.measurement_f1 == 1.0
    assert perfect.lineage_f1 == 1.0

    # Simulate a pipeline that collapses the healed branch into pristine AND marks CNT composite as neat
    degraded = gt.model_copy(deep=True)
    degraded.formulations[0].branches[1].stimulus = StimulusType.NONE_PRISTINE
    degraded.formulations[0].branches[1].cycle_index = 0
    degraded.formulations[1].material_scope = MaterialScope.NEAT_DYNAMIC_POLYMER

    res = evaluate_paper(degraded, gt)
    assert res.lineage_f1 < 0.75
    assert res.measurement_f1 < 1.0  # Measurements on collapsed branch do NOT get credit!
    assert res.ood_scope_accuracy == 0.5  # Misclassified CNT composite as neat
    assert res.n_verifier_errors >= 1
