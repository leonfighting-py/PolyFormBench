"""Audited Gold Annotation — PFB-034 / PMC9969235 (RSC Advances 2023, 13, 6656-6667).

Primary source: Li, F.; Nguyen, G. T. M.; Vancaeyzeele, C.; Vidal, F.; Plesse, C.
"Vitrimer ionogels towards sustainable solid-state electrolytes."
RSC Adv. 2023 Feb 27; 13(10): 6656-6667.
DOI: 10.1039/d2ra06829j | License: CC BY 3.0.

Audit notes (verified verbatim against PMC main text Tables 1, 2, 3 & Experimental):
- MIXED NEAT VITRIMER + NON-DYNAMIC CONTROL + OOD IONOGEL PAPER:
  * `PTE`: permanent non-dynamic thiol-ene polythioether control (0 mol% BuOBrs, `NON_DYNAMIC_CONTROL`).
  * `PTE-BuOBrs1`, `PTE-BuOBrs2`, `PTE-BuOBrs5`: neat dry S-transalkylation sulfonium vitrimers
    (1, 2, 5 mol% butyl 4-bromobenzenesulfonate vs acrylate groups -> 0.042, 0.084, 0.210 mmol
    added to `PEGDA-700` 2.1 mmol + `DT` 1.05 mmol + `TT` 0.7 mmol; `NEAT_DYNAMIC_POLYMER`,
    `IONIC_INTERACTION`).
  * `PTE-BuOBrs2-TFSI50` & `PTE-BuOBrs2-Trif50`: 50 wt% ionic-liquid-swollen **ionogels**
    (EMIM TFSI or EMIM triflate -> `HYDROGEL_OR_ORGANOGEL` OOD scope!).
- Rich protocol-disambiguated Tables 1-3: BOTH DSC Tg and DMA Talpha (tan delta), Young's modulus,
  elongation at break, gel content (`100 - extractable content`), and stress-relaxation Arrhenius
  activation energy Ea (`73.6`, `60.6`, `119.0`, `96.0` kJ/mol).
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


def _pte_components(buobrs_mol_pct: float, il_name: str | None = None) -> list[ComponentFeed]:
    exp = _p(
        EvidenceModality.MAIN_TEXT,
        "Experimental - Preparation of PTE-BuOBrs",
        f"PEGDA(700) 2.1 mmol, DT 1.05 mmol, TT 0.7 mmol, BuOBrs {buobrs_mol_pct} mol% vs acrylate"
        + (f", 50 wt% {il_name}" if il_name else ""),
    )
    comps = [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PEGDA",
                raw_name_in_paper="poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1)",
                repeat_unit_psmiles="[*]CCO[*]",
                end_group="acrylate",
                mn_g_mol=700.0,
                functionality=2.0,
                provenance=exp,
            ),
            amount=2.1,
            unit=FeedUnit.MMOL,
            provenance=exp,
        ),
        ComponentFeed(
            role=ComponentRole.CHAIN_EXTENDER,
            monomer=MonomerSpec(
                canonical_id="DT",
                raw_name_in_paper="1,4-butanediol bis(thioglycolate) (DT)",
                smiles="O=C(CS)OCCCCOC(=O)CS",
                functionality=2.0,
                molecular_weight_g_mol=238.33,
                provenance=exp,
            ),
            amount=1.05,
            unit=FeedUnit.MMOL,
            provenance=exp,
        ),
        ComponentFeed(
            role=ComponentRole.CROSSLINKER,
            monomer=MonomerSpec(
                canonical_id="TT",
                raw_name_in_paper="trimethylolpropane tris(3-mercaptopropionate) (TT)",
                smiles="CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS",
                functionality=3.0,
                molecular_weight_g_mol=398.57,
                provenance=exp,
            ),
            amount=0.70,
            unit=FeedUnit.MMOL,
            provenance=exp,
        ),
    ]
    if buobrs_mol_pct > 0:
        # 2.1 mmol PEGDA = 4.2 mmol acrylate groups
        bu_mmol = round(4.2 * (buobrs_mol_pct / 100.0), 4)
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="BuOBrs",
                    raw_name_in_paper="butyl-4-bromobenzenesulfonate (BuOBrs)",
                    smiles="CCCCOS(=O)(=O)c1ccc(Br)cc1",
                    functionality=1.0,
                    is_custom_synthesized=True,
                    molecular_weight_g_mol=293.18,
                    provenance=exp,
                ),
                amount=bu_mmol,
                unit=FeedUnit.MMOL,
                provenance=exp,
            )
        )
    if il_name is not None:
        comps.append(
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name=f"{il_name} ionic liquid (ionogel phase)",
                amount=50.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=_p(EvidenceModality.MAIN_TABLE, "Table 3", f"50 wt% {il_name} ionic liquid"),
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "PTE & PTE-BuOBrs1/2/5 DSC Tg, DMA Talpha, Young's modulus, elongation, extractable content")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Stress relaxation Arrhenius Ea (73.6 and 60.6 kJ/mol) and Tv")
    t3 = _p(EvidenceModality.MAIN_TABLE, "Table 3", "PTE-BuOBrs-IL ionogels (50 wt% EMIM TFSI / EMIM triflate) DSC Tg, DMA Talpha, modulus, elongation")
    s_dyn = _p(EvidenceModality.MAIN_TEXT, "Results - Dynamic behavior of the ionogels", "Transalkylation Ea = 119.0 kJ/mol (TFSI50) and 96.0 kJ/mol (Trif50)")

    pte = FormulationRecord(
        sample_id="PTE",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.NONE],
        is_crosslinked=True,
        components=_pte_components(0.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=96.4, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-44.7, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-30.0, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.7, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=90.0, std_dev=11.0, unit="%", provenance=t1),
                ],
                provenance=t1,
            )
        ],
        notes="Permanent non-dynamic polythioether control (0 mol% BuOBrs; no healing at 140 C 2 h).",
    )

    bu1 = FormulationRecord(
        sample_id="PTE-BuOBrs1",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.IONIC_INTERACTION],
        is_crosslinked=True,
        components=_pte_components(1.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=96.2, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-44.5, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-25.6, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.3, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=71.0, std_dev=19.0, unit="%", provenance=t1),
                ],
                provenance=t1,
            )
        ],
        notes="1 mol% BuOBrs sulfonium S-transalkylation network (insufficient for full welding at 140 C 2 h).",
    )

    bu2 = FormulationRecord(
        sample_id="PTE-BuOBrs2",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.IONIC_INTERACTION],
        is_crosslinked=True,
        components=_pte_components(2.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=92.3, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-44.6, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-24.3, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.2, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=71.0, std_dev=1.0, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=73.6, unit="kJ/mol", provenance=t2),
                ],
                provenance=t1,
            )
        ],
        notes="2 mol% BuOBrs S-transalkylation vitrimer (Tv = 23 C; welds completely at 140 C 2 h).",
    )

    bu5 = FormulationRecord(
        sample_id="PTE-BuOBrs5",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.IONIC_INTERACTION],
        is_crosslinked=True,
        components=_pte_components(5.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=85.7, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-45.0, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-21.0, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.1, std_dev=0.2, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=53.0, std_dev=20.0, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=60.6, unit="kJ/mol", provenance=t2),
                ],
                provenance=t1,
            )
        ],
        notes="5 mol% BuOBrs S-transalkylation vitrimer (Tv = 1 C; fastest stress relaxation).",
    )

    tfsi50 = FormulationRecord(
        sample_id="PTE-BuOBrs2-TFSI50",
        material_scope=MaterialScope.HYDROGEL_OR_ORGANOGEL,
        dynamic_bonds=[DynamicBondType.IONIC_INTERACTION],
        is_crosslinked=True,
        components=_pte_components(2.0, il_name="EMIM TFSI"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-51.2, unit="C", provenance=t3),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-29.5, unit="C", provenance=t3),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=0.9, std_dev=0.0, unit="MPa", provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=55.0, std_dev=1.0, unit="%", provenance=t3),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=119.0, unit="kJ/mol", provenance=s_dyn),
                ],
                provenance=t3,
            )
        ],
        notes="OOD Ionogel (50 wt% EMIM TFSI liquid electrolyte); ionic conductivity 2.8e-4 S/cm at 25 C.",
    )

    trif50 = FormulationRecord(
        sample_id="PTE-BuOBrs2-Trif50",
        material_scope=MaterialScope.HYDROGEL_OR_ORGANOGEL,
        dynamic_bonds=[DynamicBondType.IONIC_INTERACTION],
        is_crosslinked=True,
        components=_pte_components(2.0, il_name="EMIM triflate"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-55.8, unit="C", provenance=t3),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-29.5, unit="C", provenance=t3),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=0.9, std_dev=0.1, unit="MPa", provenance=t3),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=33.0, std_dev=13.0, unit="%", provenance=t3),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=96.0, unit="kJ/mol", provenance=s_dyn),
                ],
                provenance=t3,
            )
        ],
        notes="OOD Ionogel (50 wt% EMIM triflate liquid electrolyte); ionic conductivity 3.2e-4 S/cm at 25 C.",
    )

    return PaperExtraction(
        paper_id="PMC9969235",
        doi="10.1039/d2ra06829j",
        title="Vitrimer ionogels towards sustainable solid-state electrolytes",
        year=2023,
        journal="RSC Advances",
        license="CC BY 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=[pte, bu1, bu2, bu5, tfsi50, trif50],
        annotator_notes=(
            "Mixed neat dry S-transalkylation polythioether vitrimers (PTE-BuOBrs1/2/5) + non-dynamic "
            "control (PTE) + 50 wt% ionic-liquid-swollen ionogels (HYDROGEL_OR_ORGANOGEL OOD scope). "
            "All DSC Tg, DMA Talpha, moduli, elongations, extractable contents, and Arrhenius Ea "
            "verified verbatim from main-text Tables 1-3."
        ),
    )
