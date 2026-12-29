"""Audited Gold Annotation — PFB-009 / PMC9042070 (RSC Advances 2021, 11, 32369-32375).

Primary source: Xia, M.; Zhang, Y.; Na, Q.; Guo, T.; Zhang, M.; Qi, Z.; Liu, N.; Yang, F.;
Luo, Y.; Yang, W. "Preparation and characterization of self-healing furan-terminated
polybutadiene (FTPB) based on Diels-Alder reaction." RSC Adv. 2021, 11(51), 32369-32375.
DOI: 10.1039/d1ra04732a | License: CC BY-NC 3.0 (RSC Advances Open Access).

Audit notes (verified verbatim against PMC full text):
- Four DA-crosslinked HTPB polyurethane-urea binder formulations: FTPB-DA1.5, FTPB-DA2,
  FTPB-DA2.5, FTPB-DA3 corresponding to NCO/OH molar ratios R = 1.5, 2.0, 2.5, 3.0.
- Monomer nuance: uses furfuryl amine (FAm, NCc1ccco1), NOT furfuryl alcohol (FA).
- HTPB OH value = 50.8 mg KOH/g with fn ≈ 2.3 (=> Mn ≈ 2540 g/mol).
- Explicit feed masses reported only for FTPB-DA2 in Sec 2.2-2.3 (IPDI 2 g, HTPB 12 g,
  FAm 0.874 g, BMI 1.612 g); R=1.5/2.5/3.0 feed masses not tabulated individually.
- Table 2 provides DMA tan delta Peak 1 (Tg via DMA, strictly disambiguated as TG_DMA_C).
- Healing protocol: two-step thermal treatment (120 C for 20 min r-DA + 60 C for 24 h DA).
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


def _build_components(include_masses: bool = False) -> list[ComponentFeed]:
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2-2.3", "IPDI 2 g, HTPB 12 g, FAm 0.874 g, BMI 1.612 g for FTPB-DA2")
    s21 = _p(EvidenceModality.MAIN_TEXT, "Section 2.1", "HTPB (50.8 mg KOH/g, fn ~ 2.3), FAm, BMI, IPDI")
    return [
        ComponentFeed(
            role=ComponentRole.ISOCYANATE,
            monomer=MonomerSpec(
                canonical_id="IPDI",
                raw_name_in_paper="IPDI",
                smiles="CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1",
                functionality=2.0,
                provenance=s21,
            ),
            amount=2.0 if include_masses else None,
            unit=FeedUnit.MASS_G if include_masses else None,
            provenance=s22 if include_masses else s21,
        ),
        ComponentFeed(
            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
            oligomer=OligomerSpec(
                canonical_id="HTPB",
                raw_name_in_paper="HTPB (50.8 mg KOH/g, fn ~ 2.3)",
                repeat_unit_psmiles="[*]CC=CC[*]",
                end_group="OH",
                mn_g_mol=2540.0,
                functionality=2.3,
                provenance=s21,
            ),
            amount=12.0 if include_masses else None,
            unit=FeedUnit.MASS_G if include_masses else None,
            provenance=s22 if include_masses else s21,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="FAm",
                raw_name_in_paper="furfuryl amine (FAm)",
                smiles="NCc1ccco1",
                functionality=1.0,
                provenance=s21,
            ),
            amount=0.874 if include_masses else None,
            unit=FeedUnit.MASS_G if include_masses else None,
            provenance=s22 if include_masses else s21,
        ),
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="BMI",
                raw_name_in_paper="1,1'-(methylenedi-1,4-phenylene) bismaleimide (BMI)",
                smiles="O=C1C=CC(=O)N1c1ccc(Cc2ccc(N3C(=O)C=CC3=O)cc2)cc1",
                functionality=2.0,
                provenance=s21,
            ),
            amount=1.612 if include_masses else None,
            unit=FeedUnit.MASS_G if include_masses else None,
            provenance=s22 if include_masses else s21,
        ),
    ]


def build_gold() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Self-healing efficiency of samples under different -NCO/-OH ratio (100 mm/min)")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "The peak temperature of tan delta (DMA Peak 1 = Tg)")

    specs = [
        ("FTPB-DA1.5", 1.5, 9.0, 7.8, 86.78, -65.5, False),
        ("FTPB-DA2", 2.0, 14.35, 13.25, 92.33, -61.8, True),
        ("FTPB-DA2.5", 2.5, 13.82, 11.97, 86.61, -56.3, False),
        ("FTPB-DA3", 3.0, 13.51, 8.59, 63.58, -56.3, False),
    ]

    formulations = []
    for sid, r_val, s0, sh, eta, tg_dma, has_mass in specs:
        formulations.append(
            FormulationRecord(
                sample_id=sid,
                material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
                dynamic_bonds=[DynamicBondType.DIELS_ALDER],
                reported_r_nco_oh=r_val,
                is_waterborne=False,
                is_crosslinked=True,
                synthesis_temp_C=80.0,
                components=_build_components(include_masses=has_mass),
                branches=[
                    TreatmentBranch(
                        branch_id="pristine",
                        stimulus=StimulusType.NONE_PRISTINE,
                        cycle_index=0,
                        measurements=[
                            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=s0, unit="MPa", strain_rate_mm_min=100.0, provenance=t1),
                            Measurement(kind=MeasurementKind.TG_DMA_C, value=tg_dma, unit="C", provenance=t2),
                        ],
                        provenance=t1,
                    ),
                    TreatmentBranch(
                        branch_id="heal_120C_20min_then_60C_24h_c1",
                        stimulus=StimulusType.THERMAL,
                        temperature_C=120.0,
                        duration_h=24.33,
                        cycle_index=1,
                        stimulus_detail="Two-step thermal DA healing: 120 C for 20 min (r-DA) then 60 C for 24 h (re-DA)",
                        measurements=[
                            Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=sh, unit="MPa", strain_rate_mm_min=100.0, provenance=t1),
                            Measurement(kind=MeasurementKind.HEALING_EFF_STRESS_PCT, value=eta, unit="%", provenance=t1),
                        ],
                        provenance=t1,
                    ),
                ],
            )
        )

    return PaperExtraction(
        paper_id="PMC9042070",
        doi="10.1039/d1ra04732a",
        title="Preparation and characterization of self-healing furan-terminated polybutadiene (FTPB) based on Diels-Alder reaction",
        year=2021,
        journal="RSC Advances",
        license="CC BY-NC 3.0",
        has_si=False,
        paper_level_ood=False,
        evidence_tier="L1_text_table",
        formulations=formulations,
        annotator_notes=(
            "Table 1 reports R=1.5 original=9 MPa, healed=7.8 MPa, eta=86.78% (exact 7.8/9=86.67%, "
            "within rounding). Elongation at break appears only as stress-strain curves in Fig 4-5 "
            "without tabulated numbers, so intentionally omitted rather than digitized."
        ),
    )
