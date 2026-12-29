"""Audited Gold Annotation — PFB-022 / PMC11701728 (Chemical Science 2025, 16, 2295-2306).

Primary source: Li, C.; Su, X.; Cao, C.; Li, X.; Zou, M.
"Chemodynamic covalent adaptable network-induced robust, self-healing, and degradable
fluorescent elastomers for multicolor information encryption."
Chem. Sci. 2025, 16(5), 2295-2306.
DOI: 10.1039/d4sc06855f | License: CC BY-NC 3.0.

Audit notes (verified verbatim against PMC main text; exact molar ratios in SI Table S1):
- Dual dynamic covalent elastomer series (`PICPU`, `PICB0.25PU`, `PICB0.5PU`, `PICB1.0PU`,
  plus controls `PCL-IPDI` and `PCL-IPDI-BDA`) combining PCL polyol + IPDI + bio-based
  curcumin chain extender (forming thermally dissociable **phenol-carbamate** bonds at ~70 C)
  crosslinked by 1,4-benzenediboronic acid (`BDA` / `BDBA`, forming dynamic **boronic ester**
  B-O bonds with curcumin's enol isomer).
- Multi-stimulus self-healing on `PICB1.0PU` explicitly contrasts dry RT 72 h (`15.33 MPa`,
  `45.83%`), **aqueous ethanol solvent-assisted** RT 72 h (`20.08 MPa`, `60.04%`,
  `StimulusType.SOLVENT_ASSISTED`), and thermal 70 C 24 h (`94.67%`).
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


def _picb_components(include_curcumin: bool, include_bda: bool, label: str) -> list[ComponentFeed]:
    s21 = _p(EvidenceModality.MAIN_TEXT, "Section 2.1", f"PCL + IPDI{' + curcumin' if include_curcumin else ''}{' + 1,4-benzenediboronic acid (BDA)' if include_bda else ''} ({label}; exact feeds in SI Table S1)")
    comps = [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PCL",
                raw_name_in_paper="polycaprolactone (PCL) polyol",
                repeat_unit_psmiles="[*]CCCCCC(=O)O[*]",
                end_group="OH",
                functionality=2.0,
                provenance=s21,
            ),
            provenance=s21,
        ),
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="isophorone diisocyanate (IPDI)",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=s21,
            ),
            provenance=s21,
        ),
    ]
    if include_curcumin:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="Curcumin",
                    raw_name_in_paper="curcumin",
                    smiles="COc1cc(/C=C/C(=O)CC(=O)/C=C/c2ccc(O)c(OC)c2)ccc1O",
                    functionality=2.0,
                    provenance=s21,
                ),
                provenance=s21,
            )
        )
    if include_bda:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="BDBA",
                    raw_name_in_paper="1,4-benzenediboronic acid (BDA)",
                    smiles="OB(O)c1ccc(B(O)O)cc1",
                    functionality=4.0,
                    provenance=s21,
                ),
                provenance=s21,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    s21 = _p(EvidenceModality.MAIN_TEXT, "Section 2.1", "PICPU: 0.10 MPa/2161.42%; PICB0.25: 9.35/1983.62%; PICB0.5: 16.07/1795.29%; PICB1.0: 33.44/1265.34%, Tg~-40 C, Td~283 C")
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2", "PICB1.0PU healed RT 72 h (15.33 MPa, 45.83%), EtOH/H2O RT 72 h (20.08 MPa, 60.04%), 70 C 24 h (94.67%)")

    picpu = FormulationRecord(
        sample_id="PICPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.PHENOL_CARBAMATE, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        components=_picb_components(True, False, "PICPU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.10, unit="MPa", provenance=s21),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=2161.42, std_dev=3.76, unit="%", provenance=s21),
                ],
                provenance=s21,
            )
        ],
        notes="Linear curcumin-extended PU without BDA boronic ester crosslinking.",
    )

    picb025 = FormulationRecord(
        sample_id="PICB0.25PU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.PHENOL_CARBAMATE, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=True,
        components=_picb_components(True, True, "PICB0.25PU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=9.35, std_dev=0.96, unit="MPa", provenance=s21),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1983.62, std_dev=95.69, unit="%", provenance=s21),
                ],
                provenance=s21,
            )
        ],
    )

    picb05 = FormulationRecord(
        sample_id="PICB0.5PU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.PHENOL_CARBAMATE, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=True,
        components=_picb_components(True, True, "PICB0.5PU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=16.07, std_dev=0.95, unit="MPa", provenance=s21),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1795.29, std_dev=142.21, unit="%", provenance=s21),
                ],
                provenance=s21,
            )
        ],
    )

    picb10 = FormulationRecord(
        sample_id="PICB1.0PU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.PHENOL_CARBAMATE, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=True,
        components=_picb_components(True, True, "PICB1.0PU"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=33.44, std_dev=1.49, unit="MPa", provenance=s21),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1265.34, std_dev=43.75, unit="%", provenance=s21),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-40.0, unit="C", provenance=s21),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=283.0, unit="C", provenance=s21),
                ],
                provenance=s21,
            ),
            TreatmentBranch(
                branch_id="heal_25C_72h_dry_c1",
                stimulus=StimulusType.ROOM_TEMPERATURE,
                temperature_C=25.0,
                duration_h=72.0,
                cycle_index=1,
                stimulus_detail="dry ambient healing without solvent treatment",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=15.33, unit="MPa", provenance=s22),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=45.83, unit="%", provenance=s22),
                ],
                provenance=s22,
            ),
            TreatmentBranch(
                branch_id="heal_25C_72h_EtOH_H2O_c1",
                stimulus=StimulusType.SOLVENT_ASSISTED,
                temperature_C=25.0,
                duration_h=72.0,
                cycle_index=1,
                stimulus_detail="fracture interface wetted with ethanol/water solution for 5 min, then healed 72 h at RT",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=20.08, unit="MPa", provenance=s22),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=60.04, unit="%", provenance=s22),
                ],
                provenance=s22,
            ),
            TreatmentBranch(
                branch_id="heal_70C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=70.0,
                duration_h=24.0,
                cycle_index=1,
                stimulus_detail="thermal activation of phenol-carbamate + B-O bond exchange at 70 C",
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=94.67, unit="%", provenance=s22),
                ],
                provenance=s22,
            ),
        ],
    )

    pcl_ipdi = FormulationRecord(
        sample_id="PCL-IPDI",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        components=_picb_components(False, False, "PCL-IPDI control"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=0.2, unit="MPa", provenance=s21),
                ],
                provenance=s21,
            )
        ],
        notes="Curcumin-free and BDA-free control polyurethane.",
    )

    pcl_ipdi_bda = FormulationRecord(
        sample_id="PCL-IPDI-BDA",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=True,
        components=_picb_components(False, True, "PCL-IPDI-BDA control"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=2.0, unit="MPa", provenance=s21),
                ],
                provenance=s21,
            )
        ],
        notes="Curcumin-free control with BDA (H-bonding and B-N coordination only).",
    )

    return PaperExtraction(
        paper_id="PMC11701728",
        doi="10.1039/d4sc06855f",
        title="Chemodynamic covalent adaptable network-induced robust, self-healing, and degradable fluorescent elastomers for multicolor information encryption",
        year=2025,
        journal="Chemical Science",
        license="CC BY-NC 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L3_multimodal_scheme_chart",
        formulations=[picpu, picb025, picb05, picb10, pcl_ipdi, pcl_ipdi_bda],
        annotator_notes=(
            "6 curcumin/boronic-acid chemodynamic PU formulations with dry RT, solvent-assisted "
            "(EtOH/H2O) RT, and 70 C thermal healing branches on PICB1.0PU. Exact monomer molar "
            "ratios and PCL Mn reside in SI Table S1."
        ),
    )
