"""Held-Out v0.5 Draft — PMC11991231 (Polymers 2025, 17(7), 897).

DOI: 10.3390/polym17070897 | License: CC-BY-4.0 (verified from NCBI PMC XML).
Tests:
- Castor oil-derived dual dynamic (ester + imine) photothermal epoxy vitrimer series
  (0.4-ASB-ECO through 1.2-ASB-ECO) plus imine-free control (1.0-DBP-ECO).
- Exact gram feeds in Table 1, monotonic DMA Tg progression (0, 33, 70, 81, 85 C),
  stress relaxation Ea (37.2541 kJ/mol), pristine tensile/toughness/elongation, and
  visible-light photothermal healing (2 h, 380-800 nm, 0.53 W).
"""

from polyformbench.schema import (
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
    PaperExtraction,
    Provenance,
    StimulusType,
    TreatmentBranch,
)


def _p(mod: EvidenceModality, loc: str, quote: str | None = None) -> Provenance:
    return Provenance(document="main", modality=mod, location=loc, quote_or_note=quote)


def build_pmc11991231() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Compositions for preparing ASB-ECO and DBP-ECO (g)")
    s322 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2.2", "DMA Tg values of 0, 33, 70, 81, and 85 C")
    s323 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2.3", "Ea = 37.2541 kJ/mol for 1.0-ASB-ECO")
    s33 = _p(EvidenceModality.MAIN_TEXT, "Section 3.3", "Tensile properties (10 mm/min) and photothermal healing (2 h)")

    asb = MonomerSpec(
        canonical_id="ASB_VAN_MDA",
        raw_name_in_paper="aromatic Schiff base (ASB, vanillin-MDA)",
        smiles="COc1cc(/C=N/c2ccc(Cc3ccc(/N=C/c4ccc(O)c(OC)c4)cc3)cc2)ccc1O",
        functionality=2.0,
        molecular_weight_g_mol=466.54,
        provenance=t1,
    )
    dbp = MonomerSpec(
        canonical_id="DBP",
        raw_name_in_paper="4,4'-dihydroxybiphenyl (DBP)",
        smiles="Oc1ccc(-c2ccc(O)cc2)cc1",
        functionality=2.0,
        molecular_weight_g_mol=186.21,
        provenance=t1,
    )
    eco = MonomerSpec(
        canonical_id="ECO",
        raw_name_in_paper="epoxidized castor oil (ECO)",
        smiles="CCCCCC1OC1CC(O)CCCCCCCC(=O)OCC(COC(=O)CCCCCCCC(O)CC2OC2CCCCCC)OC(=O)CCCCCCCC(O)CC3OC3CCCCCC",
        functionality=3.0,
        provenance=t1,
    )

    series = [
        ("0.4-ASB-ECO", 3.72, 0.0, [
            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.976, unit="MPa", strain_rate_mm_min=10.0, provenance=s33),
            Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=30.33, unit="MJ/m^3", strain_rate_mm_min=10.0, provenance=s33),
            Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=29.88, unit="%", strain_rate_mm_min=10.0, provenance=s33),
        ], []),
        ("0.6-ASB-ECO", 5.29, 33.0, [], []),
        ("0.8-ASB-ECO", 7.65, 70.0, [], []),
        ("1.0-ASB-ECO", 9.32, 81.0, [
            Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=37.2541, unit="kJ/mol", provenance=s323),
            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=20.67, unit="MPa", strain_rate_mm_min=10.0, provenance=s33),
            Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=47.83, unit="MJ/m^3", strain_rate_mm_min=10.0, provenance=s33),
            Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=4.39, unit="%", strain_rate_mm_min=10.0, provenance=s33),
        ], [
            TreatmentBranch(
                branch_id="heal_light_2h_c1",
                stimulus=StimulusType.LIGHT_UV_NIR,
                duration_h=2.0,
                cycle_index=1,
                treatment_notes="Cold visible-light source (380-800 nm, 0.53 W) for 2 h",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=86.52, unit="%", strain_rate_mm_min=10.0, provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_TOUGHNESS_PCT, value=74.04, unit="%", strain_rate_mm_min=10.0, provenance=s33),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_light_2h_c4",
                stimulus=StimulusType.LIGHT_UV_NIR,
                duration_h=2.0,
                cycle_index=4,
                treatment_notes="After four fracture-healing cycles",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT, value=71.0, unit="%", strain_rate_mm_min=10.0, provenance=s33),
                ],
            ),
        ]),
        ("1.2-ASB-ECO", 11.18, 85.0, [], []),
    ]

    formulations = []
    for sid, asb_g, tg_dma, extra_m, heal_branches in series:
        formulations.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
                dynamic_bonds=[DynamicBondType.IMINE_SCHIFF_BASE, DynamicBondType.TRANSESTERIFICATION],
                components=[
                    ComponentFeed(role=ComponentRole.DYNAMIC_LINKER, monomer=asb, amount=asb_g, unit=FeedUnit.MASS_G, provenance=t1),
                    ComponentFeed(role=ComponentRole.CROSSLINKER, monomer=eco, amount=10.0, unit=FeedUnit.MASS_G, provenance=t1),
                ],
                branches=[
                    TreatmentBranch(
                        branch_id="pristine",
                        stimulus=StimulusType.NONE_PRISTINE,
                        cycle_index=0,
                        measurements=[
                            Measurement(kind=MeasurementKind.TG_DMA_C, value=tg_dma, unit="C", provenance=s322),
                            *extra_m,
                        ],
                    ),
                    *heal_branches,
                ],
            )
        )

    formulations.append(
        FormulationRecord(
            sample_id="1.0-DBP-ECO",
            material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
            dynamic_bonds=[DynamicBondType.NONE],
            components=[
                ComponentFeed(role=ComponentRole.CHAIN_EXTENDER, monomer=dbp, amount=7.44, unit=FeedUnit.MASS_G, provenance=t1),
                ComponentFeed(role=ComponentRole.CROSSLINKER, monomer=eco, amount=10.0, unit=FeedUnit.MASS_G, provenance=t1),
            ],
            branches=[],
            notes="Imine-free control crosslinker DBP; paper reports incomplete stress relaxation.",
        )
    )

    return PaperExtraction(
        paper_id="PMC11991231",
        doi="10.3390/polym17070897",
        title="Castor Oil-Based Epoxy Vitrimer Based on Dual Dynamic Network with Intrinsic Photothermal Self-Healing Capability",
        year=2025,
        journal="Polymers",
        license="CC-BY-4.0",
        evidence_tier="L1_text_table",
        has_si=False,
        paper_level_ood=False,
        formulations=formulations,
        annotator_notes=(
            "Table 1 gives exact gram feeds for all six formulations (note publisher typo in caption 'DBP-ASB' "
            "for 'DBP-ECO'). 1.0-DBP-ECO is the imine-free control lacking Schiff-base dynamic exchange."
        ),
    )
