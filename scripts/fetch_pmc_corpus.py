#!/usr/bin/env python3
"""Download and freeze clean primary-text Markdown bundles from NCBI PMC JATS XML.

Use prepare_inputs.py for scoring. Fresh downloads are outside frozen bundles.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.gold import list_gold_paper_ids  # noqa: E402


EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid}"


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _elem_text(elem: ET.Element | None) -> str:
    if elem is None:
        return ""
    return _clean_text("".join(elem.itertext()))


def _render_table_wrap(tw: ET.Element) -> str:
    label = _elem_text(tw.find("label"))
    # RSC uses tab1, tab2 etc. without a label. Never guess by display order.
    match = re.fullmatch(r"tab(\d+)", tw.get("id", ""), re.I)
    if not label and match:
        label = f"Table {match[1]}"
    caption = _elem_text(tw.find("caption"))
    header_line = f"### {label or 'Table'}" + (f": {caption}" if caption else "")
    lines: List[str] = ["", header_line, ""]

    table = tw.find(".//table")
    if table is not None:
        rows: List[List[str]] = []
        pending = {}
        for row_index, tr in enumerate(table.findall(".//tr")):
            cells = pending.pop(row_index, {})
            col = 0
            for cell in tr:
                if cell.tag not in {"th", "td"}:
                    continue
                while col in cells:
                    col += 1
                value = _elem_text(cell).replace("|", "\\|")
                width = max(1, int(cell.get("colspan", "1")))
                height = max(1, int(cell.get("rowspan", "1")))
                for offset in range(height):
                    target = pending.setdefault(row_index + offset, {}) if offset else cells
                    for index in range(col, col + width):
                        if index in target:
                            raise ValueError(f"Overlapping cells in {label}")
                        target[index] = value
                col += width
            if cells:
                rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
        if rows:
            max_cols = max(len(r) for r in rows)
            norm_rows = [r + [""] * (max_cols - len(r)) for r in rows]
            lines.append("| " + " | ".join(norm_rows[0]) + " |")
            lines.append("| " + " | ".join(["---"] * max_cols) + " |")
            for r in norm_rows[1:]:
                lines.append("| " + " | ".join(r) + " |")

    foot = tw.find("table-wrap-foot")
    if foot is not None:
        ft = _elem_text(foot)
        if ft:
            lines.append(f"\n*Table footnote:* {ft}")
    lines.append("")
    return "\n".join(lines)


def _render_fig(fig: ET.Element) -> str:
    label = _elem_text(fig.find("label"))
    caption = _elem_text(fig.find("caption"))
    if not (label or caption):
        return ""
    return f"\n> **[{label or 'Figure'}]** {caption}\n"


def _render_section(sec: ET.Element, level: int = 2) -> List[str]:
    out: List[str] = []
    title = _elem_text(sec.find("title"))
    if title:
        out.append(f"\n{'#' * min(level, 4)} {title}\n")
    for child in sec:
        tag = child.tag
        if tag == "title":
            continue
        elif tag == "p":
            txt = _elem_text(child)
            if txt:
                out.append(txt + "\n")
        elif tag == "table-wrap":
            out.append(_render_table_wrap(child))
        elif tag == "fig":
            ft = _render_fig(child)
            if ft:
                out.append(ft)
        elif tag == "sec":
            out.extend(_render_section(child, level=level + 1))
        elif tag == "list":
            for li in child.findall(".//list-item"):
                t = _elem_text(li)
                if t:
                    out.append(f"- {t}")
            out.append("")
    return out


def jats_xml_to_markdown(xml_bytes: bytes, pmcid: str) -> str:
    root = ET.fromstring(xml_bytes)
    for el in root.iter():
        el.tag = el.tag.rsplit("}",1)[-1]
    article = root if root.tag=="article" else root.find(".//article")
    if article is None:
        raise ValueError(f"No <article> element found in JATS XML for {pmcid}")

    article_type = article.attrib.get("article-type", "unknown")
    title = _elem_text(article.find(".//article-title"))
    journal = _elem_text(article.find(".//journal-title"))
    doi = ""
    for aid in article.findall(".//article-id"):
        if aid.attrib.get("pub-id-type") == "doi":
            doi = _elem_text(aid)
            break

    year = ""
    for pd in article.findall(".//pub-date"):
        y = pd.find("year")
        if y is not None and _elem_text(y):
            year = _elem_text(y)
            break

    lic = _elem_text(article.find(".//license"))
    abstract = _elem_text(article.find(".//abstract"))

    lines: List[str] = [
        f"# {title}",
        "",
        f"- **PMCID:** `{pmcid}`",
        f"- **DOI:** `{doi}`",
        f"- **Journal:** {journal} ({year})",
        f"- **Article Type (JATS):** `{article_type}`",
    ]
    if lic:
        lines.append(f"- **License:** {lic[:240]}")
    lines.append("")

    if abstract:
        lines.extend(["## Abstract", "", abstract, ""])

    # Some publishers nest tables in paragraphs or wrapper groups. Hoist
    # these before itertext() flattens their headers into unstructured text.
    extras = []
    def detach_nested(parent, visible):
        for child in list(parent):
            if child.tag == "table-wrap" and not visible:
                extras.append(_render_table_wrap(child))
                idx = list(parent).index(child)
                previous = parent[idx-1] if idx else None
                if previous is None:
                    parent.text = (parent.text or "") + (child.tail or "")
                else:
                    previous.tail = (previous.tail or "") + (child.tail or "")
                parent.remove(child)
            elif child.tag != "table-wrap":
                detach_nested(child, visible and child.tag == "sec")

    body = article.find(".//body")
    if body is not None:
        detach_nested(body, True)
        for child in body:
            if child.tag == "sec":
                lines.extend(_render_section(child, level=2))
            elif child.tag == "p":
                txt = _elem_text(child)
                if txt:
                    lines.append(txt + "\n")
            elif child.tag == "table-wrap":
                lines.append(_render_table_wrap(child))
            elif child.tag == "fig":
                ft = _render_fig(child)
                if ft:
                    lines.append(ft)

    # Include floated tables/figures (floats-group) if publisher separated them from body
    floats = article.find(".//floats-group")
    if floats is not None:
        detach_nested(floats, True)
        for child in floats:
            if child.tag == "table-wrap":
                lines.append(_render_table_wrap(child))
            elif child.tag == "fig":
                ft = _render_fig(child)
                if ft:
                    lines.append(ft)

    # MDPI deposits some primary data tables in back/sec, outside body.
    back = article.find("back")
    if back is not None:
        extras.extend(_render_table_wrap(t) for t in back.iter("table-wrap"))
    lines.extend(extras)
    return "\n".join(lines).strip() + "\n"


def fetch_one(pmcid: str, out_dir: Path, force: bool = False) -> tuple[str, int, str]:
    md_path = out_dir / f"{pmcid}.md"
    if md_path.exists() and not force and md_path.stat().st_size > 1000:
        return pmcid, md_path.stat().st_size, "cached"

    url = EFETCH_URL.format(pmcid=pmcid)
    req = urllib.request.Request(url, headers={"User-Agent": "PolyFormBench/0.3 (academic open-access benchmark)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_bytes = resp.read()

    md = jats_xml_to_markdown(xml_bytes, pmcid)
    if len(md) < 800:
        return pmcid, len(md), "WARNING_SHORT_OR_RESTRICTED"
    md_path.write_text(md, encoding="utf-8")
    return pmcid, len(md), "downloaded"


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch and freeze PMC OA JATS Markdown corpus.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "fetch")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--delay", type=float, default=0.45, help="NCBI rate-limit politeness delay (s)")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    pmcids = list_gold_paper_ids()
    print(f"=== Freezing PMC JATS Markdown Corpus ({len(pmcids)} papers) ===")
    failures = []
    for pid in pmcids:
        try:
            _, n_bytes, status = fetch_one(pid, args.out_dir, force=args.force)
            print(f"{pid:14s} | {n_bytes:8d} bytes | {status}")
            if status.startswith("WARNING"):
                failures.append((pid, status))
        except Exception as exc:
            print(f"{pid:14s} | ERROR: {exc}")
            failures.append((pid, str(exc)))
        time.sleep(args.delay)

    print(f"\nDone. {len(pmcids) - len(failures)}/{len(pmcids)} full-text Markdown files ready in {args.out_dir}")
    if failures:
        print("Issues:", failures)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
