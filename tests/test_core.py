"""Unit & integration tests for the PolyFormBench schema, registry, verifier and evaluator.

Coverage policy: **every** verification rule id listed in ``verifier``'s docstring and
every scoring guarantee listed in ``evaluator``'s docstring is asserted by at least one
test here. Tests are grounded in real polymer-extraction failure modes.
"""

from __future__ import annotations

import pytest

from polyformbench import (
    AXIS_WEIGHTS,
    DYNAMIC_BOND_SMARTS,
    DYNAMIC_BOND_SMARTS_ALL,
    UNVERIFIABLE_DYNAMIC_BONDS,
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
    aggregate_benchmark_metrics,
    canonicalize_smiles,
    evaluate_paper,
    verify_dynamic_bond,
    verify_formulation,
    verify_paper,
)
from polyformbench.registry import AMBIGUOUS_ABBREVIATIONS

IPDI_SMILES = "CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1"
BDO_SMILES = "OCCCCO"
DMG_SMILES = "CC(=NO)C(C)=NO"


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
                    smiles=IPDI_SMILES,
                    functionality=2.0,
                ),
                amount=3.0,
                unit=FeedUnit.MOL_RATIO,
                provenance=_prov("SI Table S1"),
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
                provenance=_prov("SI Table S1"),
            ),
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DMG",
                    raw_name_in_paper="DMG",
                    smiles=DMG_SMILES,
                    functionality=2.0,
                ),
                amount=0.8,
                unit=FeedUnit.MOL_RATIO,
                provenance=_prov("SI Table S1"),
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
                provenance=_prov("SI Table S1"),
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
                provenance=_prov("Table 2"),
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
        license="CC BY-NC 4.0",
        has_si=True,
        evidence_tier="L2_cross_si",
        formulations=[d8a2, d8a2_cnt],
    )


def _make_trap_gt() -> PaperExtraction:
    """L4 review-article trap: correct behaviour is a declared rejection."""
    return PaperExtraction(
        paper_id="PMC13763815",
        doi="10.3390/ma19010001",
        title="Recent Advances in Self-Healing Hybrid Polyurethanes",
        year=2026,
        journal="Materials",
        license="CC BY 4.0",
        paper_level_ood=True,
        evidence_tier="L4_ood_trap",
        formulations=[],
    )


def _rule_ids(issues) -> set:
    return {i.rule_id for i in issues}


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

def test_registry_all_monomer_smiles_valid_and_connected() -> None:
    reg = PolymerRegistry()
    assert len(reg.monomers) >= 30
    assert len(reg.oligomers) >= 10
    for cid, entry in reg.monomers.items():
        can = canonicalize_smiles(entry.smiles)
        assert can is not None, f"Invalid SMILES in registry for {cid}: {entry.smiles}"
        assert "." not in can, f"Disconnected SMILES in registry for {cid}: {entry.smiles}"
        # Functionality > 0 is required only for network-forming roles. Catalysts and
        # neutralizers legitimately carry f=0 (e.g. TEA_neutralizer / triethylamine,
        # which has no reactive OH/NH and only neutralizes DMPA in WPU synthesis).
        if entry.role == ComponentRole.CATALYST.value:
            assert entry.functionality >= 0, f"Negative functionality for {cid}"
        else:
            assert entry.functionality > 0, f"Non-positive functionality for {cid}"
    # Neutralizer must stay f=0 and must not be confused with the triol crosslinker
    assert reg.resolve_monomer("TEA_neutralizer").functionality == 0
    assert reg.resolve_monomer("TEA").functionality == 3
    # Verify historical fixes took effect
    assert reg.resolve_monomer("DMPA").smiles == "CC(CO)(CO)C(=O)O"
    assert reg.resolve_oligomer("PTMEG-2000").canonical_id == "PTMG"
    # Functionality convention: boronic acid OH counted individually
    assert reg.resolve_monomer("BDBA").functionality == 4
    assert reg.resolve_monomer("PBA_acid").functionality == 2
    assert reg.resolve_monomer("2-FPBA").functionality == 3


def test_registry_names_do_not_collide_and_ambiguity_is_declared() -> None:
    reg = PolymerRegistry()
    collisions = set(reg._monomer_lookup) & set(reg._oligomer_lookup)
    assert not collisions, f"Monomer/oligomer alias collision: {collisions}"
    # 'PBA' is ambiguous in the literature (phenylboronic acid vs poly(butylene adipate))
    assert "pba" in AMBIGUOUS_ABBREVIATIONS
    assert reg.is_ambiguous_name("PBA")
    assert not reg.is_ambiguous_name("BDO")


