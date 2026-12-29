#!/usr/bin/env python3
"""Audit and validate the PolyFormBench Open-Access corpus manifest.

The manifest is the contract between M2 (curation) and M3 (gold annotation), so this
validator is deliberately strict: every row must be internally consistent, every
chemistry label must exist in the schema, and every licensing claim must be explicit.

Exit codes
----------
0 : manifest is valid (warnings may still be printed)
1 : at least one hard error was found
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from polyformbench.schema import DynamicBondType  # noqa: E402

DEFAULT_MANIFEST = REPO_ROOT / "data" / "corpus" / "oa_candidates_v1.csv"

REQUIRED_COLUMNS = [
    "candidate_id", "pmcid", "doi", "url_or_doi", "year", "journal",
    "dynamic_bond_class", "role_in_bench", "evidence_tier_est", "in_legacy_repo",
    "license", "oa_verified", "eligible_for_public_bench", "verification_status",
    "bond_evidence", "curation_notes",
]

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
VALID_STATUS = {"verified", "partial", "needs_fulltext_check", "ineligible"}
OOD_ROLES = {"ood_nanocomposite", "ood_hydrogel", "ood_review_trap"}

PMCID_RE = re.compile(r"^PMC\d+$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
BOND_ENUM = {e.value for e in DynamicBondType}


class Audit:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, cid: str, msg: str) -> None:
        self.errors.append(f"[ERROR] {cid}: {msg}")

    def warn(self, cid: str, msg: str) -> None:
        self.warnings.append(f"[WARN ] {cid}: {msg}")


def load_rows(path: Path, audit: Audit) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        raw = list(csv.reader(f))
    if not raw:
        audit.err("<file>", "manifest is empty")
        return []
    header = raw[0]
    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing:
        audit.err("<file>", f"missing required columns: {missing}")
        return []
    # Structural check: a silent column shift (unquoted comma inside a note) is the
    # exact failure that corrupted 5 rows of the v0 manifest.
    for line_no, row in enumerate(raw[1:], start=2):
        if len(row) != len(header):
            audit.err(
                f"line {line_no}",
                f"column count {len(row)} != header count {len(header)} "
                "(unquoted comma in a text field?)",
            )
    rows = []
    for row in raw[1:]:
        if len(row) == len(header):
            rows.append(dict(zip(header, row)))
    return rows


def check_row(r: dict[str, str], audit: Audit) -> None:
    cid = r["candidate_id"] or "<no id>"

    if r["pmcid"] and not PMCID_RE.match(r["pmcid"]):
        audit.err(cid, f"malformed pmcid: {r['pmcid']!r}")
    if r["doi"] and not DOI_RE.match(r["doi"]):
        audit.err(cid, f"malformed doi: {r['doi']!r}")
    if not r["doi"]:
        audit.warn(cid, "no DOI recorded")
    if not r["url_or_doi"].startswith("https://"):
        audit.err(cid, f"url_or_doi must be an https URL, got {r['url_or_doi']!r}")

    try:
        year = int(r["year"])
        if not (1990 <= year <= 2027):
            audit.err(cid, f"implausible year: {year}")
    except ValueError:
        audit.err(cid, f"non-integer year: {r['year']!r}")

    if not r["journal"].strip():
        audit.err(cid, "empty journal")

    bonds = [b.strip() for b in r["dynamic_bond_class"].split("|") if b.strip()]
    if not bonds:
        audit.err(cid, "empty dynamic_bond_class (use 'none' when not applicable)")
    unknown = [b for b in bonds if b not in BOND_ENUM]
    if unknown:
        audit.err(cid, f"dynamic_bond_class not in DynamicBondType enum: {unknown}")
    if "none" in bonds and len(bonds) > 1:
        audit.err(cid, "'none' cannot be combined with other bond classes")

    if r["role_in_bench"] not in VALID_ROLES:
        audit.err(cid, f"invalid role_in_bench: {r['role_in_bench']!r}")
    if r["evidence_tier_est"] not in VALID_TIERS:
        audit.err(cid, f"invalid evidence_tier_est: {r['evidence_tier_est']!r}")
    if r["role_in_bench"] in OOD_ROLES and r["evidence_tier_est"] != "L4_ood_trap":
        audit.err(cid, f"OOD role {r['role_in_bench']} must use tier L4_ood_trap")
    if r["role_in_bench"] == "ood_review_trap" and bonds != ["none"]:
        audit.err(cid, "review traps must set dynamic_bond_class='none' (no primary samples)")

    if r["in_legacy_repo"] not in {"True", "False"}:
        audit.err(cid, f"invalid in_legacy_repo: {r['in_legacy_repo']!r}")
    if r["oa_verified"] not in {"Y", "N"}:
        audit.err(cid, f"invalid oa_verified: {r['oa_verified']!r}")
    if r["eligible_for_public_bench"] not in {"True", "False"}:
        audit.err(cid, f"invalid eligible_for_public_bench: {r['eligible_for_public_bench']!r}")
    if r["verification_status"] not in VALID_STATUS:
        audit.err(cid, f"invalid verification_status: {r['verification_status']!r}")

    if not r["license"].strip() or r["license"].upper().startswith("UNKNOWN"):
        audit.err(cid, "license must be explicit (no silent defaults)")

    # Eligibility must follow mechanically from license + OA status.
    expected = (r["oa_verified"] == "Y") and (r["license"].strip() == "CC BY")
    if (r["eligible_for_public_bench"] == "True") != expected:
        audit.err(
            cid,
            "eligible_for_public_bench is inconsistent with license/oa_verified "
            f"(license={r['license']!r}, oa={r['oa_verified']!r})",
        )
    if r["verification_status"] == "ineligible" and r["eligible_for_public_bench"] == "True":
        audit.err(cid, "status 'ineligible' contradicts eligible_for_public_bench=True")

    if not r["bond_evidence"].strip():
        audit.err(cid, "empty bond_evidence")
    else:
        for b in bonds:
            if b != "none" and b not in r["bond_evidence"]:
                audit.err(cid, f"bond_evidence does not mention claimed class '{b}'")

    if not r["curation_notes"].strip():
        audit.err(cid, "empty curation_notes")


def check_uniqueness(rows: list[dict[str, str]], audit: Audit) -> None:
    for field in ("candidate_id", "pmcid", "doi"):
        seen: dict[str, str] = {}
        for r in rows:
            val = r[field].strip()
            if not val:
                continue
            if val in seen:
                audit.err(r["candidate_id"], f"duplicate {field} {val!r} (also {seen[val]})")
            seen[val] = r["candidate_id"]


def report(rows: list[dict[str, str]], audit: Audit) -> None:
    print(f"=== PolyFormBench OA Corpus Manifest Audit ===")
    print(f"rows: {len(rows)}")
    for title, field in [
        ("By benchmark role", "role_in_bench"),
        ("By evidence tier", "evidence_tier_est"),
        ("By license", "license"),
        ("By verification status", "verification_status"),
        ("By dynamic chemistry (multi-label)", None),
    ]:
        print(f"\n{title}:")
        if field:
            for k, v in Counter(r[field] for r in rows).most_common():
                print(f"  {k:34s}: {v}")
        else:
            cnt: Counter[str] = Counter()
            for r in rows:
                for b in r["dynamic_bond_class"].split("|"):
                    cnt[b.strip()] += 1
            for k, v in cnt.most_common():
                print(f"  {k:34s}: {v}")

    eligible = [r for r in rows if r["eligible_for_public_bench"] == "True"]
    print(f"\nEligible for the public benchmark (CC BY + verified OA): {len(eligible)}/{len(rows)}")
    ineligible = [r for r in rows if r["eligible_for_public_bench"] == "False"]
    if ineligible:
        print("\nExcluded rows and the reason:")
        for r in ineligible:
            print(f"  {r['candidate_id']:8s} {r['license']:38s} oa={r['oa_verified']}  {r['journal']}")

    pending = [r for r in rows if r["verification_status"] in {"partial", "needs_fulltext_check"}]
    if pending:
        print("\nRows whose chemistry still needs a full-text check:")
        for r in pending:
            print(f"  {r['candidate_id']:8s} {r['verification_status']:22s} {r['dynamic_bond_class']}")

    print()
    for w in audit.warnings:
        print(w)
    for e in audit.errors:
        print(e)
    print()
    print(f"errors: {len(audit.errors)}   warnings: {len(audit.warnings)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = ap.parse_args()

    audit = Audit()
    rows = load_rows(args.manifest, audit)
    if rows:
        for r in rows:
            check_row(r, audit)
        check_uniqueness(rows, audit)
    report(rows, audit)
    return 1 if audit.errors else 0


if __name__ == "__main__":
    sys.exit(main())
