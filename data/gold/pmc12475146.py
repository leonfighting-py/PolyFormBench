"""Audited Gold Annotation — PFB-017 / PMC12475146 (Scientific Reports 2025, 15, 33255).

Primary source: Banan, A. R.; Keshavarz, S. M. "Biobased self healing waterborne
polyurethane with vanillin derived dynamic Imine bonds for enhanced mechanical strength
and performance." Sci. Rep. 2025, 15, 33255.
DOI: 10.1038/s41598-025-18911-0 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC full text):
- Exhaustive Taguchi DoE series from Table 2: 11 distinct formulations (Tests 1-9 screening,
  Test 10* = optimal WPU-VAN-OH, Test 11* = non-dynamic control WPU with VAN-OH = 0.0 g).
- Custom dynamic monomer VAN-OH synthesized from 2 equiv Vanillin + 1 equiv Ethylenediamine
  (bis-Schiff base diol, SMILES COc1cc(/C=N/CCN=C/c2ccc(O)c(OC)c2)ccc1O, f=2 phenolic OH).
- Internal paper typo noted transparently: Materials says triethylamine (TEA), whereas
  Synthesis paragraph writes triethanolamine (TEA) as neutralizer for DMPA.
- Quantitative mechanical healing reported for WPU-VAN-OH (80 C, 30 min = 0.5 h: pristine
  12.8 MPa -> healed 9.97 MPa, reported ~78.5%, exact 9.97/12.8 = 77.89%). Control WPU
  showed no discernible scratch healing after 30 min at 80 C.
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
    OligomerSpec,
    PaperExtraction,
    Provenance,
    StimulusType,
    TreatmentBranch,
)


def _p(mod: EvidenceModality, loc: str, quote: str | None = None) -> Provenance:
    return Provenance(document="main", modality=mod, location=loc, quote_or_note=quote)


def _make_feeds(dmpa_g: float, van_oh_g: float, ipdi_g: float, pthf_g: float) -> list[ComponentFeed]:
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Formulation screening using Taguchi design (all amounts in g)")
    feeds = [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=t2,
            ),
            amount=ipdi_g,
            unit=FeedUnit.MASS_G,
            provenance=t2,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTHF (Mn = 1000 g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=_p(EvidenceModality.MAIN_TEXT, "Experimental - Materials", "Polytetrahydrofuran (PTHF, Mn = 1000 g/mol)"),
            ),
            amount=pthf_g,
            unit=FeedUnit.MASS_G,
            provenance=t2,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMPA",
                raw_name_in_paper="DMPA",
                smiles="CC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=t2,
            ),
            amount=dmpa_g,
            unit=FeedUnit.MASS_G,
            provenance=t2,
        ),
    ]
    if van_oh_g > 0.0:
        feeds.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="VAN-OH",
                    raw_name_in_paper="Vanillin diol (VAN-OH)",
                    smiles="COc1cc(/C=N/CCN=C/c2ccc(O)c(OC)c2)ccc1O",
                    functionality=2.0,
                    is_custom_synthesized=True,
                    molecular_weight_g_mol=328.36,
                    provenance=_p(
                        EvidenceModality.MAIN_TEXT,
                        "Experimental - Synthesis of VAN-OH & Fig. 1",
                        "5 g (32 mmol) vanillin + 1 g (16 mmol) ethylenediamine -> bis-Schiff base diol VAN-OH",
                    ),
                ),
                amount=van_oh_g,
                unit=FeedUnit.MASS_G,
                provenance=t2,
            )
        )
    return feeds


def build_gold() -> PaperExtraction:
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Formulation screening using Taguchi design (50 mm/min, ASTM D638)")
    sec_mech = _p(EvidenceModality.MAIN_TEXT, "Results - Characterization of polyurethane films", "WPU eps_b ~ 85.1%, sigma_b ~ 4.3 MPa; WPU-VAN-OH eps_b ~ 60.9%, sigma_b ~ 12.8 MPa")
    sec_heal = _p(EvidenceModality.MAIN_TEXT, "Results - Self-healing & SI Fig S4", "Healed at 80 C for 30 min: 12.8 MPa -> 9.97 MPa (~78.5%)")

    # (sample_id, dmpa_g, van_oh_g, ipdi_g, pthf_g, stress_mpa)
    doe_rows = [
        ("Test_1", 0.5, 0.5, 3.0, 7.0, 5.1),
        ("Test_2", 0.5, 1.2, 6.0, 15.0, 11.8),
        ("Test_3", 0.5, 2.4, 9.0, 30.0, 5.2),
        ("Test_4", 1.0, 0.5, 6.0, 30.0, 9.3),
        ("Test_5", 1.0, 1.2, 9.0, 7.0, 9.9),
        ("Test_6", 1.0, 2.4, 3.0, 15.0, 10.8),
        ("Test_7", 1.5, 0.5, 9.0, 15.0, 6.1),
        ("Test_8", 1.5, 1.2, 3.0, 30.0, 11.5),
        ("Test_9", 1.5, 2.4, 6.0, 7.0, 6.3),
    ]

    formulations = []
    for sid, dmpa, van, ipdi, pthf, stress in doe_rows:
        formulations.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
                dynamic_bonds=[DynamicBondType.IMINE_SCHIFF_BASE, DynamicBondType.HYDROGEN_BOND],
                is_waterborne=True,
                synthesis_temp_C=80.0,
                components=_make_feeds(dmpa, van, ipdi, pthf),
                branches=[
                    TreatmentBranch(
                        branch_id="pristine",
                        stimulus=StimulusType.NONE_PRISTINE,
                        cycle_index=0,
                        measurements=[
                            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=stress, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                        ],
                        provenance=t2,
                    )
                ],
            )
        )

    # Test 10*: Optimal WPU-VAN-OH
    formulations.append(
        FormulationRecord(
            sample_id="WPU-VAN-OH",
            material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
            dynamic_bonds=[DynamicBondType.IMINE_SCHIFF_BASE, DynamicBondType.HYDROGEN_BOND],
            is_waterborne=True,
            synthesis_temp_C=80.0,
            components=_make_feeds(1.0, 1.2, 6.0, 15.0),
            branches=[
                TreatmentBranch(
                    branch_id="pristine",
                    stimulus=StimulusType.NONE_PRISTINE,
                    cycle_index=0,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=12.8, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=60.9, unit="%", strain_rate_mm_min=50.0, provenance=sec_mech),
                    ],
                    provenance=t2,
                ),
                TreatmentBranch(
                    branch_id="heal_80C_30min_c1",
                    stimulus=StimulusType.THERMAL,
                    temperature_C=80.0,
                    duration_h=0.5,
                    cycle_index=1,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=9.97, unit="MPa", strain_rate_mm_min=50.0, provenance=sec_heal),
                        Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=78.5, unit="%", provenance=sec_heal),
                    ],
                    provenance=sec_heal,
                ),
            ],
            notes="Taguchi Table 2 Test 10* (optimal formulation).",
        )
    )

    # Test 11*: Non-dynamic control WPU (VAN-OH = 0.0 g)
    formulations.append(
        FormulationRecord(
            sample_id="WPU",
            material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
            dynamic_bonds=[DynamicBondType.NONE],
            is_waterborne=True,
            synthesis_temp_C=80.0,
            components=_make_feeds(1.0, 0.0, 6.0, 15.0),
            branches=[
                TreatmentBranch(
                    branch_id="pristine",
                    stimulus=StimulusType.NONE_PRISTINE,
                    cycle_index=0,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=4.3, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=85.1, unit="%", strain_rate_mm_min=50.0, provenance=sec_mech),
                    ],
                    provenance=t2,
                ),
            ],
            notes="Taguchi Table 2 Test 11* (non-dynamic control, VAN-OH = 0 g; no scratch healing at 80 C 30 min).",
        )
    )

    return PaperExtraction(
        paper_id="PMC12475146",
        doi="10.1038/s41598-025-18911-0",
        title="Biobased self healing waterborne polyurethane with vanillin derived dynamic Imine bonds for enhanced mechanical strength and performance",
        year=2025,
        journal="Scientific Reports",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=formulations,
        annotator_notes=(
            "Exhaustively includes all 11 Taguchi DoE samples (Tests 1-9 + WPU-VAN-OH + non-dynamic WPU control). "
            "Notice paper is also secondary-cited in Review Trap PMC13763815 Table 1 [96]."
        ),
    )
