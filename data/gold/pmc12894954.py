"""Audited Gold Annotation — PFB-023 / PMC12894954 (Nature Communications 2026, 17, 1543).

Primary source: Kong, Q.; Tan, Y.; Zhang, K.; Zhang, H.; Zhu, T.; Wang, X.
"Dynamic decrosslinking enables self-healing, reprocessability, and upcycling in polyurethane
networks." Nat. Commun. 2026 Jan 6; 17: 1543.
DOI: 10.1038/s41467-025-68263-6 | License: CC BY-NC-ND 4.0.

Audit notes (verified verbatim against PMC main text):
- Hindered urea bond (`HINDERED_UREA`) dynamic crosslinked PU network (`PHD` = PTMEG2000 4 g +
  HMDI 1.2 g + diethanolamine `DEA` 0.14 g), directly contrasted with linear control (`PHP`
  using 1,5-pentanediol `PDO` 0.208 g) and permanent covalent control (`PHT` using
  triethanolamine `TEA` 0.199 g — confirming `TEA` as f=3 crosslinker here!).
- Includes amine-mediated decrosslinked thermoplastic derivatives (`PHD-HA` via n-hexylamine,
  tested via both solvent reconstruction and 120 C 10 MPa 2 h hot-press reconstruction; plus
  `PHD-HDA` via 1,6-hexanediamine) AND same-paper upcycled OOD composites (`PHD-HA/GF` glass
  fiber fabric composite at 355.1 MPa, and `PHD-HA/CNT5%`, `10%`, `15%` EMI shielding composites).
- Unit conversion checked: crosslink density Ve = 2.1 kmol m^-3 = 0.0021 mol cm^-3.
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


def _base_ptmeg_hmdi(loc: Provenance) -> list[ComponentFeed]:
    return [
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="PTMG",
                raw_name_in_paper="PTMEG2000 (Mn = 2000 g mol-1)",
                repeat_unit_psmiles="[*]CCCCO[*]",
                end_group="OH",
                mn_g_mol=2000.0,
                functionality=2.0,
                provenance=loc,
            ),
            amount=4.0,
            unit=FeedUnit.MASS_G,
            provenance=loc,
        ),
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="HMDI",
                raw_name_in_paper="dicyclohexylmethane 4,4'-diisocyanate (HMDI)",
                smiles="O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1",
                functionality=2.0,
                provenance=loc,
            ),
            amount=1.2,
            unit=FeedUnit.MASS_G,
            provenance=loc,
        ),
    ]


def build_gold() -> PaperExtraction:
    m_phd = _p(EvidenceModality.MAIN_TEXT, "Methods - Synthesis of PHD networks", "PTMEG2000 4 g, HMDI 1.2 g, DEA 0.14 g, DBTDL 0.02 g")
    m_ctrl = _p(EvidenceModality.MAIN_TEXT, "Methods - Synthesis of linear PHP polymers and PHT networks", "PTMEG2000 4 g, HMDI 1.2 g + PDO 0.208 g (PHP) or TEA 0.199 g (PHT)")
    r_mech = _p(EvidenceModality.MAIN_TEXT, "Results - Design and synthesis of sustainable PUNs", "PHD: 31.4 MPa, toughness 273.5 MJ/m^3, Ve 2.1 kmol/m^3")
    r_dyn = _p(EvidenceModality.MAIN_TEXT, "Results - Dynamic behaviors of sustainable PUNs", "Stress relaxation Ea = 157.8 kJ/mol")
    r_dec = _p(EvidenceModality.MAIN_TEXT, "Results - Decrosslinking of sustainable PUNs", "PHD Tg=-56.4 C; PHD-HA Tg=-50.2 C (solvent 24.7 MPa/209.8 MJ/m^3; hot-press 23.7 MPa/201.1 MJ/m^3); PHD-HDA Tg=-47.1 C")
    r_up = _p(EvidenceModality.MAIN_TEXT, "Results - Upcycling of decrosslinked PUNs", "PHD-HA/GF (30 wt% elastomer / 70 wt% GF): 355.1 MPa, 63.8 MJ/m^3; PHD-HA/CNT 5/10/15 wt%")

    phd_comps = _base_ptmeg_hmdi(m_phd) + [
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="DEA",
                raw_name_in_paper="diethanolamine (DEA)",
                smiles="OCCNCCO",
                functionality=3.0,
                provenance=m_phd,
            ),
            amount=0.14,
            unit=FeedUnit.MASS_G,
            provenance=m_phd,
        )
    ]

    phd = FormulationRecord(
        sample_id="PHD",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.HINDERED_UREA, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=True,
        synthesis_temp_C=80.0,
        components=phd_comps,
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=31.4, unit="MPa", provenance=r_mech),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=273.5, unit="MJ/m^3", provenance=r_mech),
                    Measurement(kind=MeasurementKind.CROSSLINK_DENSITY_MOL_CM3, value=0.0021, unit="mol/cm^3", provenance=r_mech),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=157.8, unit="kJ/mol", provenance=r_dyn),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-56.4, unit="C", provenance=r_dec),
                ],
                provenance=r_mech,
            ),
        ],
        notes="Heals surface scratches at 120 C 2 h and hot-press reprocesses at 120 C 10 MPa 2 h (curves in Fig 3f without text numerals).",
    )

    php = FormulationRecord(
        sample_id="PHP",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        synthesis_temp_C=80.0,
        components=_base_ptmeg_hmdi(m_ctrl) + [
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="PDO",
                    raw_name_in_paper="1,5-pentanediol (PDO)",
                    smiles="OCCCCCO",
                    functionality=2.0,
                    provenance=m_ctrl,
                ),
                amount=0.208,
                unit=FeedUnit.MASS_G,
                provenance=m_ctrl,
            )
        ],
        branches=[],
        notes="Linear thermoplastic PU control without HUB crosslinks.",
    )

    pht = FormulationRecord(
        sample_id="PHT",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.NONE],
        is_crosslinked=True,
        synthesis_temp_C=80.0,
        components=_base_ptmeg_hmdi(m_ctrl) + [
            ComponentFeed(
                role=ComponentRole.CROSSLINKER,
                monomer=MonomerSpec(
                    canonical_id="TEA",
                    raw_name_in_paper="triethanolamine (TEA)",
                    smiles="OCCN(CCO)CCO",
                    functionality=3.0,
                    provenance=m_ctrl,
                ),
                amount=0.199,
                unit=FeedUnit.MASS_G,
                provenance=m_ctrl,
            )
        ],
        branches=[],
        notes="Permanently covalently crosslinked PU control (cannot be thermally recycled).",
    )

    phd_ha = FormulationRecord(
        sample_id="PHD-HA",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.HINDERED_UREA, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        components=phd_comps + [
            ComponentFeed(
                role=ComponentRole.OTHER_MONOMER,
                monomer=MonomerSpec(
                    canonical_id="HA",
                    raw_name_in_paper="n-hexylamine (HA)",
                    smiles="CCCCCCN",
                    functionality=1.0,
                    provenance=r_dec,
                ),
                provenance=r_dec,
            )
        ],
        branches=[
            TreatmentBranch(
                branch_id="decrosslink_solvent_HA_c1",
                stimulus=StimulusType.SOLVENT_ASSISTED,
                cycle_index=1,
                stimulus_detail="0.1 M n-hexylamine in DMF solvent reconstruction",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=24.7, unit="MPa", provenance=r_dec),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=209.8, unit="MJ/m^3", provenance=r_dec),
                ],
                provenance=r_dec,
            ),
            TreatmentBranch(
                branch_id="decrosslink_hotpress_120C_2h_c1",
                stimulus=StimulusType.HOT_PRESS_REPROCESS,
                temperature_C=120.0,
                duration_h=2.0,
                cycle_index=1,
                stimulus_detail="HA-mediated hot pressing at 120 C, 10 MPa for 2 h",
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=23.7, unit="MPa", provenance=r_dec),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=201.1, unit="MJ/m^3", provenance=r_dec),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-50.2, unit="C", provenance=r_dec),
                ],
                provenance=r_dec,
            ),
        ],
        notes="Decrosslinked thermoplastic PU obtained by amine-HUB exchange with n-hexylamine.",
    )

    phd_hda = FormulationRecord(
        sample_id="PHD-HDA",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.HINDERED_UREA, DynamicBondType.HYDROGEN_BOND],
        is_crosslinked=False,
        components=phd_comps + [
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="HDA",
                    raw_name_in_paper="1,6-hexanediamine (HDA)",
                    smiles="NCCCCCCN",
                    functionality=2.0,
                    provenance=r_dec,
                ),
                provenance=r_dec,
            )
        ],
        branches=[
            TreatmentBranch(
                branch_id="decrosslink_hotpress_120C_2h_c1",
                stimulus=StimulusType.HOT_PRESS_REPROCESS,
                temperature_C=120.0,
                duration_h=2.0,
                cycle_index=1,
                stimulus_detail="HDA-mediated hot-press decrosslinking (Mn = 68.3 kg/mol)",
                measurements=[
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-47.1, unit="C", provenance=r_dec),
                ],
                provenance=r_dec,
            )
        ],
    )

    gf_comp = FormulationRecord(
        sample_id="PHD-HA/GF",
        material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
        dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
        components=[
            ComponentFeed(
                role=ComponentRole.FILLER_OR_NANOMATERIAL,
                filler_name="glass fiber",
                amount=70.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=r_up,
            )
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=355.1, unit="MPa", provenance=r_up),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=63.8, unit="MJ/m^3", provenance=r_up),
                ],
                provenance=r_up,
            )
        ],
        notes="Upcycled glass-fiber fabric composite (30 wt% PHD-HA / 70 wt% GF); OOD relative to neat elastomers.",
    )

    cnt_comps = [
        FormulationRecord(
            sample_id=f"PHD-HA/CNT{pct}%",
            material_scope=MaterialScope.NANOCOMPOSITE_OR_FILLED,
            dynamic_bonds=[DynamicBondType.HYDROGEN_BOND],
            components=[
                ComponentFeed(
                    role=ComponentRole.FILLER_OR_NANOMATERIAL,
                    filler_name="CNT",
                    amount=float(pct),
                    unit=FeedUnit.WT_PERCENT,
                    provenance=r_up,
                )
            ],
            branches=[],
            notes=f"Upcycled CNT EMI-shielding composite ({pct} wt% CNTs; 15% achieves 28.1 dB); OOD relative to neat elastomers.",
        )
        for pct in (5, 10, 15)
    ]

    return PaperExtraction(
        paper_id="PMC12894954",
        doi="10.1038/s41467-025-68263-6",
        title="Dynamic decrosslinking enables self-healing, reprocessability, and upcycling in polyurethane networks",
        year=2026,
        journal="Nature Communications",
        license="CC BY-NC-ND 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L3_multimodal_scheme_chart",
        formulations=[phd, php, pht, phd_ha, phd_hda, gf_comp, *cnt_comps],
        annotator_notes=(
            "Hindered urea bond (HUB) PU benchmark combining neat dynamic network (PHD), linear/permanent "
            "controls (PHP/PHT), amine-decrosslinked thermoplastics (PHD-HA/PHD-HDA), and same-paper "
            "OOD upcycled GF and CNT composites. Disambiguates TEA here as f=3 triethanolamine crosslinker."
        ),
    )
