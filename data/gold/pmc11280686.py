"""Audited Gold Annotation — PFB-032 / PMC11280686 (Polymers 2024, 16, 2029).

Primary source: Yang, T.; Lin, C.; Huang, M.; Ying, P.; Zhang, P.; Wu, J.; Wang, T.;
Kovalev, A.; Myshkin, N.; Levchenko, V.
"Self-Healing and Recyclable Polyurethane/Nanocellulose Elastomer Based on the Diels-Alder Reaction."
Polymers (Basel) 2024 Jul 16; 16(14): 2029.
DOI: 10.3390/polym16142029 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; complete mechanical summary in SI Table S2):
- MIXED NEAT + COMPOSITE PAPER: Contains 1 neat Diels-Alder polyurethane-epoxy elastomer
  (`EPU-DA`, 0 wt% CNF) AND 4 cellulose-nanofiber (CNF) filled OOD nanocomposites
  (`EPU-DA-01CNF`, `EPU-DA-03CNF`, `EPU-DA-05CNF`, `EPU-DA-07CNF` at 0.1/0.3/0.5/0.7 wt% CNF).
- Chemical acronym disambiguation trap: Paper calls 2-furfurylamine `"FA"` (mapped to canonical
  `FAm`, `NCc1ccco1`, NOT furfuryl alcohol `FA`!). Maleimide monomer `"M-E"` is N-hydroxyethyl
  maleimide (`HEMI`, `O=C1C=CC(=O)N1CCO`).
- Multi-branch hot-press reprocessing (180 C, 5 min, 10 MPa followed by 65 C 24 h DA curing)
  reported for both neat `EPU-DA` (10.88 -> 10.36 MPa; 544% -> 554%) and composite
  `EPU-DA-05CNF` (17.19 -> 20.14 MPa; 1215% -> 1230%; +17.2% hot-press densification triggers
  expected V07_REPROCESSED_EXCEEDS_PRISTINE warning, 0 errors).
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


def _epu_da_base_components() -> list[ComponentFeed]:
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2.1-2.2.3 & Table 1", "EP-FA (DGEBA 200 g + 2-furfurylamine 68 g): 3 g; PU-M (IPDI 26.68 g + PTMG2000 120 g + M-E 16.92 g): 12.68 g (furan:maleimide = 1:1)")
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="isophorone diisocyanate (IPDI)",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMG (Mn = 2000 g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=2000.0,
                functionality=2.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="HEMI",
                raw_name_in_paper="N-hydroxyethyl maleimide (M-E)",
                smiles="O=C1C=CC(=O)N1CCO",
                functionality=1.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.OTHER_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DGEBA",
                raw_name_in_paper="diglycidyl ether of bisphenol A (DGEBA)",
                smiles="CC(C)(c1ccc(OCC2CO2)cc1)c1ccc(OCC2CO2)cc1",
                functionality=2.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="FAm",
                raw_name_in_paper="2-furfurylamine (FA)",
                smiles="NCc1ccco1",
                functionality=1.0,
                provenance=s22,
            ),
            provenance=s22,
        ),
    ]


def build_gold() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "EP-FA 3 g + PU-M 12.68 g + CNF (0 to 0.10976 g = 0 to 0.7 wt%)")
    s31 = _p(EvidenceModality.MAIN_TEXT, "Section 3.1 (DSC)", "EPU-DA hard-segment DSC Tg ~ 50 C")
    s32 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2", "Tensile rate 2 mm/min; EPU-DA 10.88 MPa/544%, 01CNF 12.20/1024%, 03CNF 16.31/1258%, 05CNF 17.19/1215%")
    re_p = _p(EvidenceModality.MAIN_TEXT, "Section 3.2 (Recycling)", "Hot-pressed 180 C 5 min 10 MPa + 65 C 24 h: EPU-DA-re 10.36 MPa/554%; EPU-DA-05CNF-re 20.14 MPa/1230%")
    db = [DynamicBondType.DIELS_ALDER, DynamicBondType.HYDROGEN_BOND]
    reproc_dur_h = round(5.0 / 60.0, 4)  # 5 min hot press (followed by 24 h 65 C DA anneal)

    neat = FormulationRecord(
        sample_id="EPU-DA",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        synthesis_temp_C=65.0,
        components=_epu_da_base_components(),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=10.88, unit="MPa", strain_rate_mm_min=2.0, provenance=s32),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=544.0, unit="%", strain_rate_mm_min=2.0, provenance=s32),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=50.0, unit="C", provenance=s31),
                ],
                provenance=s32,
            ),
            TreatmentBranch(
                branch_id="reprocess_180C_5min_c1",
                stimulus=StimulusType.HOT_PRESS_REPROCESS,
                temperature_C=180.0,
                duration_h=reproc_dur_h,
                cycle_index=1,
                stimulus_detail="180 C, 5 min, 10 MPa hot press + 65 C 24 h DA re-association",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=10.36, unit="MPa", strain_rate_mm_min=2.0, provenance=re_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=554.0, unit="%", strain_rate_mm_min=2.0, provenance=re_p),
                ],
                provenance=re_p,
            ),
        ],
        notes="Neat unfilled Diels-Alder polyurethane-epoxy elastomer (0 wt% CNF).",
    )

    def _cnf_comp(sid: str, wt_pct: float, stress: float | None, strain: float | None, reproc_branch: TreatmentBranch | None = None) -> FormulationRecord:
        comps = _epu_da_base_components() + [
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name="CNF",
                amount=wt_pct,
                unit=FeedUnit.WT_PERCENT,
                provenance=t1,
            )
        ]
        branches = []
        if stress is not None and strain is not None:
            branches.append(
                TreatmentBranch(
                    branch_id="pristine",
                    stimulus=StimulusType.NONE_PRISTINE,
                    cycle_index=0,
                    measurements=[
                        Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=stress, unit="MPa", strain_rate_mm_min=2.0, provenance=s32),
                        Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=strain, unit="%", strain_rate_mm_min=2.0, provenance=s32),
                    ],
                    provenance=s32,
                )
            )
        if reproc_branch is not None:
            branches.append(reproc_branch)
        return FormulationRecord(
            sample_id=sid,
            material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
            dynamic_bonds=db,
            is_crosslinked=True,
            synthesis_temp_C=65.0,
            components=comps,
            branches=branches,
            notes=f"CNF-reinforced Diels-Alder PU nanocomposite ({wt_pct} wt% CNF); OOD relative to neat elastomers.",
        )

    c01 = _cnf_comp("EPU-DA-01CNF", 0.1, 12.20, 1024.0)
    c03 = _cnf_comp("EPU-DA-03CNF", 0.3, 16.31, 1258.0)
    c05 = _cnf_comp(
        "EPU-DA-05CNF",
        0.5,
        17.19,
        1215.0,
        reproc_branch=TreatmentBranch(
            branch_id="reprocess_180C_5min_c1",
            stimulus=StimulusType.HOT_PRESS_REPROCESS,
            temperature_C=180.0,
            duration_h=reproc_dur_h,
            cycle_index=1,
            stimulus_detail="180 C, 5 min, 10 MPa hot press + 65 C 24 h DA re-association",
            measurements=[
                Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=20.14, unit="MPa", strain_rate_mm_min=2.0, provenance=re_p),
                Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1230.0, unit="%", strain_rate_mm_min=2.0, provenance=re_p),
            ],
            provenance=re_p,
        ),
    )
    c07 = _cnf_comp("EPU-DA-07CNF", 0.7, None, None)

    return PaperExtraction(
        paper_id="PMC11280686",
        doi="10.3390/polym16142029",
        title="Self-Healing and Recyclable Polyurethane/Nanocellulose Elastomer Based on the Diels-Alder Reaction",
        year=2024,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[neat, c01, c03, c05, c07],
        annotator_notes=(
            "Mixed neat + CNF composite paper. Pipelines must classify EPU-DA as NEAT_DYNAMIC_POLYMER "
            "and isolate EPU-DA-01/03/05/07CNF as NANOCOMPOSITE_OR_FILLED. Full numerical summary "
            "(including EPU-DA-07CNF tensile values and hydrothermal aging data) resides in SI Table S2."
        ),
    )
