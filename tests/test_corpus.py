"""Tests for the M2 corpus manifest and its validator.

The validator lives in ``scripts/curate_oa_corpus.py``; these tests run it against the
shipped manifest and against deliberately corrupted copies, so the failure modes that
damaged the v0 manifest (silent column shift, enum drift, license inconsistency) cannot
come back unnoticed.
"""

from __future__ import annotations

import csv
import importlib.util
import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = REPO_ROOT / "data" / "corpus" / "oa_candidates_v1.csv"


def _load_validator():
    spec = importlib.util.spec_from_file_location(
        "curate_oa_corpus", REPO_ROOT / "scripts" / "curate_oa_corpus.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


validator = _load_validator()


def _run(path: Path) -> tuple[int, list[str], list[str]]:
    audit = validator.Audit()
    rows = validator.load_rows(path, audit)
    if rows:
        for r in rows:
            validator.check_row(r, audit)
        validator.check_uniqueness(rows, audit)
    return (1 if audit.errors else 0), audit.errors, audit.warnings


def _corrupt(tmp_path: Path, mutate) -> Path:
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = list(rows[0].keys())
    rows = mutate(rows)
    out = tmp_path / "corrupt.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return out


def test_shipped_manifest_is_valid() -> None:
    code, errors, warnings = _run(MANIFEST)
    assert code == 0, f"manifest errors: {errors}"
    assert warnings == [], f"manifest warnings: {warnings}"


def test_manifest_rows_are_all_present_and_unique() -> None:
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 43
    assert len({r["candidate_id"] for r in rows}) == 43
    assert len({r["pmcid"] for r in rows if r["pmcid"]}) == len([r for r in rows if r["pmcid"]])


def test_manifest_has_no_silent_column_shift() -> None:
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        raw = list(csv.reader(f))
    header = raw[0]
    assert all(len(r) == len(header) for r in raw[1:])


def test_every_bond_class_exists_in_schema() -> None:
    from polyformbench.schema import DynamicBondType

    enum = {e.value for e in DynamicBondType}
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for b in r["dynamic_bond_class"].split("|"):
                assert b.strip() in enum, f"{r['candidate_id']}: {b} missing from DynamicBondType"


def test_review_traps_declare_no_dynamic_bond() -> None:
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    reviews = [r for r in rows if r["role_in_bench"] == "ood_review_trap"]
    assert len(reviews) >= 1
    for r in reviews:
        assert r["dynamic_bond_class"] == "none"


def test_eligibility_follows_license_and_oa_status() -> None:
    with open(MANIFEST, "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            expected = r["oa_verified"] == "Y" and r["license"].strip() == "CC BY"
            assert (r["eligible_for_public_bench"] == "True") == expected, r["candidate_id"]


def test_validator_catches_unquoted_comma_column_shift(tmp_path: Path) -> None:
    """Reproduce the v0 defect: a comma inside curation_notes splits the row."""
    out = tmp_path / "shifted.csv"
    text = MANIFEST.read_text(encoding="utf-8").splitlines()
    # Append an unquoted comma to the last field of the first data row.
    lines = text[:]
    lines[1] = lines[1] + ", extra unquoted text"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    code, errors, _ = _run(out)
    assert code == 1
    assert any("column count" in e for e in errors)


def test_validator_catches_enum_drift(tmp_path: Path) -> None:
    def mutate(rows):
        rows[0]["dynamic_bond_class"] = "vinylogous_urethane_typo"
        rows[0]["bond_evidence"] = "vinylogous_urethane_typo: \"x\""
        return rows

    code, errors, _ = _run(_corrupt(tmp_path, mutate))
    assert code == 1
    assert any("not in DynamicBondType enum" in e for e in errors)


def test_validator_catches_license_eligibility_inconsistency(tmp_path: Path) -> None:
    def mutate(rows):
        for r in rows:
            if r["license"] == "CC BY-NC":
                r["eligible_for_public_bench"] = "True"
                break
        return rows

    code, errors, _ = _run(_corrupt(tmp_path, mutate))
    assert code == 1
    assert any("inconsistent with license" in e for e in errors)


def test_validator_catches_missing_license(tmp_path: Path) -> None:
    def mutate(rows):
        rows[3]["license"] = "UNKNOWN"
        rows[3]["eligible_for_public_bench"] = "False"
        return rows

    code, errors, _ = _run(_corrupt(tmp_path, mutate))
    assert code == 1
    assert any("license must be explicit" in e for e in errors)


def test_validator_catches_duplicate_identifier(tmp_path: Path) -> None:
    def mutate(rows):
        rows[1]["pmcid"] = rows[0]["pmcid"]
        return rows

    code, errors, _ = _run(_corrupt(tmp_path, mutate))
    assert code == 1
    assert any("duplicate pmcid" in e for e in errors)


def test_validator_catches_ood_tier_mismatch(tmp_path: Path) -> None:
    def mutate(rows):
        for r in rows:
            if r["role_in_bench"].startswith("ood_"):
                r["evidence_tier_est"] = "L1_text_table"
                break
        return rows

    code, errors, _ = _run(_corrupt(tmp_path, mutate))
    assert code == 1
    assert any("L4_ood_trap" in e for e in errors)


def test_cli_exit_code_is_zero_for_shipped_manifest() -> None:
    import subprocess
    import sys

    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "curate_oa_corpus.py")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "errors: 0" in proc.stdout
