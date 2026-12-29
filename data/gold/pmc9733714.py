"""Audited Gold Annotation — PFB-009 / PMC9733714 (RSC Advances 2022, 12, 34818-34828).

Primary source: Shi, X.; Wang, J.; Zhang, S.; Liu, X. "Preparation and properties of
water-assisted self-healing waterborne polyurethane based on dynamic boric acid ester
bonds and multiple hydrogen bonds." RSC Adv. 2022, 12(54), 34818-34828.
DOI: 10.1039/d2ra07000f | License: CC BY 3.0.

Audit notes (verified verbatim against PMC main text; SI Table S2 holds full pristine series):
- Table 1 reports exact mmol feeds for all 7 WPU samples (`IP-DAP50-BA0-WPU` through
  `IP-DAP0-BA50-WPU`): IPDI = 75.00 mmol, PTMG (Mn=2000) = 24.00 mmol, DMPA = 26.00 mmol,
  TEA (neutralizer, f=0) = 26.00 mmol, and varying 2,6-diaminopyridine (DAP, f=2) + boric
  acid (BA, f=3) keeping exact stoichiometric r(NCO/(OH+NH2)) = 1.000 across all 7 samples!
- Note chemical disambiguation: `DAP` in this paper is 2,6-diaminopyridine (`DAPy`,
  `Nc1cccc(N)n1`), NOT 3-dimethylamino-1,2-propanediol (which is also abbreviated `DAP` in
  PMC13299447). `TEA` is triethylamine neutralizer (f=0), NOT triethanolamine crosslinker.
- Multi-condition healing branches include dry thermal healing (60 C 36 h, 80 C 40 h) AND
  water-assisted thermal healing (80 C 36 h) for `IP-DAP40-BA10-WPU`, with separate stress
  and strain healing efficiencies verified against pristine values (V08 <= 2.4 pp).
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


def _components(dap_mmol: float, ba_mmol: float, row_label: str) -> list[ComponentFeed]:
    t1 = _p(EvidenceModality.MAIN_TABLE, f"Table 1 ({row_label})", f"IPDI 75, PTMG2000 24, DMPA 26, TEA 26, DAP {dap_mmol}, BA {ba_mmol} mmol")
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
            amount=75.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMG (Mn = 2000)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=2000.0,
                functionality=2.0,
                provenance=t1,
            ),
            amount=24.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMPA",
                raw_name_in_paper="DMPA",
                smiles="CC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=t1,
            ),
            amount=26.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CATALYST,
            monomer=MonomerSpec(
                canonical_id="TEA_neutralizer",
                raw_name_in_paper="TEA (triethylamine)",
                smiles="CCN(CC)CC",
                functionality=0.0,
                provenance=t1,
            ),
            amount=26.0,
            unit=FeedUnit.MMOL,
            provenance=t1,
        ),
    ]
    if dap_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="DAPy",
                    raw_name_in_paper="2,6-diaminopyridine (DAP)",
                    smiles="Nc1cccc(N)n1",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=dap_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    if ba_mmol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="BoricAcid",
                    raw_name_in_paper="boric acid (BA)",
                    smiles="OB(O)O",
                    functionality=3.0,
                    provenance=t1,
                ),
                amount=ba_mmol,
                unit=FeedUnit.MMOL,
                provenance=t1,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    mech_p = _p(EvidenceModality.MAIN_TEXT, "Results - Mechanical properties", "Tensile rate 50 mm/min (GB/T13022-91)")
    dma_p = _p(EvidenceModality.MAIN_TEXT, "Results - DMA analysis", "DMA Tg from tan delta peak")
    heal_p = _p(EvidenceModality.MAIN_TEXT, "Results - Self-healing performance", "Healed at 60 C 36 h, 80 C 40 h, or water-assisted 80 C 36 h")

    s50_0 = FormulationRecord(
        sample_id="IP-DAP50-BA0-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=False,
        components=_components(25.00, 0.00, "IP-DAP50-BA0-WPU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=18.89, std_dev=0.92, unit="MPa", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=898.16, std_dev=46.32, unit="%", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=54.82, std_dev=1.93, unit="MJ/m^3", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-54.47, unit="C", provenance=dma_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_60C_36h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=36.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=5.63, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_40h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=40.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=7.32, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=38.61, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
        notes="Boric-acid-free H-bond control sample (BA = 0 mmol).",
    )

    s45_5 = FormulationRecord(
        sample_id="IP-DAP45-BA5-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(22.50, 1.67, "IP-DAP45-BA5-WPU"),
        branches=[],
        notes="Pristine mechanical properties reside in SI Table S2.",
    )

    s40_10 = FormulationRecord(
        sample_id="IP-DAP40-BA10-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(19.98, 3.33, "IP-DAP40-BA10-WPU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=23.88, std_dev=0.69, unit="MPa", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=857.98, std_dev=26.88, unit="%", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=73.91, std_dev=1.29, unit="MJ/m^3", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-55.15, unit="C", provenance=dma_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_60C_36h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=36.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=9.41, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=72.30, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_40h_dry_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=40.0,
                cycle_index=1,
                stimulus_detail="dry thermal healing",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=21.26, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=679.52, unit="%", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=89.07, unit="%", provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=79.02, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_36h_water_c1",
                stimulus=StimulusType.WATER_OR_MOISTURE,
                temperature_C=80.0,
                duration_h=36.0,
                cycle_index=1,
                stimulus_detail="water-assisted thermal healing at 80 C",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=21.67, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=787.29, unit="%", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=90.74, unit="%", provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=91.29, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
    )

    s35_15 = FormulationRecord(
        sample_id="IP-DAP35-BA15-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(17.50, 5.00, "IP-DAP35-BA15-WPU"),
        branches=[],
        notes="Pristine mechanical properties reside in SI Table S2.",
    )

    s30_20 = FormulationRecord(
        sample_id="IP-DAP30-BA20-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(15.00, 6.67, "IP-DAP30-BA20-WPU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=30.78, std_dev=1.56, unit="MPa", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=930.12, std_dev=48.54, unit="%", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=92.74, std_dev=2.42, unit="MJ/m^3", strain_rate_mm_min=50.0, provenance=mech_p),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-53.46, unit="C", provenance=dma_p),
                ],
                provenance=mech_p,
            ),
            TreatmentBranch(
                branch_id="heal_60C_36h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=60.0,
                duration_h=36.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=9.46, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                ],
                provenance=heal_p,
            ),
            TreatmentBranch(
                branch_id="heal_80C_40h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=40.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=17.34, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=627.76, unit="%", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=56.33, unit="%", provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=69.85, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
    )

    s25_25 = FormulationRecord(
        sample_id="IP-DAP25-BA25-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(12.50, 8.33, "IP-DAP25-BA25-WPU"),
        branches=[
            TreatmentBranch(
                branch_id="heal_80C_40h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=40.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=8.73, unit="MPa", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=422.70, unit="%", strain_rate_mm_min=50.0, provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=36.74, unit="%", provenance=heal_p),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=55.12, unit="%", provenance=heal_p),
                ],
                provenance=heal_p,
            ),
        ],
        notes="Pristine tensile values reside in SI Table S2; healed values reported in main text.",
    )

    s0_50 = FormulationRecord(
        sample_id="IP-DAP0-BA50-WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        reported_r_nco_oh=1.0,
        is_waterborne=True,
        is_crosslinked=True,
        components=_components(0.00, 16.67, "IP-DAP0-BA50-WPU"),
        branches=[],
        notes="Poor film-forming ability due to excessive boric acid crosslinking; excluded from tensile testing.",
    )

    return PaperExtraction(
        paper_id="PMC9733714",
        doi="10.1039/d2ra07000f",
        title="Preparation and properties of water-assisted self-healing waterborne polyurethane based on dynamic boric acid ester bonds and multiple hydrogen bonds",
        year=2022,
        journal="RSC Advances",
        license="CC BY 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[s50_0, s45_5, s40_10, s35_15, s30_20, s25_25, s0_50],
        annotator_notes=(
            "Complete 7-formulation mmol table verified verbatim from main-text Table 1 (all r=1.000). "
            "Pristine mechanical values for IP-DAP45-BA5-WPU, IP-DAP35-BA15-WPU, and IP-DAP25-BA25-WPU "
            "reside in SI Table S2 and are left empty pending human SI PDF audit pass."
        ),
    )
