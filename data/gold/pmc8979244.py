"""Audited Gold Annotation — PFB-026 / PMC8979244 (RSC Advances 2022, 12, 2712-2720).

Primary source: Xu, K.; Chen, G.; Zhao, M.; He, W.; Hu, Q.; Pu, Y.
"Transparent, self-recoverable, highly tough, puncture and tear resistant polyurethane
supramolecular elastomer with fast self-healing capacity via 'hard-soft' hard domain design."
RSC Adv. 2022 Jan 20; 12(5): 2712-2720.
DOI: 10.1039/d1ra07083e | License: CC BY 3.0.

Audit notes (verified verbatim against PMC main text):
- Complete 6-sample molar feed table in Table 1 (`PU-HM5-HP5` through `PU-HM0-HP10`):
  HMDI = 40 mmol, PTMEG (Mn=1000) = 20 mmol, custom quadruple H-bond monomer `HMIC`
  (0-10 mmol) + custom hindered-phenol side-chain diol `GL` (10-20 mmol) keeping exact
  stoichiometry r(NCO/(OH+NH2)) = 1.000 across all 6 elastomers.
- Custom-synthesized monomer SMILES cross-checked against Experimental section gravimetry:
  * `HMIC` = 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (`Cc1nc(N)[nH]c(=O)c1CCO`, RDKit
    MW = 169.18 g/mol vs paper's 1.352 g / 8 mmol = 169.0 g/mol).
  * `GL` = 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-
    methylphenyl)propanoate (`Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O`, RDKit
    MW = 428.59 g/mol vs paper's 5.139 g / 12 mmol = 428.25 g/mol).
- Healing efficiency explicitly defined as ratio of healed to virgin tensile strength
  (`HEALING_EFF_STRESS_PCT`).
- Note: A surface-coated MWCNTs-UPy flexible sensor demo on `PU-HM4-HP6` is described in
  Fig 5 (device prototype, not a bulk formulation variant).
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


def _hm_hp_components(hmic_mmol: float, gl_mmol: float, label: str) -> list[ComponentFeed]:
    t1 = _p(EvidenceModality.MAIN_TABLE, f"Table 1 ({label})", f"PTMEG(1000) 20, HMDI 40, HMIC {hmic_mmol}, GL {gl_mmol} mmol")
    exp = _p(EvidenceModality.MAIN_TEXT, "Experimental - Synthesis of PU elastomers", "HMIC (MW 169.18) and GL (MW 428.59) custom synthesized")
    comps = [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="HMDI",
                raw_name_in_paper="4,4'-dicyclohexylmethane diisocyanate (HMDI)",
                smiles="O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1",
                functionality=2.0,
                provenance=t1,
            ),
            amount=40.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG (Mn = ~1000 g mol-1)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=t1,
            ),
            amount=20.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
    ]
    if hmic_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="custom:HMIC",
                    raw_name_in_paper="5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC)",
                    smiles="Cc1nc(N)[nH]c(=O)c1CCO",
                    functionality=2.0,
                    is_custom_synthesized=True,
                    molecular_weight_g_mol=169.18,
                    provenance=exp,
                ),
                amount=hmic_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    if gl_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="custom:GL",
                    raw_name_in_paper="3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL)",
                    smiles="Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O",
                    functionality=2.0,
                    is_custom_synthesized=True,
                    molecular_weight_g_mol=428.59,
                    provenance=exp,
                ),
                amount=gl_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    mech_p = _p(EvidenceModality.MAIN_TEXT, "Results and discussion (Fig 2)", "Uniaxial tensile test at 100 mm/min")
    heal_p = _p(EvidenceModality.MAIN_TEXT, "Results and discussion (Fig 4)", "Healing efficiency defined as healed/virgin tensile strength")
    db = [DynamicBondType.HYDROGEN_BOND]

    hm5 = FormulationRecord(
        sample_id="PU-HM5-HP5",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(10.0, 10.0, "PU-HM5-HP5"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=2.670, std_dev=0.143, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=27.237, std_dev=1.051, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1831.124, std_dev=95.457, unit="%", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=211.935, std_dev=12.957, unit="MJ/m^3", strain_rate_mm_min=100.0, provenance=mech_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_3h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=3.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=36.0, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
    )

    hm4 = FormulationRecord(
        sample_id="PU-HM4-HP6",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(8.0, 12.0, "PU-HM4-HP6"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.896, std_dev=0.082, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=20.531, std_dev=0.528, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=2043.749, std_dev=136.098, unit="%", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=146.097, std_dev=8.241, unit="MJ/m^3", strain_rate_mm_min=100.0, provenance=mech_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_25C_6h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=6.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.3, unit="MPa", strain_rate_mm_min=100.0, provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_3h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=3.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=82.0, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
        notes="Optimal balanced elastomer; DSC Tg of series reported collectively as ~ -45 C.",
    )

    hm3 = FormulationRecord(
        sample_id="PU-HM3-HP7",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(6.0, 14.0, "PU-HM3-HP7"),
        branches=[],
        notes="Tensile curves plotted in Fig 2/4 without exact text numerals (>92% healing at 80 C 2 h).",
    )
    hm2 = FormulationRecord(
        sample_id="PU-HM2-HP8",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(4.0, 16.0, "PU-HM2-HP8"),
        branches=[],
        notes="Tensile curves plotted in Fig 2/4 without exact text numerals (>92% healing at 80 C 2 h).",
    )
    hm1 = FormulationRecord(
        sample_id="PU-HM1-HP9",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(2.0, 18.0, "PU-HM1-HP9"),
        branches=[],
        notes="Tensile curves plotted in Fig 2/4 without exact text numerals (>92% healing at 80 C 2 h).",
    )

    hm0 = FormulationRecord(
        sample_id="PU-HM0-HP10",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_hm_hp_components(0.0, 20.0, "PU-HM0-HP10"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=0.283, std_dev=0.016, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=1.383, std_dev=0.134, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1536.246, std_dev=114.104, unit="%", strain_rate_mm_min=100.0, provenance=mech_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_25C_6h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=6.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=100.0, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
        notes="Single-H-bond side-chain control (HMIC = 0 mmol).",
    )

    return PaperExtraction(
        paper_id="PMC8979244",
        doi="10.1039/d1ra07083e",
        title="Transparent, self-recoverable, highly tough, puncture and tear resistant polyurethane supramolecular elastomer with fast self-healing capacity via 'hard-soft' hard domain design",
        year=2022,
        journal="RSC Advances",
        license="CC BY 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=[hm5, hm4, hm3, hm2, hm1, hm0],
        annotator_notes=(
            "Complete 6-sample Table 1 molar feed benchmark with two custom-synthesized monomers "
            "(HMIC and GL) verified via RDKit exact MW matching Experimental gravimetry. "
            "Surface-coated MWCNTs-UPy flexible sensor demo in Fig 5 is not a bulk composite formulation."
        ),
    )
