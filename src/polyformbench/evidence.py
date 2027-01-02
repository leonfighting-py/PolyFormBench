"""Check evidence availability separately from prediction errors and expert review."""

import math
import re
from collections import Counter

from .table_evidence import locate, tables_in
from .units import canonical_value


def text_numbers(markdown):
    prose = re.sub(r"^\|.*$", "", markdown, flags=re.MULTILINE).translate(str.maketrans("−–‐", "---"))
    prose = re.sub(r"(?<=\d),(?=\d{3}\b)", "", prose)
    return {float(n) for n in re.findall(r"[-+]?\d+(?:\.\d+)?", prose)}


def text_support(pid, sid, item, branch, markdown, numbers):
    value = item.value if branch else item.amount
    if value is None:
        return "identity_only"
    if pid == "PMC12894954" and branch and item.kind.value == "crosslink_density_mol_cm3":
        if "2.1 kmol m−3" in markdown and math.isclose(value, 2.1e-3):
            return "unit_conversion"
    elif pid == "PMC9969235" and not branch and getattr(item.monomer, "canonical_id", "") == "BuOBrs":
        pct = re.match(r"PTE-BuOBrs([125])(?:-|$)", sid)
        if (
            pct
            and "1,2 or 5 mol% to acrylate functional groups" in markdown
            and "PEGDA (1.47 g, 2.1 mmol)" in markdown
            and math.isclose(value, 2.1 * 2 * int(pct[1]) / 100)
        ):
            return "derived_amount"
    elif value in numbers:
        return "numeric_token_only"
    return None


def audit_sources(paper, markdown: str) -> dict:
    tables = tables_in(markdown)
    numbers = text_numbers(markdown)
    text_checks = Counter()
    has_tables = bool(re.search(r"^\|\s*---", markdown, re.MULTILINE))
    flags, sources = Counter(), Counter()
    gaps, cells = [], []

    def check(field, anchor, form, item, branch=None):
        reason = None
        if anchor is None:
            reason = "missing_anchor"
        else:
            mod = anchor.modality.value
            sources[mod] += 1
            if mod in ("main_scheme_image", "main_chart_figure"):
                reason = "image_not_in_bundle"
            elif mod in ("main_table", "si_table"):
                match = re.search(r"\bTable\s+(S?\d+)\b", anchor.location, re.IGNORECASE)
                label = match[1].upper() if match else ""
                if mod == "si_table" and not tables.get(label):
                    reason = "si_not_in_bundle"
                elif not has_tables:
                    reason = "no_markdown_tables"
                elif not tables.get(label):
                    reason = "unresolved_table_label"
                elif (mod == "si_table") != label.startswith("S") or anchor.document.lower() != (
                    "si" if mod == "si_table" else "main"
                ):
                    reason = "wrong_document"
                else:
                    try:
                        evidence = locate(
                            paper.paper_id, label, tables[label], form.sample_id, item, branch
                        )
                    except (ValueError, KeyError, IndexError, TypeError, ZeroDivisionError):
                        reason = "unresolved_table_cell"
                    else:
                        expected = canonical_value(item) if branch else item.amount
                        cells.append({"field": field, **evidence})
                        if expected is None or not math.isclose(expected, evidence["value"], abs_tol=1e-10):
                            reason = "table_value_mismatch"
            elif anchor.document.lower() == "si" or mod.startswith("si_"):
                reason = "si_not_in_bundle"
            elif mod == "main_text":
                support = text_support(paper.paper_id, form.sample_id, item, branch, markdown, numbers)
                if support:
                    text_checks[support] += 1
                else:
                    reason = "missing_numeric_support"
            else:
                reason = "unsupported_modality"
        if reason:
            flags[reason] += 1
            gaps.append({"field": field, "location": anchor.location if anchor else None, "reason": reason})

    for f in paper.formulations:
        for i, c in enumerate(f.components):
            check(
                f"{f.sample_id}/components/{i}",
                c.provenance or getattr(c.monomer or c.oligomer, "provenance", None),
                f,
                c,
            )
        for branch in f.branches:
            for i, m in enumerate(branch.measurements):
                check(f"{f.sample_id}/{branch.branch_id}/measurements/{i}", m.provenance, f, m, branch)
    return {
        "sources": dict(sources),
        "flags": dict(flags),
        "review": gaps,
        "cells": cells,
        "text_checks": dict(text_checks),
    }