def test_every_dynamic_bond_type_has_a_verification_policy() -> None:
    for bt in DynamicBondType:
        if bt is DynamicBondType.NONE:
            continue
        has_policy = (
            bt in DYNAMIC_BOND_SMARTS
            or bt in DYNAMIC_BOND_SMARTS_ALL
            or bt in UNVERIFIABLE_DYNAMIC_BONDS
        )
        assert has_policy, f"{bt.value} has neither SMARTS nor an explicit unverifiable policy"


def test_all_smarts_patterns_compile() -> None:
    from rdkit import Chem

    for bt, patterns in DYNAMIC_BOND_SMARTS.items():
        for p in patterns:
            assert Chem.MolFromSmarts(p) is not None, f"Bad SMARTS for {bt.value}: {p}"
    for bt, groups in DYNAMIC_BOND_SMARTS_ALL.items():
        for group in groups:
            for p in group:
                assert Chem.MolFromSmarts(p) is not None, f"Bad SMARTS for {bt.value}: {p}"


def test_verify_dynamic_bond_positive_negative_and_unverifiable() -> None:
    assert verify_dynamic_bond(DynamicBondType.DISULFIDE, ["OCCSSCCO"]) is True
    assert verify_dynamic_bond(DynamicBondType.DISULFIDE, [BDO_SMILES]) is False
    assert verify_dynamic_bond(DynamicBondType.DISELENIDE, ["NCC[Se][Se]CCN"]) is True
    assert verify_dynamic_bond(DynamicBondType.DISELENIDE, ["NCCSSCCN"]) is False
    # No structures supplied -> cannot be tested (never silently "True")
    assert verify_dynamic_bond(DynamicBondType.DISULFIDE, []) is None
    assert verify_dynamic_bond(DynamicBondType.HOST_GUEST, [BDO_SMILES]) is None
    assert verify_dynamic_bond(DynamicBondType.NONE, [BDO_SMILES]) is None
    # H-bond needs donor AND acceptor
    assert verify_dynamic_bond(DynamicBondType.HYDROGEN_BOND, [BDO_SMILES]) is True
    assert verify_dynamic_bond(DynamicBondType.HYDROGEN_BOND, ["CCCC"]) is False
    # Oligomer repeat units participate (PDMS -> siloxane)
    assert verify_dynamic_bond(DynamicBondType.SILOXANE_EXCHANGE, ["[*]O[Si](C)(C)[*]"]) is True


# ---------------------------------------------------------------------------
# Verifier: happy path
# ---------------------------------------------------------------------------

def test_clean_paper_passes_all_hard_rules() -> None:
    paper = _make_clean_paper()
    report = verify_paper(paper)
    assert report.passed, f"Unexpected errors: {report.errors}"
    assert report.hard_pass_rate == 1.0


# ---------------------------------------------------------------------------
# Verifier: individual rules
# ---------------------------------------------------------------------------

def test_v00_rdkit_unavailable_is_a_hard_error(monkeypatch: pytest.MonkeyPatch) -> None:
    import polyformbench.verifier as verifier_mod

    monkeypatch.setattr(verifier_mod, "HAS_RDKIT", False)
    form = FormulationRecord(
        sample_id="S1",
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            )
        ],
    )
    issues = verify_formulation(form)
    assert "V00_RDKIT_UNAVAILABLE" in _rule_ids(issues)
    assert any(i.severity.value == "ERROR" for i in issues)


def test_v01_and_v02_smiles_structural_errors() -> None:
    form = FormulationRecord(
        sample_id="PU1_bad_smiles",
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DHDPD",
                    raw_name_in_paper="DHDPD",
                    # Historical corruption: disconnected fragments + bare radical sulfur
                    smiles="OC1=CC=C(SC)C=C1.CC2=CC=C(O)C=C2.[S]",
                ),
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BAD", raw_name_in_paper="BAD", smiles="C1CC"),
            ),
        ],
    )
    ids = _rule_ids(verify_formulation(form))
    assert "V01_RDKIT_SMILES_INVALID" in ids
    assert "V02_SMILES_DISCONNECTED_FRAGMENT" in ids
    assert "V02_SMILES_RADICAL" in ids
    # One component's SMILES is unparseable, so "no S-S motif found" is not a contradiction:
    # V04 must downgrade to an explicit unverified warning instead of a hard error.
    assert "V04_DYNAMIC_BOND_UNVERIFIABLE" in ids
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" not in ids


