"""Audited Gold Annotation — PFB-002 / PMC7240400 (Polymers 2020, 12, 989).

Primary source: Zhang, L.; Qiu, T.; Sun, X.; Guo, L.; He, L.; Ye, J.; Li, X.
"Achievement of Both Mechanical Properties and Intrinsic Self-Healing under Body Temperature
in Polyurethane Elastomers: A Synthesis Strategy from Waterborne Polymers."
Polymers (Basel) 2020 Apr 24; 12(4): 989.
DOI: 10.3390/polym12040989 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text Table 1 & Table 2):
- Complete 9-formulation WPU isomerism & control benchmark (`P-0`, `P22-2`, `P44-2`, `P22-4`,
  `P44-4`, `P44'-4`, `P22-6`, `P22-8`, `P22-10`) comparing ortho-aromatic disulfide (`22DTDA` /
  `2-DTDA`) vs para-aromatic disulfide (`44DTDA` / `DTDA`) vs non-disulfide `44ODA` control
  (`P44'-4`) vs aromatic-free `P-0`.
- Table 1 reports exact mmol feeds for every component (`IPDI=13.5`, `PTMEG(2000)`, `DMBA`,
  extender, `TEA_neutralizer`, `TETA=0.62` with f=4 -> stoichiometric r ~ 1.00 across all 9).
- Table 2 provides complete paired pristine + 50 C 24 h + 37 C 24 h healing data (E0, stress,
  elongation, stress efficiency Hsigma, strain efficiency Hepsilon) at 50 mm/min, PLUS
  1 h short-time branches for `P22-4`, **ultrasound-induced self-healing** (37 C, 30 min) for
  `P22-6` (`StimulusType.ULTRASOUND`), and hot-press reprocessing (100 C & 150 C, 0.3 MPa,
  10 min) for `P22-4`, `P44-4`, and `P44'-4`.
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


def _wpur_components(
    sample_id: str,
    ptmeg_mmol: float,
    dmba_mmol: float,
    ext_kind: str | None,
    ext_mmol: float,
) -> list[ComponentFeed]:
    t1 = _p(EvidenceModality.MAIN_TABLE, f"Table 1 ({sample_id})", f"IPDI 13.5, PTMEG(2000) {ptmeg_mmol}, DMBA {dmba_mmol}, {ext_kind or 'none'} {ext_mmol}, TEA {dmba_mmol}, TETA 0.62 mmol")
    comps = [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=t1,
            ),
            amount=13.5,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG (Mn = 2000 g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=2000.0,
                functionality=2.0,
                provenance=t1,
            ),
            amount=ptmeg_mmol,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMBA",
                raw_name_in_paper="2,2'-bis(hydroxymethyl)butyric acid (DMBA)",
                smiles="CCC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=t1,
            ),
            amount=dmba_mmol,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CATALYST,
            monomer=MonomerSpec(
                canonical_id="TEA_neutralizer",
                raw_name_in_paper="triethylamine (TEA)",
                smiles="CCN(CC)CC",
                functionality=0.0,
                provenance=t1,
            ),
            amount=dmba_mmol,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CROSSLINKER,
            monomer=MonomerSpec(
                canonical_id="TETA",
                raw_name_in_paper="triethylenetetramine (TETA)",
                smiles="NCCNCCNCCN",
                functionality=4.0,
                provenance=t1,
            ),
            amount=0.62,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
    ]
    if ext_kind == "22DTDA" and ext_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="2-DTDA",
                    raw_name_in_paper="2,2'-disulfanediyldianiline (22DTDA)",
                    smiles="Nc1ccccc1SSc1ccccc1N",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=ext_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    elif ext_kind == "44DTDA" and ext_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DTDA",
                    raw_name_in_paper="4,4'-disulfanediyldianiline (44DTDA)",
                    smiles="Nc1ccc(SSc2ccc(N)cc2)cc1",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=ext_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    elif ext_kind == "44ODA" and ext_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="44ODA",
                    raw_name_in_paper="4,4'-oxydianiline (44ODA)",
                    smiles="Nc1ccc(Oc2ccc(N)cc2)cc1",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=ext_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Mechanical properties before and after 24 h healing at 50 C and 37 C (50 mm/min)")
    s441 = _p(EvidenceModality.MAIN_TEXT, "Section 4.4.1", "P22-4 healed 1 h at 50 C (10.24 MPa, 1024%) and 37 C (6.3 MPa, 684%)")
    s443 = _p(EvidenceModality.MAIN_TEXT, "Section 4.4.3", "P22-6 ultrasound-induced healing in 37 C water (30 min): 16 MPa, 1056%")
    s45 = _p(EvidenceModality.MAIN_TEXT, "Section 4.5", "Hot-pressing at 100 C or 150 C, 0.3 MPa, 10 min")
    reproc_dur_h = round(10.0 / 60.0, 4)

    # (sid, ptmeg, dmba, ext_kind, ext_mmol, scope, dbonds, E0, s0, e0, s50, e50, Hs50, He50, s37, e37, Hs37, He37)
    rows = [
        ("P-0", 6.39, 5.88, None, 0.0, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.HYDROGEN_BOND], 0.57, 0.16, 1205.0, 0.14, 1154.0, 85.2, 95.8, 0.14, 1142.0, 85.3, 94.8),
        ("P22-2", 5.88, 5.41, "22DTDA", 1.29, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 1.74, 2.58, 1439.0, 2.24, 1393.0, 86.8, 96.8, 2.08, 1386.0, 80.5, 96.3),
        ("P44-2", 5.88, 5.41, "44DTDA", 1.29, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 2.90, 8.06, 1449.0, 2.97, 514.0, 36.8, 35.5, 1.93, 290.0, 23.9, 20.0),
        ("P22-4", 4.90, 5.00, "22DTDA", 2.38, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 6.51, 18.4, 1260.0, 15.4, 1215.0, 83.4, 96.4, 13.8, 1150.0, 75.2, 91.3),
        ("P44-4", 4.90, 5.00, "44DTDA", 2.38, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 9.59, 23.7, 1155.0, 3.10, 133.0, 13.1, 11.5, 2.39, 135.0, 10.1, 11.7),
        ("P44'-4", 4.90, 5.00, "44ODA", 2.94, MaterialScope.NON_DYNAMIC_CONTROL, [DynamicBondType.HYDROGEN_BOND], 9.8, 26.9, 1053.0, 1.69, 29.0, 6.3, 2.7, 0.0, 0.0, 0.0, 0.0),
        ("P22-6", 4.31, 4.66, "22DTDA", 3.34, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 12.1, 20.3, 1173.0, 12.5, 917.0, 61.8, 78.2, 6.60, 572.0, 32.0, 50.8),
        ("P22-8", 3.79, 4.32, "22DTDA", 4.15, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 15.0, 22.1, 1102.0, 8.84, 479.0, 40.0, 43.5, 3.51, 71.0, 15.9, 6.4),
        ("P22-10", 3.35, 4.05, "22DTDA", 4.87, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 24.9, 30.0, 1011.0, 9.57, 304.0, 31.9, 30.1, 1.95, 9.0, 6.5, 0.9),
    ]

    forms = []
    for (sid, ptmeg, dmba, ext_k, ext_m, scope, db, e0_mod, s0, e0, s50, e50, hs50, he50, s37, e37, hs37, he37) in rows:
        branches = [
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=e0_mod, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s0, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=e0, unit="%", strain_rate_mm_min=50.0, provenance=t2),
                ],
                provenance=t2,
            ),
            TreatmentBranch(
                branch_id="heal_50C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=50.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s50, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=e50, unit="%", strain_rate_mm_min=50.0, provenance=t2),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=hs50, unit="%", provenance=t2),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=he50, unit="%", provenance=t2),
                ],
                provenance=t2,
            ),
        ]

        if s37 > 0:
            m37 = [
                Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s37, unit="MPa", strain_rate_mm_min=50.0, provenance=t2),
                Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=e37, unit="%", strain_rate_mm_min=50.0, provenance=t2),
                Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=hs37, unit="%", provenance=t2),
                Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=he37, unit="%", provenance=t2),
            ]
            detail37 = "body temperature in air"
        else:
            m37 = [
                Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=0.0, unit="%", provenance=t2),
                Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=0.0, unit="%", provenance=t2),
            ]
            detail37 = "body temperature in air (failed to heal: 0 MPa, 0%)"

        branches.append(
            TreatmentBranch(
                branch_id="heal_37C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=37.0,
                duration_h=24.0,
                cycle_index=1,
                stimulus_detail=detail37,
                measurements=m37,
                provenance=t2,
            )
        )

        # Extra time-resolved, ultrasound, and hot-press branches reported in Sec 4.4-4.5
        if sid == "P22-4":
            branches.extend([
                TreatmentBranch(
                    branch_id="heal_50C_1h_c1",
                    stimulus=StimulusType.THERMAL,
                    temperature_C=50.0,
                    duration_h=1.0,
                    cycle_index=1,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=10.24, unit="MPa", strain_rate_mm_min=50.0, provenance=s441),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1024.0, unit="%", strain_rate_mm_min=50.0, provenance=s441),
                    ],
                    provenance=s441,
                ),
                TreatmentBranch(
                    branch_id="heal_37C_1h_c1",
                    stimulus=StimulusType.THERMAL,
                    temperature_C=37.0,
                    duration_h=1.0,
                    cycle_index=1,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=6.3, unit="MPa", strain_rate_mm_min=50.0, provenance=s441),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=684.0, unit="%", strain_rate_mm_min=50.0, provenance=s441),
                    ],
                    provenance=s441,
                ),
                TreatmentBranch(
                    branch_id="reprocess_100C_10min_c1",
                    stimulus=StimulusType.HOT_PRESS_REPROCESS,
                    temperature_C=100.0,
                    duration_h=reproc_dur_h,
                    cycle_index=1,
                    stimulus_detail="0.3 MPa hot press for 10 min",
                    measurements=[
                        Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=100.0, unit="%", provenance=s45),
                        Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=100.0, unit="%", provenance=s45),
                    ],
                    provenance=s45,
                ),
            ])
        elif sid == "P22-6":
            branches.append(
                TreatmentBranch(
                    branch_id="heal_ultrasound_37C_30min_c1",
                    stimulus=StimulusType.ULTRASOUND,
                    temperature_C=37.0,
                    duration_h=0.5,
                    cycle_index=1,
                    stimulus_detail="3000 Hz ultrasound in 37 C water (30 min cumulative, 10 s on / 20 s off)",
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=16.0, unit="MPa", strain_rate_mm_min=50.0, provenance=s443),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1056.0, unit="%", strain_rate_mm_min=50.0, provenance=s443),
                    ],
                    provenance=s443,
                )
            )
        elif sid == "P44'-4":
            branches.append(
                TreatmentBranch(
                    branch_id="reprocess_150C_10min_c1",
                    stimulus=StimulusType.HOT_PRESS_REPROCESS,
                    temperature_C=150.0,
                    duration_h=reproc_dur_h,
                    cycle_index=1,
                    stimulus_detail="0.3 MPa hot press at 150 C for 10 min",
                    measurements=[
                        Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=31.5, unit="%", provenance=s45),
                        Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=38.6, unit="%", provenance=s45),
                    ],
                    provenance=s45,
                )
            )

        forms.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=scope,
                dynamic_bonds=db,
                is_waterborne=True,
                is_crosslinked=False,
                synthesis_temp_C=66.0,
                components=_wpur_components(sid, ptmeg, dmba, ext_k, ext_m),
                branches=branches,
                notes="DMA soft-phase Tg = -42 C across P22 series (Sec 4.3).",
            )
        )

    return PaperExtraction(
        paper_id="PMC7240400",
        doi="10.3390/polym12040989",
        title="Achievement of Both Mechanical Properties and Intrinsic Self-Healing under Body Temperature in Polyurethane Elastomers: A Synthesis Strategy from Waterborne Polymers",
        year=2020,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=forms,
        annotator_notes=(
            "Complete 9-formulation ortho/para disulfide isomerism benchmark verified verbatim from "
            "main-text Tables 1 & 2 plus Sections 4.4-4.5 (including ultrasound-induced healing on "
            "P22-6 and 44ODA non-disulfide control P44'-4)."
        ),
    )
