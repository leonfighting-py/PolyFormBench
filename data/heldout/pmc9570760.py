"""Held-Out v0.5 Draft — PMC9570760 (Polymers 2022, 14(17), 3613).

DOI: 10.3390/polym14173613 | License: CC-BY-4.0 (verified from NCBI PMC XML).
Tests:
- Dual dynamic covalent chemistry: disulfide + imine (cystine-vanillin Schiff base).
- Polymer acronym collision: paper uses "HMDI" for hexamethylene diisocyanate (HDI),
  NOT dicyclohexylmethane 4,4'-diisocyanate (H12MDI).
- Neat dynamic PU ("Healable PU") vs non-dynamic reference ("Control PU") across
  pristine (Table 2, 4, 5), 1 N scratch healed (Table 3, 90 C 30 min), 2 N scratch
  healed (Table 3, 90 C 30 min), and 2 N scratch 3 h healed (Section 3.2).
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


def build_pmc9570760() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Composition of bio-based healable and control 2K PU coatings (g)")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Initial tensile strength and elongation")
    t3 = _p(EvidenceModality.MAIN_TABLE, "Table 3", "Tensile strength and healing efficiency after 90 C 30 min")
    t4 = _p(EvidenceModality.MAIN_TABLE, "Table 4", "T5% thermal decomposition temperature")
    t5 = _p(EvidenceModality.MAIN_TABLE, "Table 5", "DSC Tg of healable and control PU")

    priplast = OligomerSpec(
        canonical_id="Priplast_3172",
        raw_name_in_paper="Priplast 3172",
        repeat_unit_psmiles="[*]OC(=O)CCCCCCCCC(=O)O[*]",
        end_group="OH",
        functionality=2.0,
        provenance=t1,
    )
    sb = MonomerSpec(
        canonical_id="Cystine_Vanillin_SB",
        raw_name_in_paper="Schiff Base (cystine-vanillin)",
        smiles="COc1cc(/C=N/C(CSSCC(/N=C/c2ccc(O)c(OC)c2)C(=O)O)C(=O)O)ccc1O",
        functionality=4.0,
        molecular_weight_g_mol=508.57,
        provenance=t1,
    )
    hdi = MonomerSpec(
        canonical_id="HDI",
        raw_name_in_paper="hexamethylene diisocyanate (HMDI)",
        smiles="O=C=NCCCCCCN=C=O",
        functionality=2.0,
        molecular_weight_g_mol=168.19,
        provenance=t1,
    )

    healable = FormulationRecord(
        sample_id="Healable PU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.DISULFIDE, DynamicBondType.IMINE_SCHIFF_BASE],
        reported_r_nco_oh=1.0,
        components=[
            ComponentFeed(role=ComponentRole.OLIGOMER_SOFT_SEGMENT, oligomer=priplast, amount=28.0, unit=FeedUnit.MASS_G, provenance=t1),
            ComponentFeed(role=ComponentRole.DYNAMIC_LINKER, monomer=sb, amount=6.0, unit=FeedUnit.MASS_G, provenance=t1),
            ComponentFeed(role=ComponentRole.ISOCYANATE, monomer=hdi, amount=5.5, unit=FeedUnit.MASS_G, provenance=t1),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.11, std_dev=0.58, unit="MPa", strain_rate_mm_min=100.0, provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=384.3, std_dev=34.0, unit="%", strain_rate_mm_min=100.0, provenance=t2),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=292.35, unit="C", provenance=t4),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-54.6, unit="C", provenance=t5),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-50.3, unit="C", provenance=_p(EvidenceModality.MAIN_TEXT, "Section 3.3", "DMA Tg onset of E' drop = -50.3 C")),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_90C_30min_1N_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=90.0,
                duration_h=0.5,
                cycle_index=1,
                treatment_notes="1 N diamond-scribe scratch healed 30 min at 90 C (1% RH); comparable across Healable PU and Control PU",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.89, std_dev=0.01, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=81.0, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_90C_3h_2N_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=90.0,
                duration_h=3.0,
                cycle_index=1,
                treatment_notes="2 N scratch healed 3 h at 90 C",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=80.0, unit="%", strain_rate_mm_min=100.0, provenance=_p(EvidenceModality.MAIN_TEXT, "Section 3.2", "after 3 h of healing amounted to 80%")),
                ],
            ),
        ],
    )

    control = FormulationRecord(
        sample_id="Control PU",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.NONE],
        reported_r_nco_oh=1.0,
        components=[
            ComponentFeed(role=ComponentRole.OLIGOMER_SOFT_SEGMENT, oligomer=priplast, amount=28.0, unit=FeedUnit.MASS_G, provenance=t1),
            ComponentFeed(role=ComponentRole.ISOCYANATE, monomer=hdi, amount=1.69, unit=FeedUnit.MASS_G, provenance=t1),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.46, std_dev=0.10, unit="MPa", strain_rate_mm_min=100.0, provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=12.0, std_dev=1.3, unit="%", strain_rate_mm_min=100.0, provenance=t2),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=327.81, unit="C", provenance=t4),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-57.5, unit="C", provenance=t5),
                ],
            ),
            TreatmentBranch(
                branch_id="heal_90C_30min_1N_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=90.0,
                duration_h=0.5,
                cycle_index=1,
                treatment_notes="1 N diamond-scribe scratch healed 30 min at 90 C (2 N did not heal)",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.20, std_dev=0.05, unit="MPa", strain_rate_mm_min=100.0, provenance=t3),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=44.0, unit="%", strain_rate_mm_min=100.0, provenance=t3),
                ],
            ),
        ],
    )

    return PaperExtraction(
        paper_id="PMC9570760",
        doi="10.3390/polym14173613",
        title="Bio-Based Healable 2K PU Textile Coating for Durable Applications",
        year=2022,
        journal="Polymers",
        license="CC-BY-4.0",
        evidence_tier="L1_text_table",
        has_si=False,
        paper_level_ood=False,
        formulations=[healable, control],
        annotator_notes=(
            "Paper abbreviates hexamethylene diisocyanate as 'HMDI' (canonical HDI, not H12MDI). "
            "Table 3 reports both 1 N and 2 N scratch loads under identical (90 C, 30 min, cycle 1) "
            "conditions; the 1 N branch (comparable across Healable PU 0.89 MPa / 81% and Control PU "
            "0.20 MPa / 44%) is retained so branch keys remain unique under v0.4.2 scoring, while "
            "Healable PU 2 N (0.83 MPa / 75% at 30 min; 80% at 3 h) is noted for schema-level damage-load extension."
        ),
    )