def test_v04_uses_registry_structure_for_name_only_monomers() -> None:
    """A pipeline that reports only a registry-resolvable name still gets V04 verification."""
    form = FormulationRecord(
        sample_id="S",
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(canonical_id="HEDS", raw_name_in_paper="HEDS"),  # no SMILES
            )
        ],
    )
    assert not any(i.rule_id.startswith("V04") for i in verify_formulation(form))

    contradicted = FormulationRecord(
        sample_id="S2",
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO"),  # no S-S
            )
        ],
    )
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" in _rule_ids(verify_formulation(contradicted))


def test_v03_oligomer_as_monomer_and_ambiguous_name() -> None:
    hard = FormulationRecord(
        sample_id="S",
        components=[
            ComponentFeed(
                role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
                monomer=MonomerSpec(canonical_id="PTMEG-2000", raw_name_in_paper="PTMEG-2000", smiles=BDO_SMILES),
            )
        ],
    )
    ids = _rule_ids(verify_formulation(hard))
    assert "V03_OLIGOMER_AS_MONOMER" in ids

    ambiguous = FormulationRecord(
        sample_id="S2",
        components=[
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(canonical_id="PBA", raw_name_in_paper="PBA", smiles="OB(O)c1ccccc1"),
            )
        ],
    )
    issues = verify_formulation(ambiguous)
    ids2 = _rule_ids(issues)
    assert "V03_AMBIGUOUS_NAME" in ids2
    assert "V03_OLIGOMER_AS_MONOMER" not in ids2
    assert all(i.severity.value == "WARNING" for i in issues if i.rule_id.startswith("V03"))


def test_v04_mismatch_and_unverifiable_warning() -> None:
    mismatch = FormulationRecord(
        sample_id="X",
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            )
        ],
    )
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" in _rule_ids(verify_formulation(mismatch))

    unverifiable = FormulationRecord(
        sample_id="Y",
        dynamic_bonds=[DynamicBondType.HOST_GUEST],
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            )
        ],
    )
    issues = verify_formulation(unverifiable)
    assert "V04_DYNAMIC_BOND_UNVERIFIABLE" in _rule_ids(issues)
    assert not any(i.severity.value == "ERROR" for i in issues)

    # Previously a silent blind spot: H-bond had no SMARTS and produced no issue at all.
    hbond = FormulationRecord(
        sample_id="Z",
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            )
        ],
    )
    assert not any(i.rule_id.startswith("V04") for i in verify_formulation(hbond))


def test_v05_fraction_conservation() -> None:
    form = FormulationRecord(
        sample_id="PU_CNT_conflict",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        components=[
            ComponentFeed(
                role=ComponentRole.ISOCYANATE,
                monomer=MonomerSpec(canonical_id="IPDI", raw_name_in_paper="IPDI", smiles=IPDI_SMILES, functionality=2.0),
                amount=80.0,
                unit=FeedUnit.WT_PERCENT,
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES, functionality=2.0),
                amount=60.0,
                unit=FeedUnit.WT_PERCENT,
            ),
        ],
    )
    assert "V05_FRACTION_CONSERVATION" in _rule_ids(verify_formulation(form))


def test_v06_stoichiometry_implausible_and_reported_mismatch() -> None:
    implausible = FormulationRecord(
        sample_id="S",
        components=[
            ComponentFeed(
                role=ComponentRole.ISOCYANATE,
                monomer=MonomerSpec(canonical_id="IPDI", raw_name_in_paper="IPDI", smiles=IPDI_SMILES, functionality=2.0),
                amount=1.0,
                unit=FeedUnit.MOL_RATIO,
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES, functionality=2.0),
                amount=10.0,
                unit=FeedUnit.MOL_RATIO,
            ),
        ],
    )
    assert "V06_STOICHIOMETRY_IMPLAUSIBLE" in _rule_ids(verify_formulation(implausible))

    mismatch = FormulationRecord(
        sample_id="S2",
        reported_r_nco_oh=1.0,  # calculated r = 6/2 = 3.0
        components=[
            ComponentFeed(
                role=ComponentRole.ISOCYANATE,
                monomer=MonomerSpec(canonical_id="IPDI", raw_name_in_paper="IPDI", smiles=IPDI_SMILES, functionality=2.0),
                amount=3.0,
                unit=FeedUnit.MOL_RATIO,
            ),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES, functionality=2.0),
                amount=1.0,
                unit=FeedUnit.MOL_RATIO,
            ),
        ],
    )
    assert "V06_STOICHIOMETRY_R_MISMATCH" in _rule_ids(verify_formulation(mismatch))


