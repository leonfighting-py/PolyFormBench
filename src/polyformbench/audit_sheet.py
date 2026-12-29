"""Human-in-the-loop Audit Sheet generator for PolyFormBench (M3).

Generates transparent Markdown sign-off sheets for each annotated PaperExtraction,
surfacing every component SMILES/PSMILES, stoichiometric check, treatment branch,
field-level provenance quote, and deterministic verifier warning/error.
"""

from __future__ import annotations

from typing import Optional

from .evaluator import evaluate_paper
from .registry import PolymerRegistry
from .schema import PaperExtraction
from .verifier import VerificationReport, stoichiometry_coverage, verify_paper

#: Audit status values. ``PILOT_DRAFT_VERIFIED_BY_AGENT`` means a model produced and
#: self-checked the annotation; ``HUMAN_SIGNED_OFF`` requires a named human reviewer.
AUDIT_STATUS_AGENT = "PILOT_DRAFT_VERIFIED_BY_AGENT"
AUDIT_STATUS_HUMAN = "HUMAN_SIGNED_OFF"


def render_paper_audit_sheet(
    paper: PaperExtraction,
    registry: Optional[PolymerRegistry] = None,
    audit_status: str = AUDIT_STATUS_AGENT,
    signed_off_by: Optional[str] = None,
    signed_off_at: Optional[str] = None,
) -> tuple[str, VerificationReport]:
    """Render a complete human sign-off audit sheet and return (markdown, report).

    ``audit_status`` / ``signed_off_by`` / ``signed_off_at`` were added for M3/M4 review
    issue E: the status used to be a hard-coded constant in the template, so the sheet could
    never record who signed off or when — and for a benchmark paper, gold sign-off records
    are a standard reviewer request.
    """
    reg = registry or PolymerRegistry()
    report = verify_paper(paper, registry=reg)

    n_branches = sum(len(f.branches) for f in paper.formulations)
    n_meas = sum(len(b.measurements) for f in paper.formulations for b in f.branches)

    # Issue D: report honestly how many formulations the chemistry rules could actually
    # reach, so "0 errors" is not misread as "every formulation passed a chemistry audit".
    coverages = [stoichiometry_coverage(f) for f in paper.formulations]
    n_checkable = sum(1 for c in coverages if c["v05_checkable"] or c["v06_checkable"])
    n_skipped = len(coverages) - n_checkable

    lines = [
        f"# Audit Sign-Off Sheet — `{paper.paper_id}`",
        "",
        "## 1. Bibliographic & Benchmark Scope Metadata",
        f"- **Title:** {paper.title}",
        f"- **DOI:** `{paper.doi}` | **Journal:** {paper.journal} ({paper.year}) | **License:** `{paper.license}`",
        f"- **Evidence Tier:** `{paper.evidence_tier}` | **Has SI:** `{paper.has_si}` | **Paper-Level OOD Trap:** `{paper.paper_level_ood}`",
        f"- **Annotation Density:** **{len(paper.formulations)}** formulations · **{n_branches}** treatment branches · **{n_meas}** protocol-disambiguated measurements",
        f"- **Deterministic Verifier Status:** {'PASS (0 hard errors)' if report.passed else f'FAIL ({len(report.errors)} hard errors)'} · {len(report.warnings)} warning(s) · Hard Pass Rate = `{report.hard_pass_rate:.1%}`",
        f"- **Stoichiometry Audit Coverage:** **{n_checkable} of {len(coverages)}** formulation(s) could be checked by V05/V06"
        + (f" · **{n_skipped} not audited** (see §2.1)" if n_skipped else ""),
        "",
    ]

    if paper.annotator_notes:
        lines.extend([
            "### Annotator Notes",
            f"> {paper.annotator_notes}",
            "",
        ])

    lines.append("## 2. Deterministic Verifier Findings")
    if not report.issues:
        lines.append("- None (0 errors, 0 warnings).")
    else:
        lines.append("| Severity | Rule ID | Path | Message |")
        lines.append("|---|---|---|---|")
        for iss in report.issues:
            lines.append(f"| `{iss.severity.value}` | `{iss.rule_id}` | `{iss.path}` | {iss.message} |")
    lines.append("")

    lines.append("## 2.1 Formulations Not Covered by the Stoichiometry Audit")
    if not paper.formulations:
        lines.append("- *No formulations to audit.*")
    elif n_skipped == 0:
        lines.append("- None — every formulation was reachable by V05 or V06.")
    else:
        lines.append(
            "> These formulations were **not** checked by V05 (fraction conservation) or "
            "V06 (isocyanate index). A `0 errors` verifier status therefore does not mean "
            "their chemistry was validated."
        )
        lines.append("")
        lines.append("| Sample | Reactive Units | Why Not Audited |")
        lines.append("|---|---|---|")
        for f, cov in zip(paper.formulations, coverages):
            if cov["v05_checkable"] or cov["v06_checkable"]:
                continue
            units = ", ".join(cov["reactive_units"]) or "—"
            lines.append(f"| `{f.sample_id}` | {units} | {cov['reason']} |")
    lines.append("")

    lines.append("## 3. Extracted Formulations & Provenance")
    if not paper.formulations:
        lines.append("- *No primary formulations extracted (expected for paper-level OOD/review traps).*")
        lines.append("")
    else:
        for f in paper.formulations:
            bonds = ", ".join(b.value for b in f.dynamic_bonds) or "none"
            lines.extend([
                f"### Sample `{f.sample_id}`",
                f"- **Scope:** `{f.material_scope.value}` | **Dynamic Bonds:** `{bonds}` | **Reported r(NCO/OH):** `{f.reported_r_nco_oh}` | **Waterborne:** `{f.is_waterborne}` | **Crosslinked:** `{f.is_crosslinked}`",
                "",
                "**Components:**",
                "| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |",
                "|---|---|---|---|---|---|---|",
            ])
            for c in f.components:
                amt = f"{c.amount} {c.unit.value}" if (c.amount is not None and c.unit is not None) else "—"
                prov = f"{c.provenance.document}:{c.provenance.location}" if c.provenance else "—"
                if c.monomer:
                    struct = f"`{c.monomer.smiles}`" if c.monomer.smiles else "—"
                    mn_fn = f"f={c.monomer.functionality}"
                    lines.append(
                        f"| `{c.role.value}` | `{c.monomer.canonical_id}` | {c.monomer.raw_name_in_paper} | {struct} | {mn_fn} | {amt} | {prov} |"
                    )
                elif c.oligomer:
                    struct = f"`{c.oligomer.repeat_unit_psmiles}`" if c.oligomer.repeat_unit_psmiles else "—"
                    mn_fn = f"Mn={c.oligomer.mn_g_mol}, f={c.oligomer.functionality}"
                    lines.append(
                        f"| `{c.role.value}` | `{c.oligomer.canonical_id}` | {c.oligomer.raw_name_in_paper} | {struct} | {mn_fn} | {amt} | {prov} |"
                    )
                else:
                    lines.append(
                        f"| `{c.role.value}` | `FILLER` | {c.filler_name} | — | — | {amt} | {prov} |"
                    )

            lines.append("")
            lines.append("**Branches & Measurements:**")
            if not f.branches:
                lines.append("- *No mechanical/thermal branches recorded for this sample.*")
            else:
                lines.append("| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |")
                lines.append("|---|---|---|---|---|---|---|---|")
                for b in f.branches:
                    for m in b.measurements:
                        prov = f"{m.provenance.document}:{m.provenance.location}" if m.provenance else "—"
                        val = f"{m.value} {m.unit}"
                        if m.strain_rate_mm_min:
                            val += f" (@{m.strain_rate_mm_min:g} mm/min)"
                        lines.append(
                            f"| `{b.branch_id}` | `{b.stimulus.value}` | {b.temperature_C if b.temperature_C is not None else '—'} | "
                            f"{b.duration_h if b.duration_h is not None else '—'} | {b.cycle_index} | `{m.kind.value}` | {val} | {prov} |"
                        )
            lines.append("")

    lines.extend([
        "## 4. Human Domain-Expert Sign-Off Checklist",
        "- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.",
        "- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.",
        "- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.",
        "- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.",
        "- [ ] Verified every formulation listed as *not audited* in §2.1 really lacks the data "
        "needed for a stoichiometric check (rather than the annotation having omitted it).",
        "",
        "### Sign-Off Record",
        f"- **Audit Status:** `{audit_status}`",
        f"- **Signed Off By:** {signed_off_by or '— (not yet signed)'}",
        f"- **Signed Off At:** {signed_off_at or '— (not yet signed)'}",
        "",
    ])

    if audit_status != AUDIT_STATUS_HUMAN:
        lines.extend([
            "> This sheet has **not** been signed off by a human reviewer. The annotation was "
            "produced and self-checked by an agent. Do not treat it as gold-standard until "
            f"`audit_status` is set to `{AUDIT_STATUS_HUMAN}` with a named reviewer.",
            "",
        ])

    return "\n".join(lines), report


def render_dual_agent_diff(
    cand_a: PaperExtraction,
    cand_b: PaperExtraction,
    label_a: str = "Agent_A",
    label_b: str = "Agent_B",
) -> str:
    """Compare two independent pre-annotations for M3 dual-agent adjudication."""
    metrics = evaluate_paper(cand_a, cand_b)
    lines = [
        f"# Dual-Agent Agreement Report — `{cand_a.paper_id}`",
        f"- Comparing `{label_a}` ({len(cand_a.formulations)} formulations) vs `{label_b}` ({len(cand_b.formulations)} formulations)",
        f"- Formulation F1: `{metrics.formulation_f1:.3f}` | Component F1: `{metrics.component_f1:.3f}` | Lineage F1: `{metrics.lineage_f1:.3f}` | Measurement F1: `{metrics.measurement_f1:.3f}`",
        f"- Matched pairs: `{metrics.matched_pairs}`",
        "",
    ]
    return "\n".join(lines)
