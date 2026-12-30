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
from .verifier import VerificationReport, verify_paper


def render_paper_audit_sheet(
    paper: PaperExtraction,
    registry: Optional[PolymerRegistry] = None,
) -> tuple[str, VerificationReport]:
    """Render a complete human sign-off audit sheet and return (markdown, report)."""
    reg = registry or PolymerRegistry()
    report = verify_paper(paper, registry=reg)

    n_branches = sum(len(f.branches) for f in paper.formulations)
    n_meas = sum(len(b.measurements) for f in paper.formulations for b in f.branches)

    pass_text = f"{report.hard_pass_rate:.1%}" if paper.formulations else "N/A"
    lines = [
        f"# Audit Sign-Off Sheet — `{paper.paper_id}`",
        "",
        "## 1. Bibliographic & Benchmark Scope Metadata",
        f"- **Title:** {paper.title}",
        f"- **DOI:** `{paper.doi}` | **Journal:** {paper.journal} ({paper.year}) | **License:** `{paper.license}`",
        f"- **Evidence Tier:** `{paper.evidence_tier}` | **Has SI:** `{paper.has_si}` | **Paper-Level OOD Trap:** `{paper.paper_level_ood}`",
        f"- **Annotation Density:** **{len(paper.formulations)}** formulations · **{n_branches}** treatment branches · **{n_meas}** protocol-disambiguated measurements",
        f"- **Deterministic Verifier Status:** {'PASS (0 hard errors)' if report.passed else f'FAIL ({len(report.errors)} hard errors)'} · {len(report.warnings)} warning(s) · Hard Pass Rate = `{pass_text}`",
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
        "- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.",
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


def has_human_signoff(sheet: str) -> bool:
    """Only recognize a checked status and completed review checklist."""
    import re
    checklist = sheet.partition("## 4. Human Domain-Expert Sign-Off Checklist")[2]
    items = re.findall(r"^- \[([ xX])\] (.*)$", checklist, re.M)
    return (len(items) == 5 and all(mark.lower() == 'x' for mark, _ in items)
            and items[-1][1].strip() == "**Audit Status:** `HUMAN_SIGNED_OFF`")