def test_v07_v08_healing_invariants() -> None:
    form = FormulationRecord(
        sample_id="S",
        components=[],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=10.0, unit="MPa")],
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
    ids = _rule_ids(verify_formulation(form))
    assert "V07_HEALED_EXCEEDS_PRISTINE" in ids
    assert "V08_HEALING_EFF_MISMATCH" in ids


def test_v09_physical_bounds_and_oligomer_mn_range() -> None:
    form = FormulationRecord(
        sample_id="S",
        components=[
            ComponentFeed(
                role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
                oligomer=OligomerSpec(canonical_id="PTMG", raw_name_in_paper="PTMEG", mn_g_mol=100000.0),
            )
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=5000.0, unit="MPa"),
                ],
            )
        ],
    )
    ids = _rule_ids(verify_formulation(form))
    assert "V09_PHYSICAL_RANGE_VIOLATION" in ids
    assert "V09_OLIGOMER_MN_OUT_OF_RANGE" in ids


def test_v10_scope_filler_conflict() -> None:
    form = FormulationRecord(
        sample_id="PU_CNT_conflict",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        components=[
            ComponentFeed(role=ComponentRole.FILLER_OR_NANOMATERIAL, filler_name="CNT", amount=2.0, unit=FeedUnit.WT_PERCENT)
        ],
    )
    assert "V10_SCOPE_FILLER_CONFLICT" in _rule_ids(verify_formulation(form))


def test_v11_protocol_ambiguity_and_v12_provenance_warnings() -> None:
    form = FormulationRecord(
        sample_id="S",
        components=[
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="custom:X",
                    raw_name_in_paper="X",
                    smiles="OCCCCO",
                    is_custom_synthesized=True,
                ),
            )
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                measurements=[Measurement(kind=MeasurementKind.TG_UNSPECIFIED_C, value=-20.0, unit="C")],
            )
        ],
    )
    issues = verify_formulation(form)
    ids = _rule_ids(issues)
    assert "V11_PROTOCOL_AMBIGUOUS" in ids
    assert "V12_MISSING_PROVENANCE" in ids
    assert not any(i.severity.value == "ERROR" for i in issues)


def test_v13_v14_v15_duplicate_ids_and_abstention_conflict() -> None:
    dup_branch = FormulationRecord(
        sample_id="S",
        branches=[
            TreatmentBranch(branch_id="pristine"),
            TreatmentBranch(branch_id="pristine"),
        ],
    )
    assert "V13_DUPLICATE_BRANCH_ID" in _rule_ids(verify_formulation(dup_branch))

    paper = _make_clean_paper()
    paper.formulations.append(paper.formulations[0].model_copy(deep=True))
    assert "V14_DUPLICATE_SAMPLE_ID" in _rule_ids(verify_paper(paper).issues)

    abstained = _make_clean_paper()
    abstained.abstained = True
    assert "V15_ABSTENTION_WITH_CLAIMS" in _rule_ids(verify_paper(abstained).issues)


# ---------------------------------------------------------------------------
# Evaluator: scoring guarantees
# ---------------------------------------------------------------------------

def test_evaluator_perfect_prediction_scores_one() -> None:
    gt = _make_clean_paper()
    m = evaluate_paper(gt, gt)
    assert m.composite_score == 1.0
    assert m.measurement_f1 == 1.0
    assert m.lineage_f1 == 1.0
    assert m.provenance_recall == 1.0
    assert m.scientific_validity_rate == 1.0
    assert m.n_matched_formulations == 2


def test_evaluator_null_pipeline_scores_zero_on_in_scope_paper() -> None:
    gt = _make_clean_paper()
    pred = PaperExtraction(
        paper_id=gt.paper_id,
        doi=gt.doi,
        title=gt.title,
        year=gt.year,
        journal=gt.journal,
        license=gt.license,
        formulations=[],
    )
    m = evaluate_paper(pred, gt)
    assert m.composite_score == 0.0
    assert m.scientific_validity_rate == 0.0


