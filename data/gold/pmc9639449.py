"""Audited Gold Annotation — PFB-027 / PMC9639449 (Research 2022, 2022, 9795682).

Primary source: Zhou, L.; Zhang, L.; Li, P.; Maitz, M. F.; Wang, K.; Shang, T.; Dai, S.;
Fu, Y.; Zhao, Y.; Yang, Z.; Wang, J.; Li, X.
"Adhesive and Self-Healing Polyurethanes with Tunable Multifunctionality."
Research (Wash D C) 2022 Oct 26; 2022: 9795682.
DOI: 10.34133/2022/9795682 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; exact molar feed table in SI Table S1):
- Systematic oligomer soft-segment Mn benchmark (`C-PU-PTMEG (0.65 K)`, `C-PU-PTMEG (1 K)`,
  `C-PU-PTMEG (2 K)`): identical monomer chemistry (MDI + PTMEG + DMPA + grafted Dopamine
  catechol H-bond groups) varying ONLY PTMEG Mn across 650, 1000, and 2000 g/mol!
- Directly tests PolyFormBench's OligomerSpec Mn disambiguation (a pipeline collapsing PTMEG
  into a small-molecule SMILES cannot distinguish these three formulations).
- Protocol disambiguation: BOTH DSC Tg (18.6 to -23.8 C) and DMA tan-delta Tg (16.5, 7.2,
  -28.4 C) are reported in Sec 2.1, and PBS-immersed physiological-temperature healing
  (37 C in PBS, 2 h or 12 h) is reported in Sec 2.3.
- Note: Paper abbreviates dopamine as `DA` (NOT Diels-Alder!) — classic acronym trap.
"""

from polyformbench.schema import (
    ComponentFeed,
    ComponentRole,
    DynamicBondType,
    EvidenceModality,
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


def _catechol_pu_components(ptmeg_mn: float, label: str) -> list[ComponentFeed]:
    s42 = _p(EvidenceModality.MAIN_TEXT, "Section 4.2", f"PTMEG (Mn={int(ptmeg_mn)}) + 2 eq MDI + DMPA, then amide grafting with Dopamine (DA); exact feed in SI Table S1")
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="MDI",
                raw_name_in_paper="diphenyl-methane-diisocyanate (MDI)",
                smiles="O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1",
                functionality=2.0,
                provenance=s42,
            ),
            provenance=s42,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper=f"PTMEG (Mn = {int(ptmeg_mn)} g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=ptmeg_mn,
                functionality=2.0,
                provenance=s42,
            ),
            provenance=s42,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMPA",
                raw_name_in_paper="2,2-bis(hydroxymethyl)propionic acid (DMPA)",
                smiles="CC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=s42,
            ),
            provenance=s42,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="Dopamine",
                raw_name_in_paper="dopamine (DA)",
                smiles="NCCc1ccc(O)c(O)c1",
                functionality=1.0,
                provenance=s42,
            ),
            provenance=s42,
        ),
    ]


def build_gold() -> PaperExtraction:
    s21 = _p(EvidenceModality.MAIN_TEXT, "Section 2.1", "DSC Tg 18.6 to -23.8 C; DMA tan delta peaks 16.5, 7.2, -28.4 C; 1K tensile 5.7 MPa / 1138.7%")
    s23 = _p(EvidenceModality.MAIN_TEXT, "Section 2.3", "Self-healing in PBS at 37 C: 2K 96.7% (2 h), 1K 92.8% (12 h), 0.65K 38.4% (12 h)")
    db = [DynamicBondType.HYDROGEN_BOND]

    c065 = FormulationRecord(
        sample_id="C-PU-PTMEG (0.65 K)",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=60.0,
        components=_catechol_pu_components(650.0, "0.65 K"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=18.6, unit="C", provenance=s21),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=16.5, unit="C", provenance=s21),
                ],
                provenance=s21,
            ),
            TreatmentBranch(
                branch_id="heal_37C_12h_PBS_c1",
                stimulus=StimulusType.WATER_OR_MOISTURE,
                temperature_C=37.0,
                duration_h=12.0,
                cycle_index=1,
                stimulus_detail="healed in PBS at 37 C",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=38.4, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
        ],
    )

    c1 = FormulationRecord(
        sample_id="C-PU-PTMEG (1 K)",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=60.0,
        components=_catechol_pu_components(1000.0, "1 K"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=5.7, unit="MPa", strain_rate_mm_min=200.0, provenance=s21),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1138.7, unit="%", strain_rate_mm_min=200.0, provenance=s21),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=7.2, unit="C", provenance=s21),
                ],
                provenance=s21,
            ),
            TreatmentBranch(
                branch_id="heal_37C_12h_PBS_c1",
                stimulus=StimulusType.WATER_OR_MOISTURE,
                temperature_C=37.0,
                duration_h=12.0,
                cycle_index=1,
                stimulus_detail="healed in PBS at 37 C",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=92.8, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
        ],
    )

    c2 = FormulationRecord(
        sample_id="C-PU-PTMEG (2 K)",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=False,
        synthesis_temp_C=60.0,
        components=_catechol_pu_components(2000.0, "2 K"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-23.8, unit="C", provenance=s21),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-28.4, unit="C", provenance=s21),
                ],
                provenance=s21,
            ),
            TreatmentBranch(
                branch_id="heal_37C_2h_PBS_c1",
                stimulus=StimulusType.WATER_OR_MOISTURE,
                temperature_C=37.0,
                duration_h=2.0,
                cycle_index=1,
                stimulus_detail="healed in PBS at 37 C",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=96.7, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
        ],
    )

    return PaperExtraction(
        paper_id="PMC9639449",
        doi="10.34133/2022/9795682",
        title="Adhesive and Self-Healing Polyurethanes with Tunable Multifunctionality",
        year=2022,
        journal="Research",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[c065, c1, c2],
        annotator_notes=(
            "PTMEG Mn series (650 / 1000 / 2000 g/mol) testing oligomer Mn disambiguation and "
            "acronym disambiguation ('DA' = dopamine, not Diels-Alder). Exact monomer feed table "
            "resides in SI Table S1; tensile values for 0.65 K and 2 K appear in Fig 2d curves."
        ),
    )
