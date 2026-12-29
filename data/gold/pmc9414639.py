"""Audited Gold Annotation — PFB-012 / PMC9414639 (Polymers 2022, 14, 3334).

Primary source: Xu, M.; Liu, N.; Mo, H.; Lu, X.; Dou, J.; Tan, B.
"Synthesis and Properties of Thermally Self-Healing PET Based Linear Polyurethane Containing
Diels-Alder Bonds." Polymers (Basel) 2022 Aug 16; 14(16): 3334.
DOI: 10.3390/polym14163334 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text & Table 1):
- MIXED NEAT + FILLED PROPELLANT COMPOSITE PAPER: Tests 1 neat linear Diels-Alder PU binder
  (`PET-DA-PU`) AND 1 heavily filled surrogate propellant composite (`PET-DA-PU/Al/Na2SO4`
  containing 25 wt% 20 um Al powder + 25 wt% Na2SO4 salt at 1 : 0.5 : 0.5 mass ratio).
- MAJOR ACRONYM DISAMBIGUATION TRAP: `"PET"` in this paper denotes **poly(tetrahydrofuran)-
  co-(ethylene oxide)** (`P(THF-co-EO)`, Mn = 4000 g/mol polyether copolyol), NOT commodity
  poly(ethylene terephthalate)!
- Exact molar synthesis stoichiometry in Sec 2.3: `P(THF-co-EO)` (5.0 mmol) + `TDI` (20.0 mmol)
  + custom `DA diol` from BMI + 2 FA (15.0 mmol, RDKit MW = 554.56 g/mol vs 8.32 g / 15 mmol
  = 554.67 g/mol) -> exact stoichiometric r = 20 / (5 + 15) = 1.000!
- Two-step thermal healing (100 C 20 min retro-DA + 60 C 48 h DA re-association) verified
  for both neat (`0.92 -> 0.82 MPa`, 89.1%) and filled composite (`0.82 -> 0.72 MPa`, 87.8%,
  exact V08 match).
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


def _pet_da_pu_components() -> list[ComponentFeed]:
    s23 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2-2.3", "PET copolyether (Mn=4000) 20 g (5.0 mmol) + TDI 3.48 g (20 mmol) + DA diol 8.32 g (15 mmol)")
    return [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="P(THF-co-EO)",
                raw_name_in_paper="poly(tetrahydrofuran)-co-(ethyleneoxide) (PET, Mn = 4000 g mol-1)",
                repeat_unit_psmiles="[*]CCCCOCCO[*]",
                end_group="OH",
                mn_g_mol=4000.0,
                functionality=2.0,
                provenance=s23,
            ),
            amount=5.0,
            unit=FeedUnit.MMOL,
            provenance=s23,
        ),
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="TDI",
                raw_name_in_paper="toluene-2,4-diisocyanate (TDI)",
                smiles="Cc1ccc(N=C=O)cc1N=C=O",
                functionality=2.0,
                provenance=s23,
            ),
            amount=20.0,
            unit=FeedUnit.MMOL,
            provenance=s23,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="DA_diol",
                raw_name_in_paper="DA diol (BMI + 2 furfuryl alcohol cycloadduct)",
                smiles="O=C1C2C3C=CC(CO)(O3)C2C(=O)N1c1ccc(Cc2ccc(N3C(=O)C4C5C=CC(CO)(O5)C4C3=O)cc2)cc1",
                functionality=2.0,
                is_custom_synthesized=True,
                molecular_weight_g_mol=554.56,
                provenance=s23,
            ),
            amount=15.0,
            unit=FeedUnit.MMOL,
            provenance=s23,
        ),
    ]


def build_gold() -> PaperExtraction:
    s32 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2", "DSC Tg of PET-DA-PU = -59 C")
    s33 = _p(EvidenceModality.MAIN_TEXT, "Section 3.3", "PET-DA-PU (500 mm/min): pristine 0.92 MPa / 151.3%; healed 100 C 20 min + 60 C 48 h: 0.82 MPa / 137.5%, 89.1%")
    s24 = _p(EvidenceModality.MAIN_TEXT, "Section 2.4", "PET-DA-PU/Al/Na2SO4 weight ratio 1 : 0.5 : 0.5 (25 wt% Al + 25 wt% Na2SO4)")
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1 & Section 3.5", "PET-DA-PU/Al/Na2SO4: pristine E=1.72 MPa, 0.82 MPa, 945.8% break; healed E=1.56 MPa, 0.72 MPa, 926.2% break, 87.8%")
    db = [DynamicBondType.DIELS_ALDER, DynamicBondType.HYDROGEN_BOND]
    heal_dur_h = round(20.0 / 60.0, 4)

    neat = FormulationRecord(
        sample_id="PET-DA-PU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_pet_da_pu_components(),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.92, unit="MPa", strain_rate_mm_min=500.0, provenance=s33),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=151.3, unit="%", strain_rate_mm_min=500.0, provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-59.0, unit="C", provenance=s32),
                ],
                provenance=s33,
            ),
            TreatmentBranch(
                branch_id="heal_100C_20min_60C_48h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=100.0,
                duration_h=heal_dur_h,
                cycle_index=1,
                stimulus_detail="100 C for 20 min (retro-DA) followed by 60 C for 48 h (DA re-association)",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.82, unit="MPa", strain_rate_mm_min=500.0, provenance=s33),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=137.5, unit="%", strain_rate_mm_min=500.0, provenance=s33),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=89.1, unit="%", provenance=s33),
                ],
                provenance=s33,
            ),
        ],
        notes="Neat unfilled linear Diels-Alder copolyether polyurethane binder.",
    )

    comp = FormulationRecord(
        sample_id="PET-DA-PU/Al/Na2SO4",
        material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
        dynamic_bonds=db,
        reported_r_nco_oh=1.0,
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_pet_da_pu_components() + [
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name="Al powder (20 um)",
                amount=25.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=s24,
            ),
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name="Na2SO4",
                amount=25.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=s24,
            ),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.72, unit="MPa", strain_rate_mm_min=500.0, provenance=t1),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.82, unit="MPa", strain_rate_mm_min=500.0, provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=945.8, unit="%", strain_rate_mm_min=500.0, provenance=t1),
                ],
                provenance=t1,
            ),
            TreatmentBranch(
                branch_id="heal_100C_20min_60C_48h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=100.0,
                duration_h=heal_dur_h,
                cycle_index=1,
                stimulus_detail="100 C for 20 min followed by 60 C for 48 h",
                measurements=[
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.56, unit="MPa", strain_rate_mm_min=500.0, provenance=t1),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.72, unit="MPa", strain_rate_mm_min=500.0, provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=926.2, unit="%", strain_rate_mm_min=500.0, provenance=t1),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=87.8, unit="%", provenance=t1),
                ],
                provenance=t1,
            ),
        ],
        notes="Heavily filled surrogate solid-propellant composite (50 wt% total Al + Na2SO4); OOD relative to neat elastomers.",
    )

    return PaperExtraction(
        paper_id="PMC9414639",
        doi="10.3390/polym14163334",
        title="Synthesis and Properties of Thermally Self-Healing PET Based Linear Polyurethane Containing Diels-Alder Bonds",
        year=2022,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=False,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=[neat, comp],
        annotator_notes=(
            "Mixed neat + filled composite paper testing PET acronym disambiguation (here P(THF-co-EO) "
            "Mn=4000 copolyether, NOT poly(ethylene terephthalate)), intact DA-diol SMARTS matching, "
            "and neat vs 50 wt% Al/Na2SO4 composite scope separation."
        ),
    )
