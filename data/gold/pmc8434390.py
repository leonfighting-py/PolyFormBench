"""Audited Gold Annotation — PFB-001 / PMC8434390 (Polymers 2021, 13, 2936).

Primary source: Ye, G.; Jiang, T. "Preparation and Properties of Self-Healing Waterborne
Polyurethane Based on Dynamic Disulfide Bond." Polymers 2021, 13(17), 2936.
DOI: 10.3390/polym13172936 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC full text):
- Internal paper inconsistency preserved transparently: Section 2.1 Materials and Table 1
  specify Hexamethylene diisocyanate (HDI, 3.5 mol ratio), whereas Section 2.2 prose and
  Section 4 Conclusions mention IPDI. Table 1 stoichiometry (HDI=3.5, PTMG+DMPA+HEDS=2.50
  => r = 3.5/2.5 = 1.40) matches Section 2.2 explicitly stating r(NCO/OH)=1.4. Annotated
  using Table 1 (HDI) with explicit note.
- TEA in Section 2.1/Table 1 is Triethylamine (neutralizer for DMPA -COOH, f=0), NOT
  triethanolamine crosslinker.
- WPU2 hot-press reprocessing (130 C, 20 min) yields 3.39 MPa > pristine 2.85 MPa (explicitly
  discussed in Section 3.6 & Conclusions).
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


def _common_components(ptmg_mol: float, heds_mol: float) -> list[ComponentFeed]:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Molar ratio formulations of different WPU samples")
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="HDI",
                raw_name_in_paper="HDI",
                smiles="O=C=NCCCCCCN=C=O",
                functionality=2.0,
                provenance=t1,
            ),
            amount=3.5,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMG (Mn = 1000)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.1", "Poly-tetrahydrofuran (PTMG, Mn = 1000)"),
            ),
            amount=ptmg_mol,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMPA",
                raw_name_in_paper="DMPA",
                smiles="CC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=t1,
            ),
            amount=0.85,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="HEDS",
                raw_name_in_paper="HEDS",
                smiles="OCCSSCCO",
                functionality=2.0,
                provenance=t1,
            ),
            amount=heds_mol,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CATALYST,  # Neutralizer (triethylamine, f=0)
            monomer=MonomerSpec(
                canonical_id="TEA_neutralizer",
                raw_name_in_paper="TEA (Triethylamine)",
                smiles="CCN(CC)CC",
                functionality=0.0,
                provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.1", "Triethylamine (TEA) neutralizes -COOH in DMPA"),
            ),
            amount=0.85,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
    ]


def build_gold() -> PaperExtraction:
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Particular thermal degradation dates of different WPU samples")
    t3 = _p(EvidenceModality.MAIN_TABLE, "Table 3", "Details of Tensile Results and the Healing Efficiency (100 mm/min)")

    wpu1 = FormulationRecord(
        sample_id="WPU1",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.4,
        is_waterborne=True,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_common_components(ptmg_mol=0.55, heds_mol=1.10),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=13.75, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=820.01, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=256.0, unit="C", provenance=t2),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_2h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=2.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=3.85, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=71.67, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=28.00, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_4h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=4.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=3.99, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=151.12, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=29.02, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_25C_24h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=3.26, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=23.9, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=23.70, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
        ],
    )

    wpu2 = FormulationRecord(
        sample_id="WPU2",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.4,
        is_waterborne=True,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_common_components(ptmg_mol=0.83, heds_mol=0.83),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.85, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1427.78, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=264.0, unit="C", provenance=t2),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_2h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=2.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.43, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1213.34, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=85.26, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_4h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=4.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.74, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1365.01, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=96.14, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_25C_24h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.40, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1235.01, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=84.21, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="reprocess_130C_20min_c1",
                stimulus=StimulusType.HOT_PRESS_REPROCESS,
                temperature_C=130.0,
                duration_h=0.333,
                cycle_index=1,
                stimulus_detail="Flat vulcanizing machine hot press 130 C for 20 min",
                measurements=[
                    Measurement(
                        kind=MeasurementKind.TENSILE_STRENGTH_MPA,
                        value=3.39,
                        unit="MPa",
                        strain_rate_mm_min=100.0,
                        provenance=_p(
                            EvidenceModality.MAIN_TEXT,
                            "Section 3.6 & Section 4",
                            "hot pressed at 130 C for 20 min; tensile strength of reprocessed WPU2 film was 3.39 MPa",
                        ),
                    ),
                ],
                provenance=_p(EvidenceModality.MAIN_TEXT, "Section 3.6 & Section 4"),
            ),
        ],
    )

    wpu3 = FormulationRecord(
        sample_id="WPU3",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.4,
        is_waterborne=True,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_common_components(ptmg_mol=1.10, heds_mol=0.55),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.84, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=2053.08, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=270.0, unit="C", provenance=t2),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_2h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=2.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.64, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1719.64, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=89.13, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_70C_4h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=4.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.79, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1880.01, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=97.28, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
            TreatmentBranch(
                branch_id="heal_25C_24h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.58, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1671.88, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=85.86, unit="%", provenance=t3),
                ],
                provenance=t3,
            ),
        ],
    )

    return PaperExtraction(
        paper_id="PMC8434390",
        doi="10.3390/polym13172936",
        title="Preparation and Properties of Self-Healing Waterborne Polyurethane Based on Dynamic Disulfide Bond",
        year=2021,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=False,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=[wpu1, wpu2, wpu3],
        annotator_notes=(
            "Paper contains an internal typo: Materials (Sec 2.1) & Table 1 specify HDI, whereas "
            "Sec 2.2 prose & Sec 4 mention IPDI. Table 1 (HDI) used as primary formulation source. "
            "TEA is Triethylamine neutralizer (not triethanolamine). WPU2 reprocessed strength (3.39 MPa) "
            "exceeds pristine (2.85 MPa) and triggers V07_REPROCESSED_EXCEEDS_PRISTINE warning as expected."
        ),
    )
