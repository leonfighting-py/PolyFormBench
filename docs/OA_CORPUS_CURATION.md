# M2: Open-Access Corpus Curation Protocol

## 1. Core Selection Principles

1. **Verifiable open access, not assumed open access.** Every paper in the public
   `PolyFormBench` evaluation suite must be open access *and* licensed CC BY, verified
   against Europe PMC (`isOpenAccess`, `license`) or Crossref. The previous claim of a
   "100% CC-BY" pool was wrong: of the 43 candidates only **27** are CC BY. The manifest
   therefore carries explicit `license`, `oa_verified` and `eligible_for_public_bench`
   columns, and `scripts/curate_oa_corpus.py` fails if eligibility does not follow
   mechanically from license + OA status.
2. **Exhaustive per-paper annotation (not cherry-picked rows).** Unlike historical ML
   datasets (average 1.64 samples/paper), every in-scope paper in `PolyFormBench` must
   have **all** synthesized formulations and **all** pristine + healing/reprocessing
   branches annotated to evaluate true Recall and Precision.
3. **Stratified scientific difficulty tiers.** The domain boundary itself (which material
   systems are OOD, and how OOD behaviour is scored) is specified in
   [OOD_SCOPE_POLICY.md](./OOD_SCOPE_POLICY.md).
   - **`L1_text_table`**: complete formulation and properties in main-text paragraphs and tables.
   - **`L2_cross_si`**: feed tables, $M_n$, or full mechanical/healing tables require
     cross-document assembly between manuscript and SI.
   - **`L3_multimodal_scheme_chart`**: custom monomer structures appear only in reaction
     schemes and/or recovery values appear only in charts.
   - **`L4_ood_trap`**: domain-boundary stress tests — pure OOD nanocomposites, pure OOD
     hydrogels/organogels, mixed neat+composite papers, and review-article traps.
4. **Chemistry labels are evidence-backed.** Every claimed dynamic bond class must be
   supported by a quote from the paper's title/abstract recorded in `bond_evidence`.
   Rows where the abstract does not support the claim are marked
   `verification_status=partial` or `needs_fulltext_check` and must be re-derived from the
   full text before entering `data/gold/`.
5. **Review traps declare no chemistry.** A review yields no primary samples, so
   `dynamic_bond_class` must be `none` for `ood_review_trap` rows (enforced by the validator).

## 2. Current Pool (`data/corpus/oa_candidates_v1.csv`)

43 candidates, 2016–2026, 15 dynamic chemistries.

| Dimension | Breakdown |
|---|---|
| License | CC BY 27 · CC BY-NC 11 · CC BY-NC-ND 3 · ACS AuthorChoice (no CC) 1 · not OA 1 |
| Eligible for the public benchmark | **27 / 43** |
| Benchmark role | in_scope_neat 28 · mixed_neat_and_composite 6 · ood_hydrogel 4 · ood_nanocomposite 3 · ood_review_trap 2 |
| Verification status | verified 23 · partial 1 · needs_fulltext_check 3 · ineligible 16 |

Excluded rows and why (see `license` / `oa_verified` columns):

* **CC BY-NC (11)** — no commercial reuse; requires an explicit legal decision before any
  public release.
* **CC BY-NC-ND (3)** — no derivatives; the strictest constraint and the one most
  incompatible with a redistributable benchmark.
* **ACS AuthorChoice (1)** — free to read but not CC-licensed.
* **Not open access (1)** — a JoVE protocol paper that was also mis-described as a
  *Scientific Reports* polyurethane article.

**Consequence for the paper:** the target of 35–40 gold papers cannot be met from the
current CC BY subset alone. **Owner decision (2026-12-29):** the CC BY pool will be topped
up during M3/M4, so the 27/43 figure is a curation backlog rather than a blocker. Until then
the non-CC BY rows stay in the manifest with `eligible_for_public_bench=False` for audit
purposes, and only eligible rows may enter `data/gold/` or any public release. If topping up
proves slower than expected, the fallback is (b) keep the NC rows as a separate,
non-redistributed evaluation split and state the split explicitly.

