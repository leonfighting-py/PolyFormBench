"""Audited Gold Annotation — PFB-022 / PMC12245132 (Advanced Science 2025, 12, 2503152).

Primary source: Wang, J.; Qiang, H.; Huang, R.; Zhao, D.; Tong, Z.; Fan, Z.; Du, J.; Zhu, Y.
"Hydrolyzable Bio-Based Bisphenols Enabled by the Tishchenko Reaction for Polyurethane
Vitrimers with Closed-Loop Recyclability." Adv. Sci. (Weinh.) 2025, 12(26), 2503152.
DOI: 10.1002/advs.202503152 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; exact monomer feed masses in SI docx):
- 7 crosslinked PU vitrimer formulations (`VPU-10`, `VPU-20`, `VPU-30`, `VPU-50`, `HPU-20`,
  `SPU-20`, and petroleum BPA control `APU-20`) using LDI + Glycerol + custom Tishchenko
  bio-based bisphenols (`VBP`, `p-HBP`, `SBP`) or commercial `BPA`.
- Dynamic mechanism: thermally dissociable phenol-carbamate covalent adaptable networks
  (Td ~ 70-120 C depending on methoxy substitution) + urethane H-bonding.
- Table 1 reports complete pristine tensile strength, elongation, Young's modulus, toughness,
  and DSC Tg; Table 2 reports 1st and 2nd hot-press reprocessing cycles (150 C, 3 MPa, 8 min)
  for `VPU-20`, `HPU-20`, and `SPU-20`.
- Internal paper discrepancy noted for audit transparency: Table 1 lists `VPU-50` Tg = 50 C
  whereas Section 2.5 text cites 54 C; Table 1 lists pristine elongation of `VPU-20`/`HPU-20`
  as 302%/385% whereas Table 2 lists 301%/384%. Table 1 pristine values are retained as
  canonical and the discrepancy is explicitly logged.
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
    PaperExtraction,
    Provenance,
    StimulusType,
    TreatmentBranch,
)


def _p(mod: EvidenceModality, loc: str, quote: str | None = None) -> Provenance:
    return Provenance(document="main", modality=mod, location=loc, quote_or_note=quote)


BISPHENOL_SPECS = {
    "VBP": ("VBP", "vanillin-based bisphenol (VBP)", "COc1cc(COC(=O)c2ccc(O)c(OC)c2)ccc1O", True),
    "p-HBP": ("p-HBP", "p-hydroxybenzaldehyde-based bisphenol (p-HBP)", "O=C(OCc1ccc(O)cc1)c1ccc(O)cc1", True),
    "SBP": ("SBP", "syringaldehyde-based bisphenol (SBP)", "COc1cc(COC(=O)c2cc(OC)c(O)c(OC)c2)cc(OC)c1O", True),
    "BPA": ("BPA", "bisphenol A (BPA)", "CC(C)(c1ccc(O)cc1)c1ccc(O)cc1", False),
}


def _vitrimer_components(bp_key: str, glyc_oh_pct: int) -> list[ComponentFeed]:
    cid, raw_name, smi, is_custom = BISPHENOL_SPECS[bp_key]
    s22 = _p(
        EvidenceModality.MAIN_TEXT,
        "Section 2.2 & Scheme 1",
        f"LDI + {raw_name} + Glycerol ({glyc_oh_pct}% OH from glycerol; exact feed masses in SI)",
    )
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="LDI",
                raw_name_in_paper="lysine-derived diisocyanate (LDI)",
                smiles="CCOC(=O)C(CCCCN=C=O)N=C=O",
                functionality=2.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id=cid,
                raw_name_in_paper=raw_name,
                smiles=smi,
                functionality=2.0,
                is_custom_synthesized=is_custom,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.CROSSLINKER,
            monomer=MonomerSpec(
                canonical_id="Glycerol",
                raw_name_in_paper="glycerol",
                smiles="OCC(O)CO",
                functionality=3.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
    ]


def build_gold() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Mechanical and thermal properties of bio-based PU networks")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Mechanical properties before and after hot-pressing at 150 C, 3 MPa, 8 min")
    s25 = _p(EvidenceModality.MAIN_TEXT, "Section 2.5", "DSC Tg of APU-20 = 60 C; too brittle for tensile test")
    s26 = _p(EvidenceModality.MAIN_TEXT, "Section 2.6", "VPU-20 Re1 retained 95.4%/96.8%; Re2 retained 93.3%/95.3%")
    reproc_dur_h = round(8.0 / 60.0, 4)  # 8 min = 0.1333 h

    def _pristine(s, s_sd, e, e_sd, ym, ym_sd, tough, t_sd, tg):
        return TreatmentBranch(
            branch_id="pristine",
            stimulus=StimulusType.NONE_PRISTINE,
            cycle_index=0,
            measurements=[
                Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s, std_dev=s_sd, unit="MPa", provenance=t1),
                Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=e, std_dev=e_sd, unit="%", provenance=t1),
                Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=ym, std_dev=ym_sd, unit="MPa", provenance=t1),
                Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=tough, std_dev=t_sd, unit="MJ/m^3", provenance=t1),
                Measurement(kind=MeasurementKind.TG_DSC_C, value=tg, unit="C", provenance=t1),
            ],
            provenance=t1,
        )

    def _reproc(cyc: int, s, s_sd, e, e_sd, ym, ym_sd, eff_s=None, eff_e=None):
        ms = [
            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s, std_dev=s_sd, unit="MPa", provenance=t2),
            Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=e, std_dev=e_sd, unit="%", provenance=t2),
            Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=ym, std_dev=ym_sd, unit="MPa", provenance=t2),
        ]
        if eff_s is not None:
            ms.append(Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=eff_s, unit="%", provenance=s26))
        if eff_e is not None:
            ms.append(Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=eff_e, unit="%", provenance=s26))
        return TreatmentBranch(
            branch_id=f"reprocess_150C_8min_c{cyc}",
            stimulus=StimulusType.HOT_PRESS_REPROCESS,
            temperature_C=150.0,
            duration_h=reproc_dur_h,
            cycle_index=cyc,
            stimulus_detail="3 MPa hot press for 8 min",
            measurements=ms,
            provenance=t2,
        )

    db = [DynamicBondType.PHENOL_CARBAMATE, DynamicBondType.HYDROGEN_BOND]

    vpu10 = FormulationRecord(
        sample_id="VPU-10",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("VBP", 10),
        branches=[_pristine(13.1, 1.5, 431.0, 15.2, 203.0, 24.0, 29.1, 2.1, 28.0)],
        notes="10% OH molar contribution from glycerol crosslinker.",
    )
    vpu20 = FormulationRecord(
        sample_id="VPU-20",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("VBP", 20),
        branches=[
            _pristine(19.6, 1.2, 302.0, 12.8, 228.0, 18.0, 29.0, 1.8, 34.0),
            _reproc(1, 18.7, 2.2, 292.0, 13.2, 233.0, 21.0, eff_s=95.4, eff_e=96.8),
            _reproc(2, 18.3, 1.9, 286.0, 11.4, 237.0, 24.0, eff_s=93.3, eff_e=95.3),
        ],
        notes="20% OH from glycerol; Table 2 lists pristine elongation as 301% vs 302% in Table 1.",
    )
    vpu30 = FormulationRecord(
        sample_id="VPU-30",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("VBP", 30),
        branches=[_pristine(24.7, 1.8, 249.0, 13.3, 293.0, 28.0, 30.5, 2.3, 40.0)],
        notes="30% OH from glycerol.",
    )
    vpu50 = FormulationRecord(
        sample_id="VPU-50",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("VBP", 50),
        branches=[_pristine(28.6, 2.1, 69.2, 3.9, 644.0, 48.0, 16.1, 1.2, 50.0)],
        notes="50% OH from glycerol; Table 1 reports Tg=50 C while Sec 2.5 text cites 54 C.",
    )
    hpu20 = FormulationRecord(
        sample_id="HPU-20",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("p-HBP", 20),
        branches=[
            _pristine(16.7, 1.6, 385.0, 16.4, 108.0, 15.0, 29.2, 2.4, 34.0),
            _reproc(1, 16.2, 2.4, 371.0, 14.7, 114.0, 17.0),
            _reproc(2, 15.4, 2.1, 356.0, 15.3, 117.0, 13.0),
        ],
        notes="20% OH from glycerol; p-HBP bisphenol. Table 2 lists pristine elongation as 384% vs 385% in Table 1.",
    )
    spu20 = FormulationRecord(
        sample_id="SPU-20",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("SBP", 20),
        branches=[
            _pristine(33.2, 2.3, 10.0, 1.6, 774.0, 83.0, 1.6, 0.2, 35.0),
            _reproc(1, 31.3, 2.8, 9.5, 2.1, 782.0, 72.0),
            _reproc(2, 29.5, 1.6, 9.1, 1.8, 779.0, 79.0),
        ],
        notes="20% OH from glycerol; SBP bisphenol.",
    )
    apu20 = FormulationRecord(
        sample_id="APU-20",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_vitrimer_components("BPA", 20),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=60.0, unit="C", provenance=s25),
                ],
                provenance=s25,
            )
        ],
        notes="Petroleum-derived BPA reference vitrimer (20% OH from glycerol); too brittle for tensile testing.",
    )

    return PaperExtraction(
        paper_id="PMC12245132",
        doi="10.1002/advs.202503152",
        title="Hydrolyzable Bio-Based Bisphenols Enabled by the Tishchenko Reaction for Polyurethane Vitrimers with Closed-Loop Recyclability",
        year=2025,
        journal="Advanced Science",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[vpu10, vpu20, vpu30, vpu50, hpu20, spu20, apu20],
        annotator_notes=(
            "Complete 7-vitrimer benchmark verified verbatim from Tables 1 & 2 and Sec 2.2/2.5/2.6. "
            "Exact monomer feed masses reside in SI (ADVS-12-2503152-s001.docx). "
            "Noted minor author typos: VPU-50 Tg (50 C in Table 1 vs 54 C in text) and pristine "
            "elongation (302%/385% in Table 1 vs 301%/384% in Table 2)."
        ),
    )
