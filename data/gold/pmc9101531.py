"""Audited Gold Annotation — PFB-003 / PMC9101531 (Polymers 2022, 14, 1673).

Primary source: Yi, P.; Chen, J.; Chang, J.; Wang, J.; Lei, Y.; Jing, R.; Liu, X.; Sun, A.;
Wei, L.; Li, Y. "Self-Healable, Strong, and Tough Polyurethane Elastomer Enabled by
Carbamate-Containing Chain Extenders Derived from Ethyl Carbonate."
Polymers (Basel) 2022 Apr 20; 14(9): 1673.
DOI: 10.3390/polym14091673 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; full R-value series in SI Tables S3-S12):
- Corrects earlier candidate-search tag: this paper uses multi-hydrogen-bond carbamate-containing
  chain extenders (`BDM` from EC + MXDA; `BDH` from EC + HMDA) rather than disulfides, paired
  with `HMDI` + `PTMEG (Mn=1000)`, plus an ethylene glycol control (`EG-1.7`).
- Main text reports exact molar stoichiometry for `BDM-2.0` (`PTMEG 20 mmol`, `HMDI 40 mmol`,
  `BDM 20 mmol`, r=1.000; note paper defines `R = [NCO]/[OH_PTMEG]`, NOT total r!), complete
  mechanical/toughness/DSC Tg/healing/lap-shear metrics for `BDM-1.7`, `BDH-1.7`, `EG-1.7`,
  `BDM-1.4`, `BDH-1.1`, `BDM-2.3`, and `BDH-2.0`.
- Internal paper typos logged for audit transparency:
  * Sec 3.2 wrote "The tensile strength of BDH-1.7 and BDH-1.7 elastomers was 20.55 and 37.07 MPa"
    (first BDH-1.7 is clearly a typo for BDM-1.7, confirmed by Abstract & Sec 4: 20.6 / 37.1 MPa).
  * Toughness of `BDM-1.7` is reported as 83.5 +/- 2.0 MJ/m^3 in Abstract/Conclusion vs
    85.5 +/- 2.0 MJ/m^3 in Sec 3.3 (83.5 retained as Abstract/Conclusion consensus).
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


def _tpu_components(ext_key: str, exact_bdm20: bool = False) -> list[ComponentFeed]:
    s23 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2-2.3", f"HMDI + PTMEG(1000) + {ext_key}; exact R-series feeds in SI Tables S3-S4")
    ext_map = {
        "BDM": ("BDM", "bis(2-hydroxyethyl) (1,3-phenylenebis(methylene))dicarbamate (BDM)", "O=C(NCc1cccc(CNC(=O)OCCO)c1)OCCO", True, 312.32),
        "BDH": ("BDH", "bis(2-hydroxyethyl) (methylenebis(cyclohexane-4,1-diyl))dicarbamate (BDH)", "O=C(NC1CCC(CC2CCC(NC(=O)OCCO)CC2)CC1)OCCO", True, 386.49),
        "EG": ("EG", "ethylene glycol (EG)", "OCCO", False, 62.07),
    }
    cid, raw_n, smi, custom, mw = ext_map[ext_key]
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="HMDI",
                raw_name_in_paper="4,4'-dicyclohexylmethane diisocyanate (HMDI)",
                smiles="O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1",
                functionality=2.0,
                provenance=s23,
            ),
            amount=40.0 if exact_bdm20 else None,
            unit=FeedUnit.MMOL if exact_bdm20 else None,
            provenance=s23,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG (Mn = 1000 g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=s23,
            ),
            amount=20.0 if exact_bdm20 else None,
            unit=FeedUnit.MMOL if exact_bdm20 else None,
            provenance=s23,
        ),
        ComponentFeed(
            role=ComponentRole.CHAIN_EXTENDER,
            monomer=MonomerSpec(
                canonical_id=cid,
                raw_name_in_paper=raw_n,
                smiles=smi,
                functionality=2.0,
                is_custom_synthesized=custom,
                molecular_weight_g_mol=mw,
                provenance=s23,
            ),
            amount=20.0 if exact_bdm20 else None,
            unit=FeedUnit.MMOL if exact_bdm20 else None,
            provenance=s23,
        ),
    ]


def build_gold() -> PaperExtraction:
    s32 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2", "Tensile tests at 100 mm/min (DIN 53504 Type S1)")
    s33 = _p(EvidenceModality.MAIN_TEXT, "Section 3.3", "DSC hard-segment Tg (BDM-1.7: 30.4 C, BDH-1.7: 29.8 C); healed 60 C 24 h")
    s34 = _p(EvidenceModality.MAIN_TEXT, "Section 3.4", "Steel lap-shear adhesion after 150 C 0.5 h (50 mm/min)")
    db = [DynamicBondType.HYDROGEN_BOND]

    bdm14 = FormulationRecord(
        sample_id="BDM-1.4",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDM"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.61, std_dev=0.01, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
                ],
                provenance=s32,
            )
        ],
    )

    bdm17 = FormulationRecord(
        sample_id="BDM-1.7",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDM"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=20.55, std_dev=1.3, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1667.0, std_dev=56.0, unit="%", strain_rate_mm_min=100.0, provenance=s32),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=83.5, std_dev=2.0, unit="MJ/m^3", strain_rate_mm_min=100.0, provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=30.4, unit="C", provenance=s33),
                    Measurement(kind=MeasurementKind.LAP_SHEAR_STRENGTH_MPA, value=4.59, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                ],
                provenance=s32,
            ),
            TreatmentBranch(
                branch_id="heal_60C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=100.0, unit="%", provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=100.0, unit="%", provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_TOUGHNESS_PCT, value=100.0, unit="%", provenance=s33),
                ],
                provenance=s33,
            ),
        ],
        notes="Lap-shear strength at 80 C 8 h = 1.37 MPa; at 150 C 0.5 h = 4.59 MPa (recorded).",
    )

    bdm20 = FormulationRecord(
        sample_id="BDM-2.0",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_tpu_components("BDM", exact_bdm20=True),
        branches=[],
        notes="Exemplar synthesis in Sec 2.3 (PTMEG 20, HMDI 40, BDM 20 mmol; r_total=1.000, R_PTMEG=2.0); mechanical data in SI Table S9.",
    )

    bdm23 = FormulationRecord(
        sample_id="BDM-2.3",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDM"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.LAP_SHEAR_STRENGTH_MPA, value=12.91, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                ],
                provenance=s34,
            )
        ],
        notes="Lap-shear at 150 C 0.5 h = 12.91 MPa (80 C 8 h = 5.70 MPa).",
    )

    bdh11 = FormulationRecord(
        sample_id="BDH-1.1",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDH"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.19, std_dev=0.03, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
                ],
                provenance=s32,
            )
        ],
    )

    bdh17 = FormulationRecord(
        sample_id="BDH-1.7",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDH"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=37.07, std_dev=1.7, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1128.0, std_dev=53.0, unit="%", strain_rate_mm_min=100.0, provenance=s32),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=118.8, std_dev=5.1, unit="MJ/m^3", strain_rate_mm_min=100.0, provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=29.8, unit="C", provenance=s33),
                    Measurement(kind=MeasurementKind.LAP_SHEAR_STRENGTH_MPA, value=4.82, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                ],
                provenance=s32,
            ),
            TreatmentBranch(
                branch_id="heal_60C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=95.0, unit="%", provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=95.0, unit="%", provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_TOUGHNESS_PCT, value=95.0, unit="%", provenance=s33),
                ],
                provenance=s33,
            ),
        ],
        notes="Lap-shear strength at 80 C 8 h = 2.29 MPa; at 150 C 0.5 h = 4.82 MPa (recorded).",
    )

    bdh20 = FormulationRecord(
        sample_id="BDH-2.0",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        components=_tpu_components("BDH"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.LAP_SHEAR_STRENGTH_MPA, value=11.32, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                ],
                provenance=s34,
            )
        ],
        notes="Lap-shear at 150 C 0.5 h = 11.32 MPa (80 C 8 h = 4.55 MPa).",
    )

    eg17 = FormulationRecord(
        sample_id="EG-1.7",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        components=_tpu_components("EG"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.13, std_dev=0.02, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
                ],
                provenance=s32,
            )
        ],
        notes="Commercial ethylene glycol control lacking carbamate-containing chain extender.",
    )

    return PaperExtraction(
        paper_id="PMC9101531",
        doi="10.3390/polym14091673",
        title="Self-Healable, Strong, and Tough Polyurethane Elastomer Enabled by Carbamate-Containing Chain Extenders Derived from Ethyl Carbonate",
        year=2022,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[bdm14, bdm17, bdm20, bdm23, bdh11, bdh17, bdh20, eg17],
        annotator_notes=(
            "8 main-text verified carbamate-H-bond TPU formulations (including custom extenders BDM "
            "and BDH plus EG-1.7 control). Full R-series feed & mechanical tables reside in SI "
            "Tables S3-S12. Note paper defines R = [NCO]/[OH_PTMEG] rather than total r(NCO/OH)."
        ),
    )