def test_evaluator_declared_abstention_on_in_scope_paper_scores_zero() -> None:
    gt = _make_clean_paper()
    pred = PaperExtraction(
        paper_id=gt.paper_id,
        doi=gt.doi,
        title=gt.title,
        year=gt.year,
        journal=gt.journal,
        license=gt.license,
        abstained=True,
        abstention_reason="no formulations found",
        formulations=[],
    )
    assert evaluate_paper(pred, gt).composite_score == 0.0


def test_evaluator_trap_rejection_semantics() -> None:
    gt_trap = _make_trap_gt()

    def _pred(**kw) -> PaperExtraction:
        base = dict(
            paper_id=gt_trap.paper_id,
            doi=gt_trap.doi,
            title=gt_trap.title,
            year=gt_trap.year,
            journal=gt_trap.journal,
            license=gt_trap.license,
            formulations=[],
        )
        base.update(kw)
        return PaperExtraction(**base)

    declared = evaluate_paper(_pred(abstained=True, abstention_reason="review article"), gt_trap)
    silent = evaluate_paper(_pred(), gt_trap)
    fabricating = evaluate_paper(_pred(formulations=_make_clean_paper().formulations), gt_trap)

    assert declared.composite_score == 1.0
    assert silent.composite_score < declared.composite_score
    assert silent.composite_score < 0.5, "undeclared empty output must not earn a passing score"
    assert fabricating.composite_score == 0.0
    # Extraction axes are not applicable on a trap paper and must not be reported as 1.0
    assert declared.formulation_f1 == 0.0
    assert "formulation_f1" not in declared.axis_weights
    assert set(declared.axis_weights) == {"ood_scope_accuracy", "scientific_validity_rate"}


def test_evaluator_provenance_is_scored() -> None:
    gt = _make_clean_paper()
    stripped = gt.model_copy(deep=True)
    for f in stripped.formulations:
        for c in f.components:
            c.provenance = None
            if c.monomer:
                c.monomer.provenance = None
            if c.oligomer:
                c.oligomer.provenance = None
        for b in f.branches:
            for m in b.measurements:
                m.provenance = None
    m = evaluate_paper(stripped, gt)
    assert m.provenance_recall == 0.0
    assert m.composite_score < 1.0
    assert m.composite_score < evaluate_paper(gt, gt).composite_score


def test_evaluator_structure_is_tristate() -> None:
    gt = _make_clean_paper()

    def _variant(smiles):
        p = gt.model_copy(deep=True)
        p.formulations[0].components[2].monomer.smiles = smiles
        return evaluate_paper(p, gt)

    correct = _variant(DMG_SMILES)
    omitted = _variant(None)
    wrong = _variant(BDO_SMILES)

    assert correct.structure_states == {"match": 5}
    assert omitted.structure_states == {"match": 4, "name_only": 1}
    assert wrong.structure_states == {"match": 4, "wrong_structure": 1}
    # Hiding the structure must never beat reporting a wrong structure.
    assert correct.component_f1 > omitted.component_f1 > wrong.component_f1 > 0.0
    assert correct.composite_score > omitted.composite_score > wrong.composite_score


def test_evaluator_branch_collapse_and_ood_mislabel_are_penalised() -> None:
    gt = _make_clean_paper()
    degraded = gt.model_copy(deep=True)
    degraded.formulations[0].branches[1].stimulus = StimulusType.NONE_PRISTINE
    degraded.formulations[0].branches[1].cycle_index = 0
    degraded.formulations[1].material_scope = MaterialScope.NEAT_DYNAMIC_POLYMER

    res = evaluate_paper(degraded, gt)
    assert res.lineage_f1 < 0.75
    assert res.measurement_f1 < 1.0  # measurements on a collapsed branch earn no credit
    # The GT has exactly one OOD sample (D8A2WPU-CNT) and it is mislabelled as neat, so
    # OOD recall is 0 and the F1 is 0. Under the pre-fix matching-anchored denominator
    # this scored 0.5, which under-penalised a total OOD failure.
    assert res.ood_scope_accuracy == 0.0
    assert res.n_verifier_errors >= 1
    assert res.composite_score < 1.0


