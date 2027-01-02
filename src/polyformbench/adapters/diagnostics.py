"""Counts before/after conversion. Retention measures coverage, not correctness."""

from collections import Counter


def conversion_counts(adapter, raw, paper):
    counts = Counter()
    if adapter == "native":
        items = raw["formulations"]
    elif isinstance(raw, list):
        items = raw
    elif adapter == "polyreader":
        items = raw.get("samples", [raw])
    elif adapter == "knowmat2":
        inner = raw.get("final_extracted_data") if isinstance(raw.get("final_extracted_data"), dict) else raw
        items = inner.get("compositions") or inner.get("materials") or []
    else:
        items = raw.get("materials", [raw])

    counts["samples_in"] = len(items)
    counts["samples_out"] = len(paper.formulations)
    for row in items:
        if adapter == "native":
            components = row.get("components") or []
            props = [m for b in row.get("branches", []) for m in b.get("measurements", [])]
        elif adapter == "lematsynth":
            syn = row.get("synthesis") if isinstance(row.get("synthesis"), dict) else row
            components = syn.get("starting_materials") or []
            props = row.get("performance") or row.get("properties") or []
            if isinstance(props, dict):
                counts["unmapped_plot_series"] += len(props.get("plot_data") or [])
                props = (
                    props.get("properties")
                    or props.get("measurements")
                    or ([props] if "value" in props else [])
                )
        else:
            components = (row.get("monomers") or row.get("constituents") or []) + (
                row.get("blend_components") or []
            )
            props = row.get("properties_of_composition") or row.get("properties") or []
        counts["components_in"] += len(components)
        counts["feeds_in"] += sum(
            c.get("amount") is not None
            or any(c.get(k) is not None for k in ("mole_fraction", "weight_fraction", "fraction"))
            for c in components
        )
        counts["properties_in"] += len(props)
    for f in paper.formulations:
        counts["components_out"] += len(f.components)
        counts["feeds_out"] += sum(c.amount is not None and c.unit is not None for c in f.components)
        counts["properties_out"] += sum(len(b.measurements) for b in f.branches)
    return counts


def retention(counts):
    return {
        k: round(counts[k + "_out"] / counts[k + "_in"], 6) if counts[k + "_in"] else None
        for k in ("samples", "components", "feeds", "properties")
    }
