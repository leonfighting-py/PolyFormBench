"""Rebuild v0.4.1 input deltas from local primary sources, independent of annotations."""

import argparse
import difflib
import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.fetch_pmc_corpus import ROOT, jats_xml_to_markdown

S3 = "https://pmc-oa-opendata.s3.amazonaws.com"
SI = "RA-015-D4RA09084E-s001.pdf"


def si_table(pdf):
    page = subprocess.check_output(["pdftotext", "-f", "1", "-l", "1", "-layout", str(pdf), "-"], text=True)
    columns = ["IPDI", "PTMG", "DMPA", "DMG", "AGM", "TEA"]
    rows = [line.split() for line in page.splitlines()]
    data = [r for r in rows if r and re.fullmatch(r"D\d+A\d+WPU", r[0])]
    if not (
        "Table S1" in page
        and "(mmol)" in page
        and any(r[1:] == columns for r in rows)
        and len(data) == len({r[0] for r in data}) == 6
        and all(len(r) == 7 and all(re.fullmatch(r"\d+\.\d+", x) for x in r[1:]) for r in data)
    ):
        raise ValueError("Unexpected SI page layout")
    lines = ["", "## Supplementary information", "", "### Table S1: Reactant amounts (mmol)", ""]
    for row in [["Sample", *columns], ["---"] * 7, *data]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines) + "\n"


def dlp_tables(docx):
    from zipfile import ZipFile

    with ZipFile(docx) as archive:
        doc = ET.fromstring(archive.read("word/document.xml"))
    for el in doc.iter():
        el.tag = el.tag.split("}")[-1]
    body = list(doc.find("body"))
    lines = ["", "## Supplementary information", ""]
    for label, title, columns, count in [
        (
            "S2",
            "Polymer formulations (molar ratios)",
            ["Formulation", "Crosslinker (g/mol)", "mPPG", "EGMEA", "IBOA"],
            7,
        ),
        ("S3", "Crosslinker synthesis (90% functionalization)", ["PPG (g/mol)", "PPG (g)", "AAEM (g)"], 3),
    ]:
        (i,) = [n for n, el in enumerate(body) if "".join(el.itertext()).startswith(f"Table {label}.")]
        table = body[i + 1]
        rows = [["".join(c.itertext()).strip() for c in tr.findall("tc")] for tr in table.findall("tr")][1:]
        if label == "S3":
            rows = [r[1:] for r in rows]
        if len(rows) != count or any(len(r) != len(columns) for r in rows):
            raise ValueError(f"Unexpected layout for {label}")
        lines += [f"### Table {label}: {title}", ""]
        for row in [columns, ["---"] * len(columns), *rows]:
            lines.append("| " + " | ".join(row) + " |")
        if label == "S2":
            lines += ["", "BAPO at 2.5 wt% relative to the combined crosslinker and monomer mass."]
        lines.append("")
    return "\n".join(lines)


def changes(old, new):
    # Offsets are frozen line numbers in the original input, before any edits.
    lines = new.splitlines(keepends=True)
    matcher = difflib.SequenceMatcher(None, old.splitlines(keepends=True), lines, autojunk=False)
    return [[a, b, "".join(lines[c:d])] for op, a, b, c, d in matcher.get_opcodes() if op != "equal"]


def build(src):
    papers = {}
    for path in sorted((ROOT / "data/papers").glob("PMC*.md")):
        pid = path.stem
        raw = (src / f"{pid}.1.xml").read_bytes()
        root = ET.fromstring(raw)
        doi = root.findtext(".//article-id[@pub-id-type='doi']")
        old = path.read_text(encoding="utf-8")
        if not doi or f"`{doi.lower()}`" not in old.lower():
            raise ValueError(f"DOI mismatch for {pid}")
        new = jats_xml_to_markdown(raw, pid)
        record = {
            "doi": doi,
            "xml": f"{S3}/{pid}.1/{pid}.1.xml",
            "xml_sha256": sha256(raw).hexdigest(),
            "authors": [x.text for x in root.findall(".//article-meta/contrib-group/contrib/name/surname")],
            "base_sha256": sha256(old.encode()).hexdigest(),
        }
        if pid == "PMC11851271":
            pdf = src / SI
            new += si_table(pdf)
            record.update(si=f"{S3}/{pid}.1/{SI}", si_sha256=sha256(pdf.read_bytes()).hexdigest())
        if pid == "PMC12786329":
            docx = src / "ADVS-13-e16901-s004.docx"
            new += dlp_tables(docx)
            record.update(si=f"{S3}/{pid}.1/{docx.name}", si_sha256=sha256(docx.read_bytes()).hexdigest())
        record["input_sha256"] = sha256(new.encode()).hexdigest()
        record["edits"] = changes(old, new)
        papers[pid] = record
    return papers


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(build(args.src), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