## 3. Corrections applied when moving v0 → v1

| Row | Change | Evidence |
|---|---|---|
| PFB-003 | `disulfide` → `hydrogen_bond` | abstract describes carbamate chain extenders (BDM/BDH) + H-bonding; no S–S chemistry |
| PFB-007 | `disulfide` → `diselenide`, PMCID added | title: "Cross-Linked by Alkyl Diselenide" (PMC6572199) |
| PFB-010 | flagged ineligible, journal corrected | JoVE protocol on rubber; `isOpenAccess=N` |
| PFB-011 | PMCID added | PMC12298714 |
| PFB-015 | broken RSC search URL → DOI `10.1039/d6ra00787b` | Crossref: RSC Adv. 2026, 16(18), 16586–16594 |
| PFB-019 / PFB-040 | DOI recovered | Crossref (`10.1021/acsomega.6c07945`, `10.3390/gels12060555`) |
| PFB-024 | `transesterification` → `phenol_carbamate` | abstract: "dissociation temperature of phenol-carbamate bonds" |
| PFB-025 | `transesterification` → `transcarbonation`; journal corrected to Frontiers in Chemistry | abstract: "transcarbonation exchange reactions" |
| PFB-027 | in-scope → `ood_review_trap` (L4) | title: "... — A Review" |
| PFB-029 | `hydrogen_bond` → `dynamic_thiourea` | abstract: "reversible thiourea units" |
| PFB-034 | `ionic_interaction` → `transalkylation`; role → `ood_hydrogel` (**scope change, needs owner confirmation**) | abstract: "associative S-transalkylation"; material is an ionogel |
| PFB-035 | `metal_coordination` → `pnictogen_bond`; journal corrected to Chemical Science | abstract: "pnictogen-bonding-crosslinked polymer networks" |
| PFB-041 | `hydrogen_bond` → `none` | UV-crosslinked polyelectrolyte hydrogel protocol; no dynamic bond |
| PFB-043 | bond class → `none` | review trap rule (see §1.5) |
| 9 rows | journal **substantively** corrected | Europe PMC journal titles: PFB-010 JoVE, PFB-025 Frontiers in Chemistry, PFB-027 Polymers, PFB-032 Research, PFB-033 Nanomaterials, PFB-034 RSC Advances, PFB-035 Chemical Science, PFB-040 Gels, PFB-042 ACS Omega |
| 17 rows | journal name normalised | e.g. "Polymers (MDPI)" → "Polymers", "PNAS / PMC" → "PNAS" |
| 5 rows | year corrected to the verified publication year | Europe PMC `pubYear` (PFB-004/009/023/026/040) |
| 10 rows | dynamic bond class corrected | see rows above |
| 5 rows | CSV column shift repaired | unquoted commas inside `curation_notes` |

In total **26 of 43 rows** changed in at least one metadata field, and **10 rows** had a
wrong dynamic-chemistry label — the single most consequential finding of the M2 audit,
because a benchmark whose labels are wrong measures the wrong thing.

## 4. Multi-Agent Pre-Annotation + Human Sign-Off SOP (M3)

For each paper entering `data/gold/`:

1. **Dual-agent pre-extraction.** Two independent model families parse the full manuscript
   and SI into `PaperExtraction` records with field-level `Provenance`.
2. **Deterministic verification gate.** Run `polyformbench.verify_paper()` (V00–V17) to
   flag SMILES errors, dynamic-bond mismatches, stoichiometric discrepancies and
   physical-bound violations.
3. **Diff & human audit sheet.** Auto-generate a per-paper discrepancy sheet highlighting
   (a) agent disagreements, (b) every verifier warning/error, (c) every custom monomer SMILES.
4. **Expert sign-off.** A domain expert checks flagged items and spot-checks agreements
   against the primary PDF/SI, commits the final Ground Truth to `data/gold/<paper_id>.json`,
   and logs the correction rate in `AUDIT_LOG.md`.
5. **Only `eligible_for_public_bench=True` rows may be released publicly.**
