"""Audited Gold Annotation — PFB-020 / PMC11851271 (RSC Advances 2025, 15, 6231-6240).

Primary source: Zhang, W.; Ren, M.; Chen, M.; Wu, L. "Tough and self-healing waterborne
polyurethane elastomers via hydrogen bonds and oxime-carbamate design for wearable flexible
strain sensors." RSC Adv. 2025, 15(8), 6231-6240.
DOI: 10.1039/d4ra09084e | License: CC BY-NC 3.0.

Audit notes (verified verbatim against PMC main text; SI Table S1 pending PDF verification):
- MIXED NEAT + COMPOSITE PAPER: Tests neat oxime-carbamate/H-bond waterborne polyurethane
  elastomers (D10A0WPU, D8A2WPU, D6A4WPU; full series feed table in SI Table S1) AND
  CNT-filled conductive composites (D8A2WPU-CNT-10%, D8A2WPU-CNT-15%, D8A2WPU-CNT-20%).
- Pipelines MUST classify D10A0WPU/D8A2WPU/D6A4WPU as NEAT_DYNAMIC_POLYMER while isolating
  D8A2WPU-CNT-* as NANOCOMPOSITE_OR_FILLED.
- Dual healing efficiency protocols reported in Sec 3.6: separate stress-based and strain-based
  healing efficiencies at 80 C for 24 h (D8A2WPU: 90.1% stress / 86.6% strain; D6A4WPU: 76.5%
  stress / 95.5% strain).
- Note: Full DMG/AGM molar quantities for all DxAyWPU compositions reside in SI PDF Table S1
  (RA-015-D4RA09084E-s001.pdf), flagged for L2 SI sign-off pass.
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


def _neat_components(include_agm: bool, include_d8a2_mmol: bool = False) -> list[ComponentFeed]:
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2", "PTMEG 30.0 g (30 mmol), IPDI 17.2 g (77.4 mmol), DMG 2.75 g (23.7 mmol), DMPA 4.03 g, TEA 3.0 g, AGM")
    comps = [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=s22,
            ),
            amount=77.4 if include_d8a2_mmol else None,
            unit=FeedUnit.MMOL if include_d8a2_mmol else None,
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG (Mn = 1000 g/mol)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=1000.0,
                functionality=2.0,
                provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.1", "PTMEG, Mn = 1000 g mol-1"),
            ),
            amount=30.0 if include_d8a2_mmol else None,
            unit=FeedUnit.MMOL if include_d8a2_mmol else None,
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="DMG",
                raw_name_in_paper="dimethylglyoxime (DMG)",
                smiles="CC(=NO)C(C)=NO",
                functionality=2.0,
                provenance=s22,
            ),
            amount=23.7 if include_d8a2_mmol else None,
            unit=FeedUnit.MMOL if include_d8a2_mmol else None,
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.HYDROPHILIC_MONOMER,
            monomer=MonomerSpec(
                canonical_id="DMPA",
                raw_name_in_paper="DMPA",
                smiles="CC(CO)(CO)C(=O)O",
                functionality=2.0,
                provenance=s22,
            ),
            amount=30.0 if include_d8a2_mmol else None,  # 4.03 g / 134.13 g/mol = 30.05 mmol
            unit=FeedUnit.MMOL if include_d8a2_mmol else None,
            provenance=s22,
        ),
        ComponentFeed(
            role=ComponentRole.CATALYST,
            monomer=MonomerSpec(
                canonical_id="TEA_neutralizer",
                raw_name_in_paper="triethylamine (TEA)",
                smiles="CCN(CC)CC",
                functionality=0.0,
                provenance=s22,
            ),
            amount=29.6 if include_d8a2_mmol else None,  # 3.0 g / 101.19 g/mol
            unit=FeedUnit.MMOL if include_d8a2_mmol else None,
            provenance=s22,
        ),
    ]
    if include_agm:
        comps.append(
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="AGM",
                    raw_name_in_paper="6-methyl-1,3,5-triazine-2,4-diamine (AGM)",
                    smiles="Cc1nc(N)nc(N)n1",
                    functionality=2.0,
                    provenance=s22,
                ),
                amount=None,  # Exact AGM mmol in SI Table S1
                unit=None,
                provenance=_p(EvidenceModality.SI_TABLE, "SI Table S1", "AGM molar feed in Table S1"),
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    s33 = _p(EvidenceModality.MAIN_TEXT, "Section 3.3", "Td5% = 245, 239, 233 C; DSC Tg ~ -50 C")
    s34 = _p(EvidenceModality.MAIN_TEXT, "Section 3.4", "Mechanical properties at 50 mm/min")
    s36 = _p(EvidenceModality.MAIN_TEXT, "Section 3.6", "Repaired at 80 C for 24 h")
    s37 = _p(EvidenceModality.MAIN_TEXT, "Section 3.7", "D8A2WPU-CNT composite conductor with 10/15/20% CNT")

    d10a0 = FormulationRecord(
        sample_id="D10A0WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
        is_waterborne=True,
        synthesis_temp_C=80.0,
        components=_neat_components(include_agm=False),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=11.65, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=1119.0, unit="%", strain_rate_mm_min=50.0, provenance=s34),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=245.0, unit="C", provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-50.0, unit="C", provenance=s33),
                ],
                provenance=s34,
            ),
        ],
    )

    d8a2 = FormulationRecord(
        sample_id="D8A2WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
        is_waterborne=True,
        synthesis_temp_C=80.0,
        components=_neat_components(include_agm=True, include_d8a2_mmol=True),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=33.04, unit="MPa", strain_rate_mm_min=50.0, provenance=s34),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=954.79, unit="%", strain_rate_mm_min=50.0, provenance=s34),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=90.66, unit="MJ/m^3", strain_rate_mm_min=50.0, provenance=s34),
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=239.0, unit="C", provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-50.0, unit="C", provenance=s33),
                ],
                provenance=s34,
            ),
            TreatmentBranch(
                branch_id="heal_80C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=90.1, unit="%", provenance=s36),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=86.6, unit="%", provenance=s36),
                ],
                provenance=s36,
            ),
        ],
    )

    d6a4 = FormulationRecord(
        sample_id="D6A4WPU",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
        is_waterborne=True,
        synthesis_temp_C=80.0,
        components=_neat_components(include_agm=True),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TD_5PCT_C, value=233.0, unit="C", provenance=s33),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-50.0, unit="C", provenance=s33),
                ],
                provenance=s33,
            ),
            TreatmentBranch(
                branch_id="heal_80C_24h_c1",
                stimulus=StimulusType.THERMAL,
                temperature_C=80.0,
                duration_h=24.0,
                cycle_index=1,
                measurements=[
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=76.5, unit="%", provenance=s36),
                    Measurement(kind=MeasurementKind.HEALING_EFF_STRAIN_PCT, value=95.5, unit="%", provenance=s36),
                ],
                provenance=s36,
            ),
        ],
    )

    # Same-paper OOD CNT-filled conductive composite samples.
    #
    # Annotation fix (M3/M4 review, issue C): these samples previously carried ONLY the CNT
    # filler component and no polymer matrix at all, while still claiming two dynamic bonds.
    # Because a filler is a free-text name with no structure, the structure set was incomplete
    # and V04 could never verify the claim — it emitted 6 permanent
    # V04_DYNAMIC_BOND_UNVERIFIABLE warnings (oxime_urethane + hydrogen_bond x 3 samples).
    # The consequence was that these samples contributed almost no chemistry to the score:
    # beyond the scope label they were inert, so a pipeline could not be tested on whether it
    # misreads a filled system as neat.
    #
    # The samples are D8A2WPU-CNT-{10,15,20}%, i.e. the D8A2WPU matrix plus CNT, so the matrix
    # components are now carried over from the D8A2WPU neat formulation (Section 2.2 feed) and
    # the CNT filler is appended. V04 can now verify both dynamic bonds structurally, and the
    # scope label remains the discriminating signal.
    cnt_samples = []
    for cnt_pct in (10.0, 15.0, 20.0):
        cnt_samples.append(
            FormulationRecord(
                sample_id=f"D8A2WPU-CNT-{int(cnt_pct)}%",
                material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
                dynamic_bonds=[DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND],
                is_waterborne=True,
                components=[
                    *_neat_components(include_agm=True, include_d8a2_mmol=True),
                    ComponentFeed(
                        role=ComponentRole.FILLER_OR_NANOMATERIAL,
                        filler_name="CNT",
                        amount=cnt_pct,
                        unit=FeedUnit.WT_PERCENT,
                        provenance=s37,
                    ),
                ],
                branches=[],
                notes=(
                    "Filled conductive composite sensor based on the D8A2WPU matrix "
                    "(Section 2.2 feed) plus CNT at the stated wt%; OOD relative to neat "
                    "elastomers. Matrix components are carried over from D8A2WPU so that the "
                    "declared dynamic bonds are structurally verifiable."
                ),
            )
        )

    return PaperExtraction(
        paper_id="PMC11851271",
        doi="10.1039/d4ra09084e",
        title="Tough and self-healing waterborne polyurethane elastomers via hydrogen bonds and oxime-carbamate design for wearable flexible strain sensors",
        year=2025,
        journal="RSC Advances",
        license="CC BY-NC 3.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[d10a0, d8a2, d6a4, *cnt_samples],
        annotator_notes=(
            "Mixed neat + composite paper. Main-text verified subset; SI PDF (RA-015-D4RA09084E-s001.pdf, "
            "Table S1 & Fig S2-S4) contains complete molar ratios for the full DxAyWPU series (including "
            "D4A6WPU/D2A8WPU/D0A10WPU if present) and should be reconciled during human SI audit pass."
        ),
    )
