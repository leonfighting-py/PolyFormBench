"""Audited Gold Annotation — PFB-013 / PMC10323645 (Advanced Science 2023, 10, 2300958).

Primary source: Yu, P.; Wang, H.; Li, T.; Wang, G.; Jia, Z.; Dong, X.; Xu, Y.; Ma, Q.;
Zhang, D.; Ding, H.; Yu, B. "Mechanically Robust, Recyclable, and Self-Healing Polyimine
Networks." Adv. Sci. (Weinh.) 2023 Apr 23; 10(19): 2300958.
DOI: 10.1002/advs.202300958 | License: CC BY 4.0.

Audit notes (verified verbatim against PMC main text; SI Table S1/S2 contain full molar feeds & thermal table):
- Non-polyurethane thermoset copolyimine vitrimer series (`CO-PIM-0`, `CO-PIM-25`, `CO-PIM-50`,
  `CO-PIM-75`) synthesized without catalyst from terephthalaldehyde (`TA`), bulky asymmetric
  aromatic diamine (`2,4-ODA`), fluorinated diamine (`6FAPB`), and trifunctional crosslinker `TREN`.
- `CO-PIM-0` contains NO `6FAPB` (0% fluorinated diamine); `CO-PIM-25/50/75` systematically
  increase `6FAPB` proportion relative to `2,4-ODA`.
- Main text reports exact gel contents (99.8%, 99.0%, 99.7%, 99.8%) and pristine tensile
  metrics at 2 mm/min (`CO-PIM-0`: 51.6 MPa, 1049.8 MPa modulus, 7.8%; `CO-PIM-25`: toughness
  2.50 MJ/m^3; `CO-PIM-50`: 62.9 MPa, 8.4%; `CO-PIM-75`: 62.5 MPa, 12.9%, 5.94 MJ/m^3).
- Internal paper discrepancy logged: Sec 2.2 reports `CO-PIM-50` tensile strength as 62.9 MPa
  whereas Sec 3 Conclusion cites 63.7 MPa; Sec 2.2 primary Results value (62.9 MPa) is used.
- Hot-press reprocessing (150 C, 10 min, 10 MPa) curves appear in Fig 7d-f without tabular
  main-text numbers (left unfabricated; flagged for SI/chart audit pass).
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


def _pim_components(include_6fapb: bool, label: str) -> list[ComponentFeed]:
    loc = _p(EvidenceModality.MAIN_TEXT, "Section 1 & Section 2.1 (Fig 1a)", f"TA + 2,4-ODA{' + 6FAPB' if include_6fapb else ''} + TREN ({label}; exact feeds in SI Table S1)")
    comps = [
        ComponentFeed(
            role=ComponentRole.DYNAMIC_LINKER,
            monomer=MonomerSpec(
                canonical_id="TA",
                raw_name_in_paper="terephthalaldehyde (TA)",
                smiles="O=Cc1ccc(C=O)cc1",
                functionality=2.0,
                provenance=loc,
            ),
            provenance=loc,
        ),
        ComponentFeed(
            role=ComponentRole.CHAIN_EXTENDER,
            monomer=MonomerSpec(
                canonical_id="2,4-ODA",
                raw_name_in_paper="4-phenyl ether-1,3-diamine (2,4-ODA)",
                smiles="Nc1ccc(Oc2ccccc2)c(N)c1",
                functionality=2.0,
                provenance=loc,
            ),
            provenance=loc,
        ),
        ComponentFeed(
            role=ComponentRole.CROSSLINKER,
            monomer=MonomerSpec(
                canonical_id="TREN",
                raw_name_in_paper="TREN",
                smiles="NCCN(CCN)CCN",
                functionality=3.0,
                provenance=loc,
            ),
            provenance=loc,
        ),
    ]
    if include_6fapb:
        comps.append(
            ComponentFeed(
                role=ComponentRole.CHAIN_EXTENDER,
                monomer=MonomerSpec(
                    canonical_id="6FAPB",
                    raw_name_in_paper="1,4-bis(4-amino-2-trifluoromethylphenoxy)benzene (6FAPB)",
                    smiles="Nc1ccc(Oc2ccc(Oc3ccc(N)cc3C(F)(F)F)cc2)c(C(F)(F)F)c1",
                    functionality=2.0,
                    provenance=loc,
                ),
                provenance=loc,
            )
        )
    return comps


def build_gold() -> PaperExtraction:
    s21 = _p(EvidenceModality.MAIN_TEXT, "Section 2.1", "Gel contents of CO-PIM-0/25/50/75: 99.8%, 99.0%, 99.7%, 99.8%")
    s22 = _p(EvidenceModality.MAIN_TEXT, "Section 2.2", "Uniaxial tensile test at 2 mm/min")
    db = [DynamicBondType.IMINE_SCHIFF_BASE]

    pim0 = FormulationRecord(
        sample_id="CO-PIM-0",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_pim_components(False, "CO-PIM-0"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=99.8, unit="%", provenance=s21),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=51.6, unit="MPa", strain_rate_mm_min=2.0, provenance=s22),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1049.8, unit="MPa", strain_rate_mm_min=2.0, provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=7.8, unit="%", strain_rate_mm_min=2.0, provenance=s22),
                ],
                provenance=s22,
            )
        ],
        notes="Neat 2,4-ODA/TA/TREN polyimine without 6FAPB; Tv ~ 223 C.",
    )

    pim25 = FormulationRecord(
        sample_id="CO-PIM-25",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_pim_components(True, "CO-PIM-25"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=99.0, unit="%", provenance=s21),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=2.50, unit="MJ/m^3", strain_rate_mm_min=2.0, provenance=s22),
                ],
                provenance=s22,
            )
        ],
        notes="Tv ~ 223 C; tensile strength/modulus shown in Fig 4a/c without exact text numerals.",
    )

    pim50 = FormulationRecord(
        sample_id="CO-PIM-50",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_pim_components(True, "CO-PIM-50"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=99.7, unit="%", provenance=s21),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=62.9, unit="MPa", strain_rate_mm_min=2.0, provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=8.4, unit="%", strain_rate_mm_min=2.0, provenance=s22),
                ],
                provenance=s22,
            )
        ],
        notes="Tv ~ 203 C; Sec 2.2 reports 62.9 MPa while Sec 3 Conclusion states 63.7 MPa.",
    )

    pim75 = FormulationRecord(
        sample_id="CO-PIM-75",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=db,
        is_crosslinked=True,
        components=_pim_components(True, "CO-PIM-75"),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=99.8, unit="%", provenance=s21),
                    Measurement(kind=MeasurementKind.TENSILE_STRENGTH_MPA, value=62.5, unit="MPa", strain_rate_mm_min=2.0, provenance=s22),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=12.9, unit="%", strain_rate_mm_min=2.0, provenance=s22),
                    Measurement(kind=MeasurementKind.TOUGHNESS_MJ_M3, value=5.94, unit="MJ/m^3", strain_rate_mm_min=2.0, provenance=s22),
                ],
                provenance=s22,
            )
        ],
        notes="Tv ~ 168 C; thermally recycled at 150 C, 10 MPa, 10 min (Fig 7 curves without tabular text values).",
    )

    return PaperExtraction(
        paper_id="PMC10323645",
        doi="10.1002/advs.202300958",
        title="Mechanically Robust, Recyclable, and Self-Healing Polyimine Networks",
        year=2023,
        journal="Advanced Science",
        license="CC BY 4.0",
        has_si=True,
        paper_level_ood=False,
        evidence_tier="L2_cross_si",
        formulations=[pim0, pim25, pim50, pim75],
        annotator_notes=(
            "Replaces inaccessible PMC13670793 as Batch A polyimine vitrimer benchmark paper. "
            "Exact molar feeds (Table S1) and full thermal properties (Table S2: Td5% > 242 C, "
            "DMA Tg 155-182 C, DSC Tg 53-67 C) reside in SI PDF."
        ),
    )
