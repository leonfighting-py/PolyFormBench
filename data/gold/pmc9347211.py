"""Audited Gold Annotation — PFB-031 / PMC9347211 (RSC Advances 2022, 12, 21512-21519).

Primary source: Ma, J.; Wen, S.; Yue, Z.
"A stretchable and healable elastomer with shape memory capability based on multiple hydrogen
bonds." RSC Adv. 2022 Aug 3; 12(33): 21512-21519.
DOI: 10.1039/d2ra03250c | License: CC BY 3.0.

Audit notes (verified verbatim against PMC main text; full HM-PU1..3 feed/mech tables in SI Tables S1 & S3):
- 3 silk-inspired multi-hydrogen-bond PU-urea elastomers (`HM-PU1`, `HM-PU2`, `HM-PU3`)
  synthesized from `PTMEG (Mn=1000)`, `HMDI`, and asymmetric alicyclic diamine `IPDA`.
- Exact mmol feed reported in Experimental for `HM-PU1`: PTMEG 2.0 mmol, HMDI 6.7 mmol,
  IPDA 4.7 mmol -> exact stoichiometric r = 6.7 / (2.0 + 4.7) = 1.000! (Note minor author
  mass typo in text: 6.7 mmol HMDI is 1.76 g, though paper wrote "1.09 g, 6.7 mmol" —
  molar ratio 2 : 6.7 : 4.7 is verified stoichiometric and logged transparently.)
- `HM-PU1`: 39.7 MPa tensile strength, 111.65 MJ/m^3 toughness, DSC Tg = -56.4 C, Td ~ 273 C;
  `HM-PU3`: healed at 50 C for 10 h (80% stress recovery, 90% strain recovery).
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


def _hmpu_components(exact_hmpu1: bool = False) -> list[ComponentFeed]:
    exp = _p(EvidenceModality.MAIN_TEXT, "Experimental - Synthesis of HM-PUs", "PTMEG(1000) 2 mmol, HMDI 6.7 mmol, IPDA 4.7 mmol for HM-PU1; HM-PU2/3 ratios in SI Table S1")
    return [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG (Mn = 1000 g mol-1)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=exp,
            ),
            amount=2.0 if exact_hmpu1 else None,
            unit=FeedUnit.MMOL if exact_hmpu1 else None,
            provenance=exp,
        ),
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="HMDI",
                raw_name_in_paper="4,4'-methylenebis(cyclohexyl isocyanate) (HMDI)",
                smiles="O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1",
                functionality=2.0,
                provenance=exp,
            ),
            amount=6.7 if exact_hmpu1 else None,
            unit=FeedUnit.MMOL if exact_hmpu1 else None,
            provenance=exp,
        ),
        ComponentFeed(
            role=ComponentRole.CHAIN_EXTENDER,
            monomer=MonomerSpec(
                canonical_id="IPDA",
                raw_name_in_paper="isophorone diamine (IPDA)",
                smiles="CC1(C)CC(N)CC(C)(CN)C1",
                functionality=2.0,
                provenance=exp,
            ),
            amount=4.7 if exact_hmpu1 else None,
            unit=FeedUnit.MMOL if exact_hmpu1 else None,
            provenance=exp,
        ),
    ]


def build_gold() -> PaperExtraction:
    th_p = _p(EvidenceModality.MAIN_TEXT, "Results - Molecular design and general characterization", "HM-PU1 DSC Tg = -56.4 C; TGA Td ~ 273 C")
    mech_p = _p(EvidenceModality.MAIN_TEXT, "Results - Self-healing and mechanical properties", "HM-PU1 tensile 39.7 MPa, toughness 111.65 MJ/m^3 (100 mm/min); HM-PU3 healed 50 C 10 h: 80% stress, 90% strain")
    db = [DynamicBondType.HYDROGEN_BOND]

    hmpu1 = FormulationRecord(
        sample_id="HM-PU1",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=70.0,
        components=_hmpu_components(exact_hmpu1=True),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=39.7, unit="MPa", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=111.65, unit="MJ/m^3", strain_rate_mm_min=100.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-56.4, unit="C", provenance=th_p),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=273.0, unit="C", provenance=th_p),
                ],
                provenance=mech_p,
            )
        ],
        notes="Highest IPDA hard-segment content; healed at 100 C (curves in Fig 4e without exact text numerals).",
    )

    hmpu2 = FormulationRecord(
        sample_id="HM-PU2",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=70.0,
        components=_hmpu_components(exact_hmpu1=False),
        branches=[],
        notes="Intermediate hard-segment ratio; exact molar ratios and tensile table reside in SI Tables S1 & S3.",
    )

    hmpu3 = FormulationRecord(
        sample_id="HM-PU3",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=70.0,
        components=_hmpu_components(exact_hmpu1=False),
        branches=[
            TreatmentBranch(
                branch_id="heal_50C_10h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=50.0,
                duration_h=10.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=80.0, unit="%", provenance=mech_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=90.0, unit="%", provenance=mech_p),
                ],
                provenance=mech_p,
            )
        ],
        notes="Highest soft-segment content; fastest healing at 50 C (pristine tensile values reside in SI Table S3).",
    )

    return PaperExtraction(
        paper_id="PMC9347211",
        doi="10.1039/d2ra03250c",
        title="A stretchable and healable elastomer with shape memory capability based on multiple hydrogen bonds",
        year=2022,
        journal="RSC Advances",
        license="CC BY 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[hmpu1, hmpu2, hmpu3],
        annotator_notes=(
            "3-sample silk-inspired multi-H-bond HM-PU series. Exact mmol feed verified for HM-PU1 "
            "(2.0 : 6.7 : 4.7, r=1.000); SI PDF (RA-012-D2RA03250C-s001.pdf, Tables S1 & S3) holds "
            "remaining molar ratios and mechanical metrics."
        ),
    )