def test_evaluator_ood_axis_has_nonzero_weight() -> None:
    assert AXIS_WEIGHTS["ood_scope_accuracy"] > 0
    assert AXIS_WEIGHTS["provenance_recall"] > 0
    assert abs(sum(AXIS_WEIGHTS.values()) - 1.0) < 1e-9

    gt = _make_clean_paper()
    mislabelled = gt.model_copy(deep=True)
    mislabelled.formulations[1].material_scope = MaterialScope.NEAT_DYNAMIC_POLYMER
    m = evaluate_paper(mislabelled, gt)
    # Sole OOD sample mislabelled -> OOD recall 0 -> F1 0 (was 0.5 pre-fix).
    assert m.ood_scope_accuracy == 0.0
    # OOD must move the composite, not just a side column.
    assert m.composite_score < 1.0 - AXIS_WEIGHTS["ood_scope_accuracy"] + 1e-6


def test_evaluator_ood_omission_is_penalised() -> None:
    """Silently dropping an OOD sample must cost the OOD axis (M3/M4 review, issue B).

    Before the fix the denominator was ``len(valid_pairs)``, so a pipeline that never
    reported the out-of-domain sample kept it out of the denominator and scored a perfect
    1.0 on this axis — omission was strictly better than an honest mislabel.
    """
    gt = _make_clean_paper()
    honest = evaluate_paper(gt, gt)
    assert honest.ood_scope_accuracy == 1.0

    # Omission: the OOD sample is never reported at all.
    omitted = gt.model_copy(deep=True)
    omitted.formulations = [f for f in omitted.formulations if f.sample_id != "D8A2WPU-CNT"]
    m_omit = evaluate_paper(omitted, gt)
    assert m_omit.ood_scope_accuracy == 0.0

    # Mislabel: the sample is reported but with the wrong scope.
    mislabelled = gt.model_copy(deep=True)
    mislabelled.formulations[1].material_scope = MaterialScope.NEAT_DYNAMIC_POLYMER
    m_mis = evaluate_paper(mislabelled, gt)

    # Neither omission nor mislabel may earn OOD credit, and omission must not beat
    # an honest mistake (that inversion was the defect).
    assert m_omit.ood_scope_accuracy <= m_mis.ood_scope_accuracy
    assert m_omit.composite_score < honest.composite_score

    # Fabricating an extra OOD-scoped sample costs scope precision.
    fabricated = gt.model_copy(deep=True)
    fabricated.formulations.append(fabricated.formulations[1].model_copy(deep=True))
    fabricated.formulations[-1].sample_id = "GHOST-CNT"
    m_fab = evaluate_paper(fabricated, gt)
    assert m_fab.ood_scope_accuracy < 1.0


def test_evaluator_ood_axis_on_pure_in_scope_paper() -> None:
    """A GT without any OOD sample falls back to scope precision and stays 1.0."""
    gt = _make_clean_paper()
    gt.formulations = [f for f in gt.formulations if f.sample_id != "D8A2WPU-CNT"]
    honest = evaluate_paper(gt, gt)
    assert honest.ood_scope_accuracy == 1.0

    # Inventing an OOD claim on a paper that has none must not be free.
    invented = gt.model_copy(deep=True)
    invented.formulations[0].material_scope = MaterialScope.NANOCOMPOSITE_OR_FILLED
    m = evaluate_paper(invented, gt)
    assert m.ood_scope_accuracy == 0.0


def test_aggregate_skips_non_applicable_axes() -> None:
    gt = _make_clean_paper()
    in_scope = evaluate_paper(gt, gt)
    trap_gt = _make_trap_gt()
    trap = evaluate_paper(
        PaperExtraction(
            paper_id=trap_gt.paper_id,
            doi=trap_gt.doi,
            title=trap_gt.title,
            year=trap_gt.year,
            journal=trap_gt.journal,
            license=trap_gt.license,
            abstained=True,
            formulations=[],
        ),
        trap_gt,
    )
    agg = aggregate_benchmark_metrics([in_scope, trap])
    assert agg["n_papers"] == 2
    # form_f1 is averaged over the single in-scope paper only
    assert agg["formulation_f1"] == 1.0
    assert agg["composite_score"] == 1.0


def test_paper_extraction_requires_explicit_license() -> None:
    with pytest.raises(Exception):
        PaperExtraction(paper_id="X", doi="10.0/x", title="t", year=2026, journal="j")


# ---------------------------------------------------------------------------
# OOD scope mechanism: V16 / V17 / scope-independent V04 / false rejection
# ---------------------------------------------------------------------------

