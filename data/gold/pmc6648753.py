"""Audited Gold Annotation — PFB-005 / PMC6648753 (ACS Omega 2019, 4, 1703-1714).

Primary source: Zhang, M.; Zhao, F.; Luo, Y.
"Self-Healing Mechanism of Microcracks on Waterborne Polyurethane with Tunable Disulfide Bond
Contents." ACS Omega 2019 Jan 22; 4(1): 1703-1714.
DOI: 10.1021/acsomega.8b02923 | License: ACS AuthorChoice (Open Access).

Audit notes (verified verbatim against PMC main text Tables 1, 5, 6, 7):
- Complete 8-formulation Table 1 molar feed benchmark (`WPU-5`..`WPU-10`, high-MW `WPU-L`
  with PPG-2000, and non-dynamic disulfide-free control `WPU-C`) using `IPDI`, `PPG (1000/2000)`,
  `DMPA`, `BDO`, `HEDS`, `TEA_neutralizer`, and post-emulsification extender `EDA`.
- Stoichiometry nuance: Paper states R = 1.243, which equals the prepolymer index prior to
  EDA post-extension (`0.900 / (0.300 + 0.224 + 0.200) = 1.243`); total overall index
  including `EDA=0.166` is `0.900 / 0.890 = 1.011`.
- Table 5 provides DMA soft-segment Tg1 (-18.18 to -22.14 C) for `WPU-5`..`WPU-10`; Table 6
  provides full 3-temperature (70, 75, 80 C, 20 min) dual stress & strain healing efficiencies
  across all 7 tested samples (21 healing branches!); Table 7 provides cohesive healing Ea
  (122.67 to 193.80 kJ/mol).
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


def _shwpu_components(sid: str, ppg_mol: float, ppg_mn: float, bdo_mol: float, heds_mol: float) -> list[ComponentFeed]:
    t1 = _p(EvidenceModality.MAIN_TABLE, f"Table 1 ({sid})", f"PPG({int(ppg_mn)}) {ppg_mol}, IPDI 0.900, DMPA 0.224, BDO {bdo_mol}, HEDS {heds_mol}, TEA 0.224, EDA 0.166 mol")
    comps = [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PPG",
                raw_name_in_paper=f"PPG (Mn = {int(ppg_mn)})",
                repeat_unit_psmiles="[*]CC(C)O[*]",
                end_group="OH",
                mn_g_mol=ppg_mn,
                functionality=2.0,
                provenance=t1,
            ),
            amount=ppg_mol,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=t1,
            ),
            amount=0.900,
            unit=FeedUnit.MOL_RATIO,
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
            amount=0.224,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CATALYST,
            monomer=MonomerSpec(
                canonical_id="TEA_neutralizer",
                raw_name_in_paper="triethylamine (TEA)",
                smiles="CCN(CC)CC",
                functionality=0.0,
                provenance=t1,
            ),
            amount=0.224,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
        ComponentFeed(
            role=ComponentRole.CHAIN_EXTENDER,
            monomer=MonomerSpec(
                canonical_id="EDA",
                raw_name_in_paper="ethylenediamine (EDA)",
                smiles="NCCN",
                functionality=2.0,
                provenance=t1,
            ),
            amount=0.166,
            unit=FeedUnit.MOL_RATIO,
            provenance=t1,
        ),
    ]
    if bdo_mol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="BDO",
                    raw_name_in_paper="1,4-butylene glycol (BDO)",
                    smiles="OCCCCO",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=bdo_mol,
                unit=FeedUnit.MOL_RATIO,
                provenance=t1,
            )
        )
    if heds_mol > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="HEDS",
                    raw_name_in_paper="2-hydroxyethyl disulfide (HEDS)",
                    smiles="OCCSSCCO",
                    functionality=2.0,
                    provenance=t1,
                ),
                amount=heds_mol,
                unit=FeedUnit.MOL_RATIO,
                provenance=t1,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    t5 = _p(EvidenceModality.MAIN_TABLE, "Table 5", "DMTA tan delta soft-segment Tg1 (and hard-segment Tg2)")
    t6 = _p(EvidenceModality.MAIN_TABLE, "Table 6", "Self-healing efficiencies (stress & strain) after 20 min at 70, 75, and 80 C (100 mm/min)")
    t7 = _p(EvidenceModality.MAIN_TABLE, "Table 7", "Cohesive healing activation energy Ea from crack-closure kinetics")
    dsc_p = _p(EvidenceModality.MAIN_TEXT, "Results - Glass-Transition Temperatures", "WPU-8 DSC soft-segment Tg1 = -33.0 C")
    heal_dur_h = round(20.0 / 60.0, 4)

    table6_data = {
        "WPU-5": ((47.14, 42.30), (30.90, 11.96), (27.96, 7.69)),
        "WPU-6": ((72.84, 74.61), (67.31, 71.18), (64.79, 71.21)),
        "WPU-7": ((93.41, 90.60), (89.82, 82.25), (88.75, 83.32)),
        "WPU-8": ((100.00, 100.00), (100.00, 103.94), (94.56, 97.14)),
        "WPU-9": ((89.61, 96.98), (97.92, 101.04), (57.61, 57.93)),
        "WPU-10": ((98.95, 94.45), (91.76, 92.56), (88.27, 87.44)),
        "WPU-C": ((84.36, 71.14), (66.65, 64.67), (69.90, 63.66)),
    }
    tg1_dma = {"WPU-5": -20.90, "WPU-6": -20.87, "WPU-7": -18.77, "WPU-8": -18.18, "WPU-9": -22.02, "WPU-10": -22.14}
    ea_coh = {"WPU-5": 193.80, "WPU-6": 152.80, "WPU-7": 134.78, "WPU-8": 122.67, "WPU-9": 144.54, "WPU-10": 156.47}

    specs = [
        ("WPU-5", 0.300, 1000.0, 0.100, 0.100, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-6", 0.300, 1000.0, 0.080, 0.120, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-7", 0.300, 1000.0, 0.060, 0.140, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-8", 0.300, 1000.0, 0.040, 0.160, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-9", 0.300, 1000.0, 0.020, 0.180, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-10", 0.300, 1000.0, 0.000, 0.200, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-L", 0.600, 2000.0, 0.000, 0.200, MaterialScope.NEAT_DYNAMIC_POLYMER, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND]),
        ("WPU-C", 0.300, 1000.0, 0.200, 0.000, MaterialScope.NON_DYNAMIC_CONTROL, [DynamicBondType.HYDROGEN_BOND]),
    ]

    forms = []
    for sid, ppg_m, ppg_mn, bdo_m, heds_m, scope, db in specs:
        branches = []
        pristine_meas = []
        if sid in tg1_dma:
            pristine_meas.append(Measurement(kind=MeasurementKind.TG_DMA_C, value=tg1_dma[sid], unit="C", provenance=t5))
        if sid == "WPU-8":
            pristine_meas.append(Measurement(kind=MeasurementKind.TG_DSC_C, value=-33.0, unit="C", provenance=dsc_p))
        if sid in ea_coh:
            pristine_meas.append(Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=ea_coh[sid], unit="kJ/mol", provenance=t7))
        if pristine_meas:
            branches.append(
                TreatmentBranch(
                    branch_id="pristine",
                    stimulus=StimulusType.NONE_PRISTINE,
                    cycle_index=0,
                    measurements=pristine_meas,
                    provenance=t5,
                )
            )
        if sid in table6_data:
            for temp_c, (eff_s, eff_e) in zip((70.0, 75.0, 80.0), table6_data[sid]):
                branches.append(
                    TreatmentBranch(
                        branch_id=f"heal_{int(temp_c)}C_20min_c1",
                        stimulus=StimulusType.THERMAL,
                        temperature_C=temp_c,
                        duration_h=heal_dur_h,
                        cycle_index=1,
                        stimulus_detail="300 um microcrack heated 20 min, rested 24 h at RT",
                        measurements=[
                            Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=eff_s, unit="%", provenance=t6),
                            Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=eff_e, unit="%", provenance=t6),
                        ],
                        provenance=t6,
                    )
                )

        forms.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=scope,
                dynamic_bonds=db,
                is_waterborne=True,
                is_crosslinked=False,
                synthesis_temp_C=85.0,
                components=_shwpu_components(sid, ppg_m, ppg_mn, bdo_m, heds_m),
                branches=branches,
                notes=(
                    "High-MW PPG-2000 reference emulsion (Mn = 31372 g/mol) used for GPC disulfide exchange kinetics (Ea_ex = 20.42 kJ/mol)."
                    if sid == "WPU-L"
                    else "Prepolymer R=1.243 prior to EDA post-extension; overall r=1.011 including 0.166 mol EDA."
                ),
            )
        )

    return PaperExtraction(
        paper_id="PMC6648753",
        doi="10.1021/acsomega.8b02923",
        title="Self-Healing Mechanism of Microcracks on Waterborne Polyurethane with Tunable Disulfide Bond Contents",
        year=2019,
        journal="ACS Omega",
        license="ACS AuthorChoice OA",
        has_si=False,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=forms,
        annotator_notes=(
            "Complete 8-formulation Table 1 molar table + Table 5 DMA Tg + Table 6 multi-temperature "
            "(70/75/80 C) dual stress/strain healing matrix + Table 7 cohesive Ea. Disulfide exchange "
            "Ea from mixed WPU-10/WPU-L GPC kinetics = 20.42 kJ/mol."
        ),
    )
