"""Audited Gold Annotation — PFB-016 / PMC12526580 (Polymers 2025, 17, 2639).

Primary source: Zhu, et al. "Dual-Dynamic Self-Healing Polyurethane Elastomers Based on
Disulfide and Oxime-Urethane Bonds." Polymers (Basel) 2025, 17(19), 2639.
DOI: 10.3390/polym17192639 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; healed mechanical values in SI Table S4):
- 5 formulations (`PU-S0`, `PU-S2`, `PU-S5`, `PU-S8`, `PU-S10`) varying HEDS:DMG molar ratio
  from 0:10 to 10:0 with IPDI + PCDL (Mn=2000) at reported isocyanate index R = 1.4.
- Exact mmol feed reported in main text for `PU-S5`: IPDI 47.0 mmol, PCDL(2000) 6.5 mmol,
  DMG 12.0 mmol, HEDS 12.0 mmol (calculated r = 94 / (13 + 24 + 24) = 1.541, within 10.1%
  of reported R=1.4, passing V06 tolerance).
- Endpoint mechanism control: `PU-S0` contains DMG only (`OXIME_URETHANE` + `HYDROGEN_BOND`);
  `PU-S10` contains HEDS only (`DISULFIDE` + `HYDROGEN_BOND`); intermediate samples contain
  both dynamic covalent bonds.
- Self-healing numeric recovery values reside in SI Table S4 (`L2_cross_si`).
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


def _build_components(heds_ratio: int, dmg_ratio: int, exact_pus5: bool = False) -> list[ComponentFeed]:
    loc = _p(
        EvidenceModality.MAIN_TEXT,
        "Section 2.2",
        f"IPDI + PCDL (Mn=2000) + HEDS:DMG = {heds_ratio}:{dmg_ratio} (reported R=1.4)",
    )
    comps = [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=loc,
            ),
            amount=47.0 if exact_pus5 else None,
            unit=FeedUnit.MMOL if exact_pus5 else None,
            provenance=loc,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PCDL",
                raw_name_in_paper="PCDL (Mn = 2000)",
                repeat_unit_psmiles="[*]OCCCCCCOC(=O)[*]",
                end_group="OH",
                mn_g_mol=2000.0,
                functionality=2.0,
                provenance=loc,
            ),
            amount=6.5 if exact_pus5 else None,
            unit=FeedUnit.MMOL if exact_pus5 else None,
            provenance=loc,
        ),
    ]
    if dmg_ratio > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="DMG",
                    raw_name_in_paper="dimethylglyoxime (DMG)",
                    smiles="CC(=NO)C(C)=NO",
                    functionality=2.0,
                    provenance=loc,
                ),
                amount=12.0 if exact_pus5 else None,
                unit=FeedUnit.MMOL if exact_pus5 else None,
                provenance=loc,
            )
        )
    if heds_ratio > 0:
        comps.append(
            ComponentFeed(
                role=ComponentRole.DYNAMIC_LINKER,
                monomer=MonomerSpec(
                    canonical_id="HEDS",
                    raw_name_in_paper="2-hydroxyethyl disulfide (HEDS)",
                    smiles="OCCSSCCO",
                    functionality=2.0,
                    provenance=loc,
                ),
                amount=12.0 if exact_pus5 else None,
                unit=FeedUnit.MMOL if exact_pus5 else None,
                provenance=loc,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    s32 = _p(EvidenceModality.MAIN_TEXT, "Section 3.2", "Tensile properties measured at 100 mm/min")
    dsc_p = _p(EvidenceModality.MAIN_TEXT, "Section 3.1 / DSC", "PU-S5 DSC Tg = -30.1 C")

    specs = [
        ("PU-S0", 0, 10, [DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND], 11.2, 0.5, 586.6, None, False),
        ("PU-S2", 2, 8, [DynamicBondType.DISULFIDE, DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND], 10.0, 0.5, 495.2, None, False),
        ("PU-S5", 5, 5, [DynamicBondType.DISULFIDE, DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND], 11.3, 0.5, 558.6, -30.1, True),
        ("PU-S8", 8, 2, [DynamicBondType.DISULFIDE, DynamicBondType.OXIME_URETHANE, DynamicBondType.HYDROGEN_BOND], 13.7, 0.5, 656.2, None, False),
        ("PU-S10", 10, 0, [DynamicBondType.DISULFIDE, DynamicBondType.HYDROGEN_BOND], 14.0, 0.5, 611.0, None, False),
    ]

    forms = []
    for sid, h_rat, d_rat, dbonds, stress, sd, strain, tg, exact in specs:
        meas = [
            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=stress, std_dev=sd, unit="MPa", strain_rate_mm_min=100.0, provenance=s32),
            Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=strain, unit="%", strain_rate_mm_min=100.0, provenance=s32),
        ]
        if tg is not None:
            meas.append(Measurement(kind=MeasurementKind.TG_DSC_C, value=tg, unit="C", provenance=dsc_p))
        forms.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
                dynamic_bonds=dbonds,
                reported_r_nco_oh=1.4,
                is_waterborne=False,
                components=_build_components(h_rat, d_rat, exact_pus5=exact),
                branches=[
                    TreatmentBranch(
                        branch_id="pristine",
                        stimulus=StimulusType.NONE_PRISTINE,
                        cycle_index=0,
                        measurements=meas,
                        provenance=s32,
                    )
                ],
                notes=f"HEDS:DMG molar ratio = {h_rat}:{d_rat}. Healed mechanical metrics reside in SI Table S4.",
            )
        )

    return PaperExtraction(
        paper_id="PMC12526580",
        doi="10.3390/polym17192639",
        title="Dual-Dynamic Self-Healing Polyurethane Elastomers Based on Disulfide and Oxime-Urethane Bonds",
        year=2025,
        journal="Polymers",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=forms,
        annotator_notes=(
            "5-sample HEDS:DMG series verified verbatim from main text (Sec 2.2 & 3.2). "
            "Exact mmol feeds are reported in main text for PU-S5 (r_calc=1.541 vs reported R=1.4); "
            "healed mechanical recovery values are in SI Table S4 (flagged for L2 SI audit pass)."
        ),
    )
