"""Held-Out v0.5 Draft — PMC9222776 (Gels 2022, 8(7), 445).

DOI: 10.3390/gels8070445 | License: CC-BY-4.0 (verified from NCBI PMC XML).
Tests:
- Mixed neat dioxaborolane boronic-ester vitrimers (PTE-BDB25, PTE-BDB50), non-dynamic
  thiol-ene control (PTE-BDB0), and 50 wt% ionic-liquid OOD ionogels (PTE-BDB25-TFSI50,
  PTE-BDB25-TfO50) in the same paper.
- DSC Tg vs DMA Talpha disambiguation, extractable-to-gel-content conversion, and Ea.
- Preserves Table 1 values for PTE-BDB25 (Young's modulus 1.5 MPa vs Table 2's 1.2 MPa
  noted explicitly for expert review).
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


def build_pmc9222776() -> PaperExtraction:
    t1 = _p(EvidenceModality.MAIN_TABLE, "Table 1", "Compositions and characterizations of PTE-BDB networks")
    t2 = _p(EvidenceModality.MAIN_TABLE, "Table 2", "Compositions and details of PTE-BDB-IL ionogel samples")

    bdb = MonomerSpec(
        canonical_id="BDB",
        raw_name_in_paper="2,2'-(1,4-Phenylene)-bis[4-mercaptan-1,3,2-dioxaborolane] (BDB)",
        smiles="SCC1COB(c2ccc(B3OCC(CS)O3)cc2)O1",
        functionality=2.0,
        molecular_weight_g_mol=310.01,
        provenance=t1,
    )
    dt = MonomerSpec(
        canonical_id="DT",
        raw_name_in_paper="1,4-Butanediol Bis(thioglycolate) (DT)",
        smiles="O=C(CS)OCCCCOC(=O)CS",
        functionality=2.0,
        molecular_weight_g_mol=238.33,
        provenance=t1,
    )
    tt = MonomerSpec(
        canonical_id="TT",
        raw_name_in_paper="trimethylolpropane tris(3-mercaptopropionate) (TT)",
        smiles="CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS",
        functionality=3.0,
        molecular_weight_g_mol=398.57,
        provenance=t1,
    )
    pegda = OligomerSpec(
        canonical_id="PEGDA",
        raw_name_in_paper="PEGDA (Mn = 700 g/mol)",
        repeat_unit_psmiles="[*]OCC[*]",
        end_group="acrylate",
        mn_g_mol=700.0,
        functionality=2.0,
        provenance=t1,
    )

    def _base_feeds(bdb_r: float, dt_r: float) -> list[ComponentFeed]:
        out = []
        if bdb_r > 0:
            out.append(ComponentFeed(role=ComponentRole.DYNAMIC_LINKER, monomer=bdb, amount=bdb_r, unit=FeedUnit.MOL_RATIO, provenance=t1))
        if dt_r > 0:
            out.append(ComponentFeed(role=ComponentRole.CHAIN_EXTENDER, monomer=dt, amount=dt_r, unit=FeedUnit.MOL_RATIO, provenance=t1))
        out.append(ComponentFeed(role=ComponentRole.CROSSLINKER, monomer=tt, amount=50.0, unit=FeedUnit.MOL_RATIO, provenance=t1))
        out.append(ComponentFeed(role=ComponentRole.OLIGOMER_SOFT_SEGMENT, oligomer=pegda, amount=100.0, unit=FeedUnit.MOL_RATIO, provenance=t1))
        return out

    f_bdb0 = FormulationRecord(
        sample_id="PTE-BDB0",
        material_scope=MaterialScope.NON_DYNAMIC_CONTROL,
        dynamic_bonds=[DynamicBondType.NONE],
        components=_base_feeds(0.0, 50.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=96.1, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-45.8, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.2, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=79.0, std_dev=20.0, unit="%", provenance=t1),
                ],
            )
        ],
    )

    f_bdb25 = FormulationRecord(
        sample_id="PTE-BDB25",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER],
        components=_base_feeds(25.0, 25.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=92.0, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-41.0, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-24.2, unit="C", provenance=t2),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.5, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=76.0, std_dev=42.0, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=75.6, unit="kJ/mol", provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.1", "Ea = 75.6 kJ/mol for PTE-BDB25")),
                ],
            )
        ],
    )

    f_bdb50 = FormulationRecord(
        sample_id="PTE-BDB50",
        material_scope=MaterialScope.NEAT_DYNAMIC_POLYMER,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER],
        components=_base_feeds(50.0, 0.0),
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=87.5, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-33.3, unit="C", provenance=t1),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=1.3, std_dev=0.1, unit="MPa", provenance=t1),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=68.0, std_dev=5.0, unit="%", provenance=t1),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=49.9, unit="kJ/mol", provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.1", "Ea = 49.9 kJ/mol for PTE-BDB50")),
                ],
            )
        ],
    )

    tfsi = FormulationRecord(
        sample_id="PTE-BDB25-TFSI50",
        material_scope=MaterialScope.HYDROGEL_OR_ORGANOGEL,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER],
        components=[
            *_base_feeds(25.0, 25.0),
            ComponentFeed(
                role=ComponentRole.SOLVENT,
                monomer=MonomerSpec(
                    canonical_id="EMIM TFSI",
                    raw_name_in_paper="EMIM TFSI",
                    smiles="CCn1cc[n+](C)c1.O=S(=O)([N-]S(=O)(=O)C(F)(F)F)C(F)(F)F",
                    provenance=t2,
                ),
                amount=50.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=t2,
            ),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=46.2, unit="%", provenance=t2),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-49.4, unit="C", provenance=t2),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-28.0, unit="C", provenance=t2),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=0.4, std_dev=0.1, unit="MPa", provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=61.0, std_dev=4.0, unit="%", provenance=t2),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=78.7, unit="kJ/mol", provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.2", "Ea = 78.7 kJ/mol for PTE-BDB25-TFSI50")),
                ],
            )
        ],
    )

    tfo = FormulationRecord(
        sample_id="PTE-BDB25-TfO50",
        material_scope=MaterialScope.HYDROGEL_OR_ORGANOGEL,
        dynamic_bonds=[DynamicBondType.BORONIC_ESTER],
        components=[
            *_base_feeds(25.0, 25.0),
            ComponentFeed(
                role=ComponentRole.SOLVENT,
                monomer=MonomerSpec(
                    canonical_id="EMIM Triflate",
                    raw_name_in_paper="EMIM Triflate",
                    smiles="CCn1cc[n+](C)c1.O=S(=O)([O-])C(F)(F)F",
                    provenance=t2,
                ),
                amount=50.0,
                unit=FeedUnit.WT_PERCENT,
                provenance=t2,
            ),
        ],
        branches=[
            TreatmentBranch(
                branch_id="pristine",
                stimulus=StimulusType.NONE_PRISTINE,
                cycle_index=0,
                measurements=[
                    Measurement(kind=MeasurementKind.GEL_CONTENT_PCT, value=43.7, unit="%", provenance=t2),
                    Measurement(kind=MeasurementKind.TG_DSC_C, value=-51.8, unit="C", provenance=t2),
                    Measurement(kind=MeasurementKind.TG_DMA_C, value=-29.8, unit="C", provenance=t2),
                    Measurement(kind=MeasurementKind.YOUNGS_MODULUS_MPA, value=0.6, std_dev=0.1, unit="MPa", provenance=t2),
                    Measurement(kind=MeasurementKind.ELONGATION_AT_BREAK_PCT, value=52.0, std_dev=4.0, unit="%", provenance=t2),
                    Measurement(kind=MeasurementKind.ACTIVATION_ENERGY_KJ_MOL, value=72.0, unit="kJ/mol", provenance=_p(EvidenceModality.MAIN_TEXT, "Section 2.2", "Ea = 72.0 kJ/mol for PTE-BDB25-TfO50")),
                ],
            )
        ],
    )

    return PaperExtraction(
        paper_id="PMC9222776",
        doi="10.3390/gels8070445",
        title="Photopolymerizable Ionogel with Healable Properties Based on Dioxaborolane Vitrimer Chemistry",
        year=2022,
        journal="Gels",
        license="CC-BY-4.0",
        evidence_tier="L1_text_table",
        has_si=True,
        paper_level_ood=False,
        formulations=[f_bdb0, f_bdb25, f_bdb50, tfsi, tfo],
        annotator_notes=(
            "Mixed neat boronic-ester vitrimer + non-dynamic control + OOD ionogel paper. "
            "Note intra-paper discrepancy for PTE-BDB25: Table 1 lists Young's modulus 1.5 +/- 0.1 MPa and "
            "elongation 76 +/- 42%, while Table 2 lists 1.2 +/- 0.1 MPa and 79 +/- 20%; Table 1 is retained "
            "for PTE-BDB25 pending expert review."
        ),
    )
