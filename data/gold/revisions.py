"""Draft source corrections layered over the immutable M4 builders."""

from polyformbench.schema import DynamicBondType, EvidenceModality, FeedUnit, Provenance


def revise(suite):
    paper = suite["PMC11851271"]
    # Independent transcription of Table S1, checked against the PDF-derived input.
    rows = {
        "D10A0WPU": (22, 0),
        "D8A2WPU": (17.6, 4.4),
        "D6A4WPU": (13.2, 8.8),
        "D4A6WPU": (8.8, 13.2),
        "D2A8WPU": (4.4, 17.6),
        "D0A10WPU": (0, 22),
    }
    existing = {f.sample_id: f for f in paper.formulations}
    neat = []
    for sid, (dmg, agm) in rows.items():
        amounts = {"IPDI": 77, "PTMG": 25, "DMPA": 30, "DMG": dmg, "AGM": agm, "TEA_neutralizer": 30}
        if sid in existing:
            form = existing[sid]
        else:
            form = existing["D6A4WPU"].model_copy(deep=True)
            form.sample_id = sid
            form.branches = []  # S2-S4 curves are outside the text bundle.
            form.notes = "Composition only. No numerical endpoints digitized from SI curves."
        if not dmg:
            form.dynamic_bonds = [DynamicBondType.HYDROGEN_BOND]
        components = []
        for c in form.components:
            name = (c.monomer or c.oligomer).canonical_id
            if amounts[name] == 0:
                continue
            c.amount = float(amounts[name])
            c.unit = FeedUnit.MMOL
            c.provenance = Provenance(
                document="si",
                modality=EvidenceModality.SI_TABLE,
                location=f"SI Table S1 ({sid})",
                quote_or_note=f"{name} {c.amount:g} mmol",
            )
            components.append(c)
        form.components = components
        neat.append(form)
    paper.formulations = [*neat, *paper.formulations[3:]]
    paper.annotator_notes = (
        "Table S1 explicitly assigns mmol to six neat sample IDs. Section 2.2 lists generic "
        "IPDI 77.4, PTMEG 30 and DMG 23.7 mmol without a sample ID. Do not attribute "
        "that recipe to D8A2WPU. Expert review of the discrepancy remains pending. "
        "Three CNT composites retain their separately reported filler loadings."
    )

    # The table reports strengths. The article states the recovery percentage in prose.
    composite = suite["PMC9414639"].formulations[1]
    for branch in composite.branches:
        for m in branch.measurements:
            if m.kind.value == "healing_eff_stress_pct":
                m.provenance = Provenance(
                    document="main",
                    modality=EvidenceModality.MAIN_TEXT,
                    location="Section 3.5",
                    quote_or_note="Composite healing efficiency 87.8%",
                )
    paper = suite["PMC12786329"]
    existing = {f.sample_id: f for f in paper.formulations}
    numbered = []
    for i, ratio in enumerate((1, 1.1, 1.2, 1.5, 2, 1.1, 1.1), 1):
        sid = f"Formulation_{i}"
        if sid in existing:
            f = existing[sid]
        else:
            f = existing["Formulation_2"].model_copy(deep=True)
            f.sample_id = sid
            f.branches = []
        f.notes = "S2 numbered recipe. PPG denotes one precursor chain per mPPG crosslinker."
        prov = Provenance(
            document="si",
            modality=EvidenceModality.SI_TABLE,
            location=f"SI Table S2 ({i})",
            quote_or_note=f"mPPG:EGMEA:IBOA = {ratio}:106:106",
        )
        f.components[0].amount = float(ratio)
        for c in f.components:
            if getattr(c.monomer, "canonical_id", None) != "AAEM":
                c.provenance = prov
                (c.monomer or c.oligomer).provenance = prov
        numbered.append(f)
    comparisons = [existing["EGMEA_IBOA_55_45"], existing["EGMEA_IBOA_50_50"]]
    for f in comparisons:
        # Fig. 2B does not specify a unique numbered S2 row.
        f.components[0].amount = f.components[0].unit = None
        f.components[0].oligomer.mn_g_mol = None
        f.components[0].oligomer.raw_name_in_paper = "PPG"
        for c in f.components:
            c.provenance = Provenance(
                document="main",
                modality=EvidenceModality.MAIN_TEXT,
                location="Section 2.2, Figure 2B caption",
            )
            (c.monomer or c.oligomer).provenance = c.provenance
    paper.formulations = numbered + comparisons
    for f in paper.formulations:
        aaem = next(c for c in f.components if getattr(c.monomer, "canonical_id", None) == "AAEM")
        aaem.amount = aaem.unit = None
        aaem.provenance = aaem.monomer.provenance = Provenance(
            document="main",
            modality=EvidenceModality.MAIN_TEXT,
            location="Experimental, synthesis of mPPG",
            quote_or_note="Separate precursor step. See SI Table S3 for batch masses.",
        )
    paper.annotator_notes = (
        "Seven numbered S2 rows plus two Fig. 2B comparison labels, not nine proven distinct recipes. "
        "S2 assigns 1.1 to rows 6 and 7. Fig. 2A uses 1 for a molecular-weight comparison. "
        "Review the endpoint linkage before release. S3 batch masses do not establish a 2:1 molar "
        "feed. Photoinitiator identity requires review (BAPO in S2 vs IBPO in Fig. 1)."
    )
    return suite
