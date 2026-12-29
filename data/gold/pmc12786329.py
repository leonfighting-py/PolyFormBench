"""Audited Gold Annotation — PFB-024 / PMC12786329 (Advanced Science 2025/2026, 13, e16901).

Primary source: Yuan, C.; Qin, Y.; Liu, M.; Lee, W. H.; Drelingas, M.; Fieldhouse, S.;
Wemyss, A. M.; Tay, P. S.; Haddleton, D. M.; Bowen, C.; Wan, C.; Pan, M.
"Self-Healing and Reprocessable Soft Robots Using 3D Digital Light Printing."
Adv. Sci. (Weinh.) 2025 Nov 3; 13(2): e16901.
DOI: 10.1002/advs.202516901 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; full Formulation 1-7 table in SI Table S2):
- Non-polyurethane 3D DLP free-radical elastomer network containing dynamic covalent
  vinylogous urethane crosslinkers (`mPPG`, synthesized 1:2 from Jeffamine PPG-diamine
  D230/D2000/D4000 + acetoacetoxyethyl methacrylate `AAEM`) copolymerized with `EGMEA`
  (ethylene glycol methyl ether acrylate) and `IBOA` (isobornyl acrylate).
- Main text reports 5 quantitatively characterized formulations (`Formulation_2`,
  `Formulation_6`, `Formulation_7`, `EGMEA_IBOA_55_45`, `EGMEA_IBOA_50_50`) with DSC Tg
  across three PPG Mn values (230, 2000, 4000), Arrhenius stress-relaxation activation
  energy Ea = 51.5 kJ/mol, multi-temperature self-healing branches (25, 40, 80 C), and
  cryogrinding + compression-molding reprocessing (150 C, 1 h).
- Note: Soft-robot device recovery efficiencies (94.5% gripper, 87.5% crawler) are pneumatic
  actuation metrics, NOT tensile coupon metrics, and are deliberately excluded from tensile
  healing efficiency fields to prevent metric conflation.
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


def _dlp_components(
    ppg_mn: float,
    m_ppg: float | None,
    egmea: float,
    iboa: float,
    loc_str: str,
) -> list[ComponentFeed]:
    prov = _p(EvidenceModality.MAIN_TEXT, loc_str, f"mPPG(Mn={int(ppg_mn)}) : EGMEA : IBOA = {m_ppg}:{egmea}:{iboa} mol ratio")
    return [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PPG",
                raw_name_in_paper=f"Jeffamine D{int(ppg_mn)} (PPG-diamine)",
                repeat_unit_psmiles="[*]CC(C)O[*]",
                end_group="NH2",
                mn_g_mol=ppg_mn,
                functionality=2.0,
                provenance=prov,
            ),
            amount=m_ppg,
            unit=FeedUnit.MOL_RATIO if m_ppg is not None else None,
            provenance=prov,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="AAEM",
                raw_name_in_paper="acetoacetoxyethyl methacrylate (AAEM)",
                smiles="C=C(C)C(=O)OCCOC(=O)CC(C)=O",
                functionality=1.0,
                provenance=prov,
            ),
            amount=round(2.0 * m_ppg, 4) if m_ppg is not None else None,
            unit=FeedUnit.MOL_RATIO if m_ppg is not None else None,
            provenance=prov,
        ),
        ComponentFeed(
            role=ComponentRole.OTHER_MONOMER,
            monomer=MonomerSpec(
                canonical_id="EGMEA",
                raw_name_in_paper="ethylene glycol methyl ether acrylate (EGMEA)",
                smiles="C=CC(=O)OCCOC",
                functionality=1.0,
                provenance=prov,
            ),
            amount=egmea,
            unit=FeedUnit.MOL_RATIO,
            provenance=prov,
        ),
        ComponentFeed(
            role=ComponentRole.OTHER_MONOMER,
            monomer=MonomerSpec(
                canonical_id="IBOA",
                raw_name_in_paper="isobornyl acrylate (IBOA)",
                smiles="C=CC(=O)OC1CC2CCC1(C)C2(C)C",
                functionality=1.0,
                provenance=prov,
            ),
            amount=iboa,
            unit=FeedUnit.MOL_RATIO,
            provenance=prov,
        ),
    ]


def build_gold() -> PaperExtraction:
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2", "ISO 527 tensile tests and DSC Tg")
    s23 = _p(EvidenceModality.MAIN_TEXT, "Section 2.3", "Stress relaxation Ea=51.5 kJ/mol; healing 25/40/80 C 24 h; reprocessing 150 C 1 h")
    db = [DynamicBondType.VINYLOGOUS_URETHANE]

    form2 = FormulationRecord(
        sample_id="Formulation_2",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_dlp_components(2000.0, 1.1, 106.0, 106.0, "Section 2.2 (Formulation 2)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=3.51, std_dev=0.1, unit="MPa", provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=454.0, std_dev=56.0, unit="%", provenance=s22),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=11.0, unit="C", provenance=s22),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=51.5, unit="kJ/mol", provenance=s23),
                ],
                provenance=s22,
            ),
            TreatmentBranch(
                branch_id="heal_25C_24h_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=40.0, unit="%", provenance=s23),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=31.0, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
            TreatmentBranch(
                branch_id="heal_40C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=40.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=43.0, unit="%", provenance=s23),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=34.0, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
            TreatmentBranch(
                branch_id="heal_80C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=100.0, unit="%", provenance=s23),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=100.0, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
            TreatmentBranch(
                branch_id="reprocess_150C_1h_c1",
                stimulus=StimulusType.HOT_PRESS_REPROCESS,
                temperature_C=150.0,
                duration_h=1.0,
                cycle_index=1,
                stimulus_detail="cryogrinding + compression molding at 150 C for 1 h",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.4, unit="MPa", provenance=s23),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=480.1, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
        ],
        notes="Optimal DLP formulation (mPPG2000:EGMEA:IBOA = 1.1:106:106) used for 3D-printed soft grippers and crawlers.",
    )

    form6 = FormulationRecord(
        sample_id="Formulation_6",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_dlp_components(230.0, 1.0, 106.0, 106.0, "Section 2.2 (Formulation 6, Fig 2A/2D)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=18.7, unit="C", provenance=s22),
                ],
                provenance=s22,
            ),
        ],
        notes="Short-chain mPPG 230 crosslinker variant (1:106:106).",
    )

    form7 = FormulationRecord(
        sample_id="Formulation_7",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_dlp_components(4000.0, 1.0, 106.0, 106.0, "Section 2.2 (Formulation 7, Fig 2A/2D/3B)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=3.2, unit="C", provenance=s22),
                ],
                provenance=s22,
            ),
            TreatmentBranch(
                branch_id="heal_40C_48h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=40.0,
                duration_h=48.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=81.0, unit="%", provenance=s23),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=73.0, unit="%", provenance=s23),
                ],
                provenance=s23,
            ),
        ],
        notes="Long-chain mPPG 4000 crosslinker variant (1:106:106).",
    )

    ratio_55_45 = FormulationRecord(
        sample_id="EGMEA_IBOA_55_45",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_dlp_components(2000.0, 1.0, 106.0, 86.0, "Section 2.2 (Fig 2B, 106:86 EGMEA/IBOA)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.75, unit="MPa", provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=380.0, unit="%", provenance=s22),
                ],
                provenance=s22,
            ),
        ],
    )

    ratio_50_50 = FormulationRecord(
        sample_id="EGMEA_IBOA_50_50",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_dlp_components(2000.0, 1.0, 106.0, 106.0, "Section 2.2 (Fig 2B, 106:106 EGMEA/IBOA)"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.01, unit="MPa", provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=415.0, unit="%", provenance=s22),
                ],
                provenance=s22,
            ),
        ],
    )

    return PaperExtraction(
        paper_id="PMC12786329",
        doi="10.1002/advs.202516901",
        title="Self-Healing and Reprocessable Soft Robots Using 3D Digital Light Printing",
        year=2025,
        journal="Advanced Science",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[form2, form6, form7, ratio_55_45, ratio_50_50],
        annotator_notes=(
            "5 main-text verified vinylogous urethane DLP elastomer formulations (non-PU vitrimer class). "
            "Full Formulations 1-7 feed table (including mPPG ratios 1.2, 1.5, 2.0) resides in SI Table S2. "
            "Pneumatic robot functional efficiencies (94.5% gripper / 87.5% crawler) are excluded from "
            "tensile coupon healing efficiency measurements."
        ),
    )
