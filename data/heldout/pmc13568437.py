"""Held-Out v0.5 Draft — PMC13568437 (Polymers 2026, 18(15), 2107).

DOI: 10.3390/polym18152107 | License: CC-BY-4.0 (verified from NCBI PMC XML).
Tests:
- Bio-based dynamic ester UV-curable polyurethane acrylate series (EOtB1P..EOtB3P).
- Five-sample stoichiometric Table 1 (mmol + R = nNCO/nOH = 1.3..4.0), Table 2 gel content,
  Table 3 T5%, Table 4 tensile strength/modulus/elongation (10 mm/min), Table 5 180 C 30 min
  scratch healing efficiency (peaking non-monotonically at EOtB2P = 94.4%).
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


def build_pmc13568437() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Formulation of the EOtBxP (mmol and R)")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Gel contents of UV-cured EOtBxP samples")
    t3 = _p(EvidenceModality.MAIN_TABLE, "Table 3", "Main thermal parameters (T5%)")
    t4 = _p(EvidenceModality.MAIN_TABLE, "Table 4", "Tensile and flexural properties (10 mm/min)")
    t5 = _p(EvidenceModality.MAIN_TABLE, "Table 5", "Scratch self-healing efficiency at 180 C for 30 min")
    s23 = _p(EvidenceModality.MAIN_TEXT, "Section 2.3", "HEA reactive diluent added to prepolymer")

    eso_tbaa = OligomerSpec(
        canonical_id="ESO_tBAA",
        raw_name_in_paper="ESO-tBAA (acetoacetylated epoxidized soybean oil polyol)",
        repeat_unit_psmiles="[*]OCC(COC(=O)CC(=O)C)O[*]",
        end_group="OH",
        provenance=t1,
    )
    ipdi = MonomerSpec(
        canonical_id="IPDI",
        raw_name_in_paper="IPDI",
        smiles="CC1(C)CC(CC(C)(CN=C=O)C1)N=C=O",
        functionality=2.0,
        molecular_weight_g_mol=222.28,
        provenance=t1,
    )
    ptmg = OligomerSpec(
        canonical_id="PTMG",
        raw_name_in_paper="PTMG",
        repeat_unit_psmiles="[*]CCCCO[*]",
        end_group="OH",
        functionality=2.0,
        provenance=t1,
    )
    hea = MonomerSpec(
        canonical_id="HEA",
        raw_name_in_paper="hydroxyethyl acrylate (HEA)",
        smiles="C=CC(=O)OCCO",
        functionality=2.0,
        molecular_weight_g_mol=116.12,
        provenance=s23,
    )

    rows = [
        # sid, eso_mmol, ipdi_mmol, ptmg_mmol, R, gel, gel_sd, t5, ts, ts_sd, mod, mod_sd, el, el_sd, rr
        ("EOtB1P", 1.0, 4.0, 3.0, 1.3, 66.4, 0.1, 247.9, 10.3, 0.1, 153.55, 2.7, 18.25, 0.8, 85.4),
        ("EOtB1.5P", 1.5, 4.0, 2.5, 1.6, 79.8, 0.5, 241.5, 13.1, 0.2, 176.1, 0.6, 17.01, 1.1, 92.0),
        ("EOtB2P", 2.0, 4.0, 2.0, 2.0, 78.4, 0.4, 253.5, 19.4, 0.6, 222.5, 1.3, 16.26, 2.1, 94.4),
        ("EOtB2.5P", 2.5, 4.0, 1.5, 2.7, 79.4, 0.1, 225.5, 25.9, 0.3, 294.8, 0.2, 9.26, 0.5, 87.6),
        ("EOtB3P", 3.0, 4.0, 1.0, 4.0, 80.8, 0.2, 254.5, 31.1, 0.1, 393.7, 0.4, 8.57, 1.3, 87.5),
    ]

    formulations = []
    for sid, eso, nco, oh, r_val, gel, gel_sd, t5_val, ts, ts_sd, mod, mod_sd, el, el_sd, rr in rows:
        formulations.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
                dynamic_bonds=[DynamicBondType.TRANSESTERIFICATION],
                reported_r_nco_oh=r_val,
                components=[
                    ComponentFeed(role=ComponentRole.DYNAMIC_LINKER, oligomer=eso_tbaa, amount=eso, unit=FeedUnit.MMOL, provenance=t1),
                    ComponentFeed(role=ComponentRole.ISOCYANATE, monomer=ipdi, amount=nco, unit=FeedUnit.MMOL, provenance=t1),
                    ComponentFeed(role=ComponentRole.OLIGOMER_SOFT_SEGMENT, oligomer=ptmg, amount=oh, unit=FeedUnit.MMOL, provenance=t1),
                    ComponentFeed(role=ComponentRole.OTHER_MONOMER, monomer=hea, provenance=s23),
                ],
                branches=[
                    TreatmentBranch(
                        branch_id="pristine",
                        stimulus=StimulusType.NONE_PRISTINE,
                        cycle_index=0,
                        measurements=[
                            Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=gel, std_dev=gel_sd, unit="%", provenance=t2),
                            Measurement(kind=MeasurementKind.TD_5PCT_C, value=t5_val, unit="C", provenance=t3),
                            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=ts, std_dev=ts_sd, unit="MPa", strain_rate_mm_min=10.0, provenance=t4),
                            Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=mod, std_dev=mod_sd, unit="MPa", strain_rate_mm_min=10.0, provenance=t4),
                            Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=el, std_dev=el_sd, unit="%", strain_rate_mm_min=10.0, provenance=t4),
                        ],
                    ),
                    TreatmentBranch(
                        branch_id="heal_180C_30min_c1",
                        stimulus=StimulusType.THERMAL,
                        temperature_C=180.0,
                        duration_h=0.5,
                        cycle_index=1,
                        treatment_notes="Optical scratch-width recovery Rr=(D1-D2)/D1 after 30 min at 180 C",
                        measurements=[
                            Measurement(kind=MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT, value=rr, unit="%", provenance=t5),
                        ],
                    ),
                ],
            )
        )

    return PaperExtraction(
        paper_id="PMC13568437",
        doi="10.3390/polym18152107",
        title="Preparation and Properties of Dynamic Covalent-Based Epoxidized Soybean Oil-Derived UV-Curable Resin",
        year=2026,
        journal="Polymers",
        license="CC-BY-4.0",
        evidence_tier="L1_text_table",
        has_si=False,
        paper_level_ood=False,
        formulations=formulations,
        annotator_notes=(
            "Table 1 defines R = n(NCO)/n(OH_PTMG) where ESO-tBAA is listed as COO (mmol) and IPDI/PTMG as NCO/OH (mmol); "
            "PTMG molecular weight is not stated in text. Table 5 reports scratch-width healing efficiency Rr."
        ),
    )
