"""Structural preflight of annotated sources against the frozen Markdown input.

A table heading or paragraph cannot prove that a specific value is observable.
Keep these flags separate from extraction errors.
"""

from collections import Counter
import re


def audit_sources(paper, markdown: str) -> dict:
    numbered = set(re.findall(r"^#+\s+Table\s+(\d+)\b(?=[^\n]*\n\s*\|)", markdown, re.I | re.M))
    tables = bool(re.search(r"^\|\s*---", markdown, re.M))
    flags = Counter()
    sources = Counter()
    gaps = []

    def check(field, anchor):
        reason = None
        if anchor is None:
            reason = "missing_anchor"
        else:
            mod = anchor.modality.value
            sources[mod] += 1
            if anchor.document.lower() == "si" or mod.startswith("si_"):
                reason = "si_not_in_bundle"
            elif mod in ("main_scheme_image", "main_chart_figure"):
                reason = "image_not_in_bundle"
            elif mod == "main_table":
                label = re.search(r"\bTable\s+(\d+)\b", anchor.location, re.I)
                if not tables:
                    reason = "no_markdown_tables"
                elif not label or label[1] not in numbered:
                    reason = "unresolved_table_label"
        if reason:
            flags[reason] += 1
            gaps.append({"field": field, "location": anchor.location if anchor else None, "reason": reason})

    for f in paper.formulations:
        for i, c in enumerate(f.components):
            check(
                f"{f.sample_id}/components/{i}",
                c.provenance or getattr(c.monomer or c.oligomer, "provenance", None),
            )
        for branch in f.branches:
            for i, m in enumerate(branch.measurements):
                check(f"{f.sample_id}/{branch.branch_id}/measurements/{i}", m.provenance)
    return {"sources": dict(sources), "flags": dict(flags), "review": gaps}