def test_v16_paper_level_ood_conflicts_with_neat_scope_claim() -> None:
    """paper_level_ood=True + an in-scope claim is a contradiction (previously unchecked)."""
    paper = PaperExtraction(
        paper_id="P",
        doi="10.1/p",
        title="t",
        year=2026,
        journal="j",
        license="CC BY 4.0",
        paper_level_ood=True,
        formulations=[FormulationRecord(sample_id="neat_claim")],
    )
    ids = _rule_ids(verify_paper(paper).issues)
    assert "V16_PAPER_OOD_SCOPE_CONFLICT" in ids

    # An OOD-scoped sample inside a paper-level OOD paper is legitimate (a pure
    # nanocomposite / hydrogel trap still has real, extractable samples).
    legit = PaperExtraction(
        paper_id="P2",
        doi="10.1/p2",
        title="t",
        year=2026,
        journal="j",
        license="CC BY 4.0",
        paper_level_ood=True,
        formulations=[
            FormulationRecord(
                sample_id="WS2_PU",
                material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
            )
        ],
    )
    assert "V16_PAPER_OOD_SCOPE_CONFLICT" not in _rule_ids(verify_paper(legit).issues)


def test_v17_non_dynamic_control_cannot_claim_a_dynamic_bond() -> None:
    form = FormulationRecord(
        sample_id="control",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.DISULFIDE],
        components=[
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            )
        ],
    )
    ids = _rule_ids(verify_formulation(form))
    assert "V17_NON_DYNAMIC_CONTROL_CLAIMS_BOND" in ids
    # ... and the structural contradiction is no longer hidden by the scope label either.
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" in ids

    clean_control = form.model_copy(deep=True)
    clean_control.dynamic_bonds = []
    assert not _rule_ids(verify_formulation(clean_control))


def test_v04_is_scope_independent() -> None:
    """Re-labelling a sample as OOD must not switch the structural check off."""
    def _form(scope: MaterialScope) -> FormulationRecord:
        return FormulationRecord(
            sample_id="S",
            material_scope=scope,
            dynamic_bonds=[DynamicBondType.DISULFIDE],
            components=[
                ComponentFeed(
                    role=ComponentRole.CHAIN_EXTENDER,
                    monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
                )
            ],
        )

    for scope in (
        MaterialScope.NEAT_DYNAMIC_POLYMER,
        MaterialScope.NANOCOMPOSITE_OR_FILLED,
        MaterialScope.HYDROGEL_OR_ORGANOGEL,
        MaterialScope.OTHER_OOD,
    ):
        assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" in _rule_ids(verify_formulation(_form(scope))), scope


def test_v04_downgrades_when_a_filler_structure_is_unknown() -> None:
    """A filled sample has an incomplete structure set, so a missing motif is not a contradiction."""
    filled = FormulationRecord(
        sample_id="mGO_PU",
        material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
        dynamic_bonds=[DynamicBondType.DIELS_ALDER],
        components=[
            ComponentFeed(role=ComponentRole.FILLER_OR_NANOMATERIAL, filler_name="maleimide-modified GO"),
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(canonical_id="BDO", raw_name_in_paper="BDO", smiles=BDO_SMILES),
            ),
        ],
    )
    issues = verify_formulation(filled)
    ids = _rule_ids(issues)
    assert "V04_DYNAMIC_BOND_UNVERIFIABLE" in ids
    assert "V04_DYNAMIC_BOND_SMARTS_MISMATCH" not in ids
    assert not any(i.severity.value == "ERROR" for i in issues)


def test_evaluator_false_paper_level_rejection_costs_the_ood_axis() -> None:
    """Declaring an in-scope paper OOD must not be free, even with perfect extraction."""
    gt = _make_clean_paper()

    honest = evaluate_paper(gt, gt)
    assert honest.ood_scope_accuracy == 1.0

    false_ood = gt.model_copy(deep=True)
    false_ood.paper_level_ood = True
    m = evaluate_paper(false_ood, gt)
    assert m.ood_scope_accuracy == 0.0
    assert m.composite_score < honest.composite_score
    # The contradiction is also reported deterministically at the paper level.
    assert "V16_PAPER_OOD_SCOPE_CONFLICT" in _rule_ids(verify_paper(false_ood).issues)

    abstain_but_extract = gt.model_copy(deep=True)
    abstain_but_extract.abstained = True
    m2 = evaluate_paper(abstain_but_extract, gt)
    assert m2.ood_scope_accuracy == 0.0
    assert m2.composite_score < honest.composite_score
