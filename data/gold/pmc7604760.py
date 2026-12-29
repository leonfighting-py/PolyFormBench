"""Audited Gold Annotation — PFB-025 / PMC7604760 (Frontiers in Chemistry 2020, 8, 585569).

Primary source: Wu, H.; Jin, B.; Wang, H.; Wu, W.; Cao, Z.; Wu, J.; Huang, G.
"A Degradable and Self-Healable Vitrimer Based on Non-isocyanate Polyurethane."
Front. Chem. 2020 Oct 16; 8: 585569.
DOI: 10.3389/fchem.2020.585569 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; full PUE-1..5 tables in SI Tables S1-S4):
- Non-isocyanate polyurethane (NIPU) transcarbonation vitrimer synthesized from custom
  bis(6-membered cyclic carbonate) (`Bcc`, from di(trimethylolpropane) + propyl chloroformate,
  RDKit MW = 302.32 g/mol vs 0.5 g / 1.65 mmol = 303.0 g/mol) and amino-terminated liquid
  nitrile rubber (`ATBN`, Mn = 402 g/mol), catalyzed by butyl titanate.
- Dynamic exchange mechanism: associative transcarbonation between free hydroxyls and linear
  carbonate groups (`TRANSESTERIFICATION` + `HYDROGEN_BOND`), with Ea = 55.09 kJ/mol for `PUE-4`.
- Main text reports exact mechanical/thermal/healing values for `PUE-1` (0.79 MPa, 1696%) and
  `PUE-4` (2.09 MPa at 1.720 mmol Bcc, Ea=55.09 kJ/mol, Td5%=214 C, healed at 85 C 12 h: 34.9%,
  100 C 6 h: 62.8%, 100 C 12 h: 88.4%); `PUE-2`, `PUE-3`, `PUE-5` full rows reside in SI Tables S1 & S4.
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


def _nipu_components(bcc_mmol: float | None = None, atbn_mmol: float | None = None, loc_note: str = "") -> list[ComponentFeed]:
    exp = _p(EvidenceModality.MAIN_TEXT, "Experimental - Preparation of Polymer PUE", loc_note or "Bcc + ATBN (Mn=402) + butyl titanate catalyst; full feed ratios in SI Table S1")
    return [
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="Bcc",
                raw_name_in_paper="bis(6-membered cyclic carbonate) (Bcc)",
                smiles="CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1",
                functionality=2.0,
                is_custom_synthesized=True,
                molecular_weight_g_mol=302.32,
                provenance=exp,
            ),
            amount=bcc_mmol,
            unit=FeedUnit.MMOL if bcc_mmol is not None else None,
            provenance=exp,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="ATBN",
                raw_name_in_paper="amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol)",
                repeat_unit_psmiles="[*]CC=CC[*]CC(C#N)[*]",
                end_group="NH2",
                mn_g_mol=402.0,
                functionality=2.0,
                provenance=exp,
            ),
            amount=atbn_mmol,
            unit=FeedUnit.MMOL if atbn_mmol is not None else None,
            provenance=exp,
        ),
    ]


def build_gold() -> PaperExtraction:
    th_p = _p(EvidenceModality.MAIN_TEXT, "Results - Thermal Properties and Dynamic Nature", "Td5% ~ 214 C; PUE-4 Arrhenius Ea = 55.09 kJ/mol")
    mech_p = _p(EvidenceModality.MAIN_TEXT, "Results - Mechanical Properties", "Tensile rate 0.083 s^-1 (gauge 20 mm => ~100 mm/min); PUE-1: 0.79 MPa / 1696%; max Bcc 1.720 mmol: 2.09 MPa")
    heal_p = _p(EvidenceModality.MAIN_TEXT, "Results - Self-Healing Properties", "PUE-4 stress healing efficiency: 85 C 12 h (34.9%), 100 C 6 h (62.8%), 100 C 12 h (88.4%)")
    db = [DynamicBondType.TRANSESTERIFICATION, DynamicBondType.HYDROGEN_BOND]

    pue1 = FormulationRecord(
        sample_id="PUE-1",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_nipu_components(loc_note="PUE-1 feed ratio in SI Table S1"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.79, unit="MPa", provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1696.0, unit="%", provenance=mech_p),
                ],
                provenance=mech_p,
            )
        ],
    )

    pue2 = FormulationRecord(
        sample_id="PUE-2",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_nipu_components(loc_note="PUE-2 feed ratio in SI Table S1"),
        branches=[],
        notes="Mechanical and thermal properties reside in SI Tables S2 & S4.",
    )

    pue3 = FormulationRecord(
        sample_id="PUE-3",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_nipu_components(loc_note="PUE-3 feed ratio in SI Table S1"),
        branches=[],
        notes="Mechanical and thermal properties reside in SI Tables S2 & S4.",
    )

    pue4 = FormulationRecord(
        sample_id="PUE-4",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_nipu_components(loc_note="PUE-4 feed ratio in SI Table S1 (optimal healing sample)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=55.09, unit="kJ/mol", provenance=th_p),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=214.0, unit="C", provenance=th_p),
                ],
                provenance=th_p,
            ),
            TreatmentBranch(
                branch_id="heal_85C_12h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=85.0,
                duration_h=12.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=34.9, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_100C_6h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=100.0,
                duration_h=6.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=62.8, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_100C_12h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=100.0,
                duration_h=12.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=88.4, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
        notes="Optimal self-healing NIPU vitrimer; exhibits strain-rate dependent Young's modulus (1.04 to 4.64 MPa across 0.004-0.3 s^-1).",
    )

    pue5 = FormulationRecord(
        sample_id="PUE-5",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_nipu_components(bcc_mmol=1.720, loc_note="Highest Bcc content (0.519 g, 1.720 mmol) in Mechanical Properties"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.09, unit="MPa", provenance=mech_p),
                ],
                provenance=mech_p,
            )
        ],
        notes="Highest crosslinker loading (0.519 g / 1.720 mmol Bcc -> 2.09 MPa tensile strength).",
    )

    return PaperExtraction(
        paper_id="PMC7604760",
        doi="10.3389/fchem.2020.585569",
        title="A Degradable and Self-Healable Vitrimer Based on Non-isocyanate Polyurethane",
        year=2020,
        journal="Frontiers in Chemistry",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[pue1, pue2, pue3, pue4, pue5],
        annotator_notes=(
            "Non-isocyanate polyurethane (NIPU) transcarbonation vitrimer series (PUE-1 to PUE-5). "
            "Complete molar feed table (SI Table S1) and per-sample mechanical/thermal tables "
            "(SI Tables S2 & S4) reside in the DOCX SI file."
        ),
    )
