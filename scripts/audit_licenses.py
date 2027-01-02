#!/usr/bin/env python3
"""Audit authoritative NCBI PMC XML license metadata against gold annotations.

Distinguishes unrestricted CC BY (safe for commercial + derivative redistribution)
from CC BY-NC, CC BY-NC-ND, and publisher-specific OA terms without modifying
frozen v0.4.1/v0.4.2 suite fingerprints.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from data.gold import load_gold_suite


def parse_xml_license(article: ET.Element) -> dict:
    lic = article.find(".//article-meta/permissions/license")
    text = " ".join("".join(lic.itertext()).split()) if lic is not None else ""
    href = None
    if lic is not None:
        for el in lic.iter():
            for k, v in el.attrib.items():
                if k.endswith("href") and v:
                    href = v
                    break
            if href:
                break
    blob = f"{href or ''} {text}".lower()
    if "licenses/by-nc-nd/4.0" in blob:
        spdx, redistributable = "CC-BY-NC-ND-4.0", False
    elif "licenses/by-nc-nd/3.0" in blob:
        spdx, redistributable = "CC-BY-NC-ND-3.0", False
    elif "licenses/by-nc/4.0" in blob:
        spdx, redistributable = "CC-BY-NC-4.0", False
    elif "licenses/by-nc/3.0" in blob:
        spdx, redistributable = "CC-BY-NC-3.0", False
    elif "licenses/by/4.0" in blob and "by-nc" not in blob and "by-nd" not in blob:
        spdx, redistributable = "CC-BY-4.0", True
    elif "licenses/by/3.0" in blob and "by-nc" not in blob and "by-nd" not in blob:
        spdx, redistributable = "CC-BY-3.0", True
    elif "authorchoice" in blob:
        spdx, redistributable = "ACS-AuthorChoice", False
    else:
        spdx, redistributable = "OTHER_OR_UNKNOWN", False
    return {
        "spdx_normalized": spdx,
        "unrestricted_cc_by": redistributable,
        "license_href": href,
        "license_excerpt": text[:200],
    }


def _norm_label(raw: str) -> str:
    s = raw.strip().upper().replace(" ", "-")
    if "BY-NC-ND-4.0" in s:
        return "CC-BY-NC-ND-4.0"
    if "BY-NC-3.0" in s:
        return "CC-BY-NC-3.0"
    if "BY-NC-4.0" in s:
        return "CC-BY-NC-4.0"
    if "BY-4.0" in s:
        return "CC-BY-4.0"
    if "BY-3.0" in s:
        return "CC-BY-3.0"
    if "AUTHORCHOICE" in s:
        return "ACS-AuthorChoice"
    return s


def audit(pmcids: list[str], gold_licenses: dict[str, str] | None = None) -> dict:
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=" + ",".join(pmcids)
    req = urllib.request.Request(url, headers={"User-Agent": "PolyFormBench-LicenseAudit/0.5"})
    raw = urllib.request.urlopen(req, timeout=40).read()
    root = ET.fromstring(raw)
    records = {}
    for art in root.findall(".//article"):
        pid = None
        for aid in art.findall(".//article-meta/article-id"):
            if aid.attrib.get("pub-id-type") in ("pmc", "pmcid") and aid.text:
                pid = aid.text if aid.text.startswith("PMC") else f"PMC{aid.text}"
        if not pid:
            continue
        info = parse_xml_license(art)
        if gold_licenses and pid in gold_licenses:
            declared = gold_licenses[pid]
            info["gold_declared_license"] = declared
            info["declaration_mismatch"] = _norm_label(declared) != info["spdx_normalized"]
        records[pid] = info

    summary = {}
    for info in records.values():
        k = info["spdx_normalized"]
        summary[k] = summary.get(k, 0) + 1
    mismatches = sorted(pid for pid, info in records.items() if info.get("declaration_mismatch"))
    return {
        "n_papers": len(records),
        "n_unrestricted_cc_by": sum(1 for r in records.values() if r["unrestricted_cc_by"]),
        "counts_by_spdx": dict(sorted(summary.items())),
        "gold_declaration_mismatches": mismatches,
        "papers": dict(sorted(records.items())),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data/licenses_v041.json")
    args = parser.parse_args()
    suite = load_gold_suite()
    result = audit(sorted(suite.keys()), {pid: p.license for pid, p in suite.items()})
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "papers"},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
