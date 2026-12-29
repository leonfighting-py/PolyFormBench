#!/usr/bin/env python3
"""Audit and validate the PolyFormBench Open-Access (CC-BY) corpus manifest."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

MANIFEST_PATH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "oa_candidates_v0.csv"


def main() -> int:
    with open(MANIFEST_PATH, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    VALID_ROLES = {
        "in_scope_neat",
        "mixed_neat_and_composite",
        "ood_nanocomposite",
        "ood_hydrogel",
        "ood_review_trap",
    }
    VALID_TIERS = {
        "L1_text_table",
        "L2_cross_si",
        "L3_multimodal_scheme_chart",
        "L4_ood_trap",
    }

    ids = [r["candidate_id"] for r in rows]
    urls = [r["url_or_doi"] for r in rows]
    pmcids = [r["pmcid"] for r in rows if r["pmcid"].strip()]

    assert len(ids) == len(set(ids)), "Duplicate candidate_id found!"
    assert len(urls) == len(set(urls)), "Duplicate url_or_doi found!"
    assert len(pmcids) == len(set(pmcids)), "Duplicate PMCID found!"
    for r in rows:
        assert r["role_in_bench"] in VALID_ROLES, f"Invalid role in {r['candidate_id']}: {r['role_in_bench']}"
        assert r["evidence_tier_est"] in VALID_TIERS, f"Invalid tier in {r['candidate_id']}: {r['evidence_tier_est']}"
        assert r["in_legacy_repo"] in {"True", "False"}, f"Invalid bool in {r['candidate_id']}: {r['in_legacy_repo']}"

    role_cnt = Counter(r["role_in_bench"] for r in rows)
    tier_cnt = Counter(r["evidence_tier_est"] for r in rows)
    year_cnt = Counter(r["year"] for r in rows)
    bond_cnt = Counter()
    for r in rows:
        for b in r["dynamic_bond_class"].split("|"):
            bond_cnt[b.strip()] += 1

    print(f"=== PolyFormBench OA Corpus Manifest Audit ({MANIFEST_PATH.name}) ===")
    print(f"Total verified candidates : {len(rows)}")
    print(f"With verified PMCID       : {len(pmcids)}/{len(rows)}")
    print(f"Also in legacy lab repo   : {sum(r['in_legacy_repo'] == 'True' for r in rows)}")
    print("\nBy Benchmark Role:")
    for k, v in role_cnt.most_common():
        print(f"  {k:28s}: {v}")
    print("\nBy Estimated Evidence Tier:")
    for k, v in tier_cnt.most_common():
        print(f"  {k:28s}: {v}")
    print("\nBy Dynamic Chemistry Mechanism (multi-label):")
    for k, v in bond_cnt.most_common():
        print(f"  {k:28s}: {v}")
    print("\nBy Publication Year:")
    for k, v in sorted(year_cnt.items()):
        print(f"  {k:28s}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
