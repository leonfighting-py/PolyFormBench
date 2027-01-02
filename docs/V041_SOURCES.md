# v0.4.1 development inputs and review queue

The development set contains 25 papers, including four paper-level scope traps. Its 129 sample records include controls, composites and separately labelled comparison conditions. They are not a count of unique polymers. There are 528 component records, 200 treatment branches and 524 measurements. Human sign-off is pending for all 25 papers.

## Reproduce the input set

Run `python scripts/prepare_inputs.py` from the checkout after installing the project dependencies. Give the extractor only `outputs/v0.4.1/inputs/`. The adjacent `review.json` contains reference information and must stay with the evaluator. No model or network is involved. Article licenses vary. See the individual papers before redistributing source material.

The [manifest](../data/sources_v041.json) pins 25 PMC XML objects and two supplements by URL and SHA-256. It contains source-derived line edits against the original Markdown, plus hashes before and after applying them. The XML renderer expands row and column spans, restores numbered RSC labels from explicit XML IDs, separates tables embedded in paragraphs and includes tables under back matter. The two SI excerpts use normalized headers. The development inputs contain text, captions and selected tables. They exclude images and do not represent complete SI coverage.

To independently regenerate the manifest, place the pinned XML, PDF and DOCX files in one directory under their URL basenames. Use Poppler's `pdftotext` and the following commands. No source download is required for regular checks.

```bash
python scripts/freeze_sources.py /path/to/sources outputs/regenerated.json
cmp data/sources_v041.json outputs/regenerated.json
```

Use `load_gold_suite()` for the current drafts. The original paper builders and `data/papers` are frozen for `load_gold_suite("v0.4")` and `python scripts/replay_dev.py`. Historical simulations retain their original scoring convention and known input gaps. Never use them as new extraction results. The evaluation summary records the bundle, scorer, suite fingerprint and RDKit version. A bundle receipt in the prediction directory is checked when provided. For external unversioned predictions the caller must establish the input provenance.

## Evidence audit

| v0.4 problem | Paper IDs | Anchors | v0.4.1 treatment |
|---|---|---:|---|
| Missing back-matter tables | PMC7240400, PMC11280686, PMC9414639 | 161 | Restore tables. Move the 87.8% recovery claim to Section 3.5 of PMC9414639. |
| Flattened inline tables | PMC12475146 | 54 | Restore three tables and resolve test numbers 10* and 11*. |
| Missing numbered labels | PMC9042070, PMC9733714, PMC8979244, PMC9969235 | 111 | Recover the publisher's tab IDs. |
| Missing SI table | PMC11851271 | 2 | Add the six sample rows and replace the two incomplete feed anchors. |

These 328 historical flags describe input access. Rebuilding the annotations changes the denominator. The current preflight resolves **531 main-table and 55 SI anchors** to a row, column and value, including 97 Table 2 measurements for PMC7240400. Rows and columns in the review JSON start at one, include header rows and omit the Markdown divider. Locators use sample identifiers, treatment or cycle where applicable, and fixed column mappings tied to the hashed tables. They never select a cell by similarity to the answer. Conversions include CNF mass per 100 parts of resin, gel content as 100 minus extractables and the mmol entry inside a mass/amount pair.

The remaining **466 prose anchors** comprise 292 numeric token checks, 168 identity-only references without an amount, five derived BuOBrs amounts and one crosslink-density conversion. A numeric token anywhere in prose is weak evidence. It does not establish sample attribution, structural identity or protocol correctness. Missing evidence blocks the affected paper and run-level aggregation on v0.4.1. For a matched component with an unknown reference amount the feed metric ignores that amount on both sides. Unmatched extra feeds still count. This is a development check, not a publication score.

## Expert decisions before release

| Check | Draft treatment and review task |
|---|---|
| [Zhang et al., SI S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11851271.1/RA-015-D4RA09084E-s001.pdf) | Section 2.2 gives a generic recipe without a sample ID. Use S1 for sample-specific amounts, including D8A2WPU with 17.6 mmol DMG and 4.4 mmol AGM. Verify discrepancies with prose. Three new rows have no digitized curve endpoints. D0A10WPU contains no DMG. |
| [Yuan et al., SI S2 and S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12786329.1/ADVS-13-e16901-s004.docx) | S2 adds rows 1, 3, 4 and 5. Rows 6 and 7 use 1.1 equivalents of mPPG in S2 while Fig. 2A uses 1. Check endpoint linkage, possible overlap with the two Fig. 2B comparison labels and the photoinitiator name. The current schema represents an mPPG chain by its PPG precursor. S3 gives precursor batch masses. The earlier assumed AAEM molar amount is unscored. |
| PMC12245132 | Use Table 1 for pristine elongation and Table 2 for reprocessed samples. Check the 302/301 and 385/384 differences for the pristine controls. |
| PMC8434390 and PMC11280686 | Two V07 warnings are retained. The articles report reprocessed strengths of 3.39 MPa for WPU2 and 20.14 MPa for EPU–DA–05CNF. Recheck comparability before interpreting increases. |
| [All review sheets](../data/gold/audit_sheets) | Verify completeness, chemical structures, units, treatment linkage and scope decisions against original sources. Difficulty tiers remain provisional. Record genuine expert sign-off separately from machine checks. |

The v0.5 experiments will require pinned upstream software, comparable input access and separate held-out data for generalization claims. No third-party model was evaluated for this revision.
