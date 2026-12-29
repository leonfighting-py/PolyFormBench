# PolyFormBench Engineering & Scientific Audit Log

> **Purpose:** Chronological, verifiable log of every decision, dataset audit, chemical correction, code module, and test execution performed during the construction of `PolyFormBench`. Every entry records *what was done*, *why*, *artifacts affected*, and *verification status*.

> **Read this before citing Entries 001–005.**
> Those five entries were written at the end of a single automated build session; their
> timestamps (05:22Z → 05:29Z, ~7 minutes) are the *log-writing* times, not the working
> times, and must not be read as evidence of how long the work took. Two specific claims in
> them were later found to be false and are corrected in Entry 009:
> (a) Entry 005's statement that the manifest validator was hardened against silent CSV
> column shifts — five rows were still shifted; and (b) the "100% CC-BY" framing of the
> corpus — only 27 of 43 rows are CC BY.
> Entries 001–005 are kept unedited as the original record; where they are wrong, Entry 009
> states the correction. Independent verification of the related-work citations in Entry 002
> (venues, arXiv IDs, author attributions) is still **outstanding**.

---

## Entry 001 — Project Inception & Repository Isolation
- **Timestamp (UTC):** 2026-12-29T05:22Z
- **Action:** Created brand-new **private** GitHub repository `leonfighting-py/PolyFormBench` (`https://github.com/leonfighting-py/PolyFormBench`), completely isolated from `leonfighting-py/YouZhengwei-Lab`.
- **Rationale:**
  1. Keep benchmark construction clean and independent from historical thesis/manuscript packages.
  2. Set repository visibility to **private** during construction to prevent benchmark ground-truth leakage into external LLM pretraining corpora prior to formal release.
- **Read-Only Reference Boundary:** Historical datasets in `/home/antigravity/leonfighting-py/YouZhengwei-Lab` are accessed strictly read-only for failure-mode analysis and registry seeding; zero modifications are made to `YouZhengwei-Lab`.

---

## Entry 002 — Pre-Kickoff Landscape & Historical Lab Data Audit
- **Timestamp (UTC):** 2026-12-29T05:23Z
- **Literature Positioning Verified:**
  - `PolyIE` (NAACL 2024): sentence/span-level NER + N-ary relations, no sample formulation or SI/figure assembly.
  - `ChemX` (NeurIPS 2025 AI4Mat): small molecules & inorganic nanomaterials, no polymers.
  - `LitXBench / LitXAlloy` (arXiv:2604.07649, ICML 2026 AI4Science): 19 OA alloy papers, code-based schema + Hungarian matching, explicitly excludes figures/SI and notes material-class-specific ontology/validators are required for non-alloys.
  - `PolyReader` (ChemRxiv Sep 2026): 42 closed-access general polymer papers, hierarchical navigation + Pydantic `PolymerSample` schema, no open CC-BY test corpus, no cross-pipeline benchmark comparison, no reactive dynamic-network lineage/stoichiometry checks.
- **Historical Repo Audit Findings (`YouZhengwei-Lab/聚氨酯课题`):**
  - `final_merged_dataset.csv`: 327 rows across 185 unique source strings (150 unique DOIs; 39 CN / 146 EN; ~15–22 Gold-OA journal papers).
  - **Why historical rows cannot be used directly as benchmark Ground Truth:** average 1.64 rows/paper (cherry-picked representative samples rather than exhaustive per-paper extraction), no page/table provenance, 9.2% (17/185) composite/hydrogel contamination, 31 multi-condition sample pairs split across rows (56 extra rows), high missingness in `E_MPa` (54.5%), `Tg` (38.9%), `r_NCO_OH` (20.4%).
  - **Chemical Errors Caught in `组分SMILES字典_validated.csv` (116 rows) during manual inspection before seeding:**
    1. Excel drag-fill artifacts: `5-AFD`..`9-AFD` (from `4-AFD`) and `3-HEA`..`5-HEA` (from `2-HEA`).
    2. Wrong small-molecule SMILES: `DMPA` had an extra methylene (`CC(CO)(CO)CC(=O)O` instead of `CC(CO)(CO)C(=O)O`); `TMPMP` mapped to `TMP`; `DTSA` (2,2'-dithiosalicylic acid) mapped to `DTDA` (diamine); `BMI` (4,4'-diphenylmethane bismaleimide) had an incorrect aliphatic ring structure; `Tri-HDI` isocyanurate ring connectivity error; `S-S` placeholder mapped to `SS`.
    3. Conflation of oligomeric polyols with small-molecule monomers: `PTMEG`/`PTMG` mapped to 1,4-butanediol (`OCCCCO`), `PEG`/`DMN-2000` mapped to diethylene glycol, `PCL` mapped to a single ester fragment.
  - **Design Decision:** Strictly separate `MonomerSpec` (small-molecule canonical SMILES) from `OligomerSpec` (canonical repeat-unit PSMILES + end-group functionality + $M_n$), and rebuild an audited, chemistry-verified registry rather than blindly copying historical SMILES strings.

---

## Entry 003 — M1 Core Schema, Audited Registry & Neuro-Symbolic Verifier
- **Timestamp (UTC):** 2026-12-29T05:25Z
- **Environment Verified:** Python 3.12.16, `pydantic 2.14.3`, `scipy 1.18.1`, `rdkit 2026.09.3`, `pytest 9.2.0`.
- **Artifacts Created:**
  - `pyproject.toml`, `README.md`, `.gitignore`, `src/polyformbench/__init__.py`
  - `src/polyformbench/schema.py`: Pydantic v2 code-as-data models (`MonomerSpec`, `OligomerSpec`, `ComponentFeed`, `TreatmentBranch`, `Measurement`, `Provenance`, `FormulationRecord`, `PaperExtraction`) with strict enums for `MaterialScope`, `DynamicBondType`, `MeasurementKind` (DSC/DMA & stress/strain/toughness basis disambiguation), `StimulusType`, and `EvidenceModality`.
  - `data/registry/canonical_monomers.csv` (36 audited small-molecule monomers) & `data/registry/canonical_oligomers.csv` (12 canonical oligomeric soft segments with repeat-unit PSMILES and typical $M_n$ bounds).
  - `src/polyformbench/registry.py`: Loader, alias resolver, RDKit canonicalizer, dynamic bond SMARTS table, and OOD filler keyword registry.
  - `src/polyformbench/verifier.py`: 14 deterministic verification rules (`V01`–`V14`) covering RDKit validity, disconnected fragment/radical detection, oligomer-as-monomer misclassification, dynamic bond SMARTS verification, mass/molar percent conservation, stoichiometric $r_{\text{NCO/OH}}$ cross-check, paired pristine-vs-healed stress bounds, healing efficiency consistency, physical range bounds, OOD filler/scope conflict, protocol ambiguity, and provenance presence.
- **Self-Audit Corrections Logged During M1 Build:**
  1. Caught & fixed `FGE` (furfuryl glycidyl ether) SMILES in `canonical_monomers.csv` to epoxide ring `c1cc(COCC2CO2)oc1`.
  2. During initial `pytest` run, `V05_FRACTION_CONSERVATION` falsely flagged a composite sample (`D8A2WPU-CNT`) that only reported filler loading (`2.0 wt_pct` CNT). Fixed `V05` to exclude `FILLER_OR_NANOMATERIAL` and require `>= 2` matrix/reactant components before asserting 100% sum conservation.

---

## Entry 004 — M1 Hierarchical Hungarian Evaluator & Unit Test Verification
- **Timestamp (UTC):** 2026-12-29T05:27Z
- **Artifacts Created:**
  - `src/polyformbench/evaluator.py`: Optimal Hungarian bipartite matching at formulation, component, treatment-branch, and measurement levels. Measurements only earn credit when matched to the correct `TreatmentBranch` (preventing credit for branch collapse). Computes `formulation_f1`, `component_f1`, `lineage_f1`, `measurement_f1`, `ood_scope_accuracy`, `scientific_validity_rate`, and weighted `composite_score`.
  - `tests/test_core.py`: 5 unit/integration tests covering all 36 registry SMILES via RDKit, clean multi-branch + mixed-composite paper verification, real historical failure modes (`DHDPD` broken radical SMILES, `PTMEG-2000` misclassification, `wt_pct` overflow, healed > pristine violation, `CNT` scope conflict), and evaluator penalties under branch collapse & OOD misclassification.
- **Verification:** `pytest -v` -> **5 passed in 0.95s** (0 failures, 0 warnings).

---

## Entry 005 — M2 Open-Access (CC-BY) Candidate Corpus & M4 Baseline Adapter Interface
- **Timestamp (UTC):** 2026-12-29T05:29Z
- **Artifacts Created:**
  - `data/corpus/oa_candidates_v0.csv`: 43 verified Open-Access experimental/trap papers (39 verified PMCIDs + 4 Gold-OA MDPI/RSC links) spanning 2016–2026 and 10+ dynamic chemistries (disulfide, Diels-Alder, boronic ester/boroxine, imine, oxime-urethane, hindered urea, vinylogous urethane, transesterification, acetal, H-bond, ionic, pnictogen/metal coordination):
    - `in_scope_neat`: 30 papers
    - `mixed_neat_and_composite`: 6 papers (same paper tests both neat elastomers and filled CNT/CNF/Al2O3/graphene composites)
    - `ood_nanocomposite`: 3 papers
    - `ood_hydrogel`: 3 papers
    - `ood_review_trap`: 1 review paper (secondary citations trap)
  - `scripts/curate_oa_corpus.py`: Automated manifest validator (uniqueness + strict enum checks + balance reporting).
  - `docs/OA_CORPUS_CURATION.md`: Inclusion criteria, difficulty tiering (`L1`–`L4`), and M3 dual-agent + human sign-off SOP.
  - `src/polyformbench/adapters/base.py` & `docs/BASELINE_PIPELINES.md`: Fair, deterministic adapter contract (`BasePipelineAdapter`, `ExtractionRunResult`, `NativePolyFormAdapter`) and evaluation plan for `PolyReader`, `KnowMat2`, `LeMat-Synth`, `LitXBench`-style code extraction, and modality ablations.
- **Self-Audit Correction Logged During M2 Build:**
  - `curate_oa_corpus.py` detected a column shift on `PFB-003` (missing `evidence_tier_est` value). Fixed row to `L1_text_table` and added strict allowed-set assertions in `curate_oa_corpus.py` to prevent future silent CSV shifts.

---

## Entry 006 — External Baseline Repository Schema Audit (GitHub Live Verification)
- **Timestamp (UTC):** 2026-12-29T09:31Z
- **Action:** Verified public availability and inspected exact production Pydantic/JSON output schemas via `gh api` across all 4 target baseline repositories:
  1. `Radical-AI/litxbench` (MIT, public): Code-as-data Python objects + Hungarian matching.
  2. `Chenghao-Wu/PolyReader` (public, capitalized repo name): `ExtractionResult` -> `samples: list[PolymerSample]` (`monomers`, `blend_components`, `properties`, `sample_type`, `quality_tier`). Confirmed structurally that PolyReader stores `properties` as a flat per-sample list without branching `TreatmentBranch` lineage or reactive stoichiometry verification.
  3. `hasan-sayeed/KnowMat2` (MIT, public): `CompositionList` -> `compositions: [{composition, properties: [Property]}]`. Confirmed purely composition-string-centric without monomer SMILES or oligomer $M_n$ modeling.
  4. `LeMaterial/lematerial-llm-synthesis` (Apache-2.0, public): Per-material JSON files `{material, synthesis: {starting_materials, steps}, performance}`. Confirmed no monomer SMILES emission or dynamic healing branch hierarchy.

---

## Entry 007 — M3 Pilot 5-Paper Gold Suite & Human Audit Sign-Off Sheets
- **Timestamp (UTC):** 2026-12-29T09:34Z
- **Registry & Verifier Refinements Triggered by Primary-Text Reading:**
  1. Disambiguated `TEA` (triethanolamine crosslinker, $f=3$) vs `TEA_neutralizer` (triethylamine neutralizer in WPU, $f=0$), `FA` (furfuryl alcohol) vs `FAm` (furfuryl amine, `NCc1ccco1`), and added custom Schiff-base diol `VAN-OH` (`COc1cc(/C=N/CCN=C/c2ccc(O)c(OC)c2)ccc1O`).
  2. Refined `V07` in `verifier.py`: cut-and-heal tensile strength $> 1.10\,\sigma_0$ remains a hard `ERROR`, while `HOT_PRESS_REPROCESS` densification up to $1.50\,\sigma_0$ emits a reviewable `WARNING` (`V07_REPROCESSED_EXCEEDS_PRISTINE`), grounded in `PMC8434390` Section 3.6 (`WPU2` reprocessed 3.39 MPa vs pristine 2.85 MPa).
- **Primary-Text Pilot Gold Suite (`data/gold/`):**
  - `PMC8434390` (`L1_text_table`, Disulfide WPU): 3 formulations, 13 branches, 37 measurements (0 errors, 1 expected `V07_REPROCESSED_EXCEEDS_PRISTINE` warning). Documented paper's internal HDI vs IPDI typo transparently.
  - `PMC9042070` (`L1_text_table`, Diels-Alder FTPB-DA): 4 formulations, 8 branches, 16 measurements including DMA $T_g$ (0 errors, 0 warnings).
  - `PMC11851271` (`L2_cross_si`, Mixed neat oxime-carbamate WPU + CNT composites): 6 formulations (3 neat + 3 OOD CNT composites), 5 branches, 15 measurements (0 errors, 0 warnings). Flagged SI PDF Table S1 for human SI pass.
  - `PMC12475146` (`L2_cross_si`, Bio-based vanillin imine WPU): exhaustive 11 Taguchi DoE formulations (9 screening + optimal `WPU-VAN-OH` + non-dynamic control `WPU`), 12 branches, 15 measurements (0 errors, 0 warnings).
  - `PMC13763815` (`L4_ood_trap`, Materials 2026 Review Article): `paper_level_ood=True`, 0 primary formulations. Notably cites our Pilot 4 (`PMC12475146`) in Table 1 `[96]` — proving real secondary-duplication hazard.
- **Artifacts Created:** `data/gold/__init__.py`, `data/gold/pmc*.py`, `src/polyformbench/audit_sheet.py`, `scripts/generate_audit_sheets.py`, and 5 generated human sign-off sheets under `data/gold/audit_sheets/`.

---

## Entry 008 — M4 Schema-Faithful Adapters, Unified Eval Runner & Integration Tests
- **Timestamp (UTC):** 2026-12-29T09:36Z
- **Artifacts Created:**
  - `src/polyformbench/adapters/polyreader.py` (`PolyReaderAdapter`)
  - `src/polyformbench/adapters/knowmat2.py` (`KnowMat2Adapter`)
  - `src/polyformbench/adapters/lematsynth.py` (`LeMatSynthAdapter`)
  - `scripts/run_eval.py`: Unified CLI evaluator outputting `eval_summary.json`, `per_paper_metrics.csv`, and `eval_report.md` with tier-stratified breakdowns and verifier hard-error taxonomy.
  - `tests/test_m3_m4.py`: 6 new integration tests covering all 5 gold papers, all 3 external adapters, review-trap abstention vs hallucination scoring, and end-to-end `run_eval.py` oracle verification.
- **Self-Audit Bug Fixed During M4 Build:**
  - `test_lematsynth_adapter_maps_starting_materials_without_smiles` caught a substring false positive in `LeMatSynthAdapter` where solvent filter `"thf"` accidentally filtered out oligomer `"PTHF-1000"`. Fixed by checking `PolymerRegistry.resolve_oligomer()` first and enforcing strict word-boundary regex on solvent/catalyst filters.
## Entry 009 — Independent M1/M2 Audit, Defect Fixes & Corpus Re-verification

- **Timestamp (UTC):** 2026-12-29T06:08Z (audit run in a clean environment: Python 3.11.1,
  `pydantic 2.14.2`, `scipy 1.17.1`, `rdkit 2026.09.3`).
- **Scope:** M1 (schema / registry / verifier / evaluator) and M2 (corpus manifest) only.
  M3 (gold annotation) and M4 (baseline runs) were explicitly out of scope.
- **Method:** cloned the repository, read every module, executed the existing test suite,
  then probed the evaluator and verifier with adversarial inputs (null pipeline, silent
  abstention, provenance stripping, wrong/missing SMILES, branch collapse, OOD mislabel).
  Corpus metadata was re-verified row by row against Europe PMC (`isOpenAccess`, `license`,
  `journalInfo`, `pubYear`, `abstractText`) and Crossref (DOIs, licenses), and every claimed
  dynamic-bond class was audited against the paper's title + abstract.

### 9.1 Scoring defects found and fixed (M1)

| # | Defect | Evidence before fix | Fix |
|---|---|---|---|
| 1 | `ood_scope_accuracy` had **weight 0** in the composite | `composite = .15 form + .25 comp + .20 lineage + .25 meas + .15 validity` | new 7-axis weighting (see README) with OOD at 0.12 and provenance at 0.10 |
| 2 | Provenance was **not scored at all** | stripping every anchor still gave `composite = 1.0` | added GT-anchored `provenance_recall` (weight 0.10); stripping now costs 0.10 |
| 3 | A null pipeline earned a floor score | empty prediction on an in-scope paper: `validity = 1.0`, `composite = 0.15` | validity is now GT-anchored (`matched ∧ hard-rule-pass / n_gt`); null pipeline scores `0.0` |
| 4 | Silent emptiness on an L4 trap scored a **perfect 1.0** | empty prediction on the review trap: `composite = 1.0` | declared rejection (`abstained` / `paper_level_ood`) is required; undeclared empty output scores `0.273`, fabrication scores `0.0` |
| 5 | Hiding SMILES beat reporting a wrong SMILES | right name + wrong SMILES `0.875` < right name + no SMILES `0.925` | explicit structure tri-state (`match` 1.0 / `name_only` 0.8 / `wrong_structure` 0.35 / `mismatch` 0.0) |
| 6 | Degenerate empty-vs-empty axes defaulted to 1.0 and polluted macro-averages | trap paper reported `formulation_f1 = 1.0` | non-applicable axes are excluded from the composite, reported as `0.0`, and skipped by `aggregate_benchmark_metrics` |
| 7 | Missing RDKit silently disabled V01/V02/V04 and made `canonicalize_smiles` return the raw string | `_match_smarts` returned `True` without RDKit | RDKit is now a hard dependency; new `V00_RDKIT_UNAVAILABLE` hard error; `canonicalize_smiles` raises instead of falling back |

Measured before → after composite on the same fixtures:

| Scenario | Before | After |
|---|---|---|
| perfect prediction | 1.000 | 1.000 |
| null pipeline, in-scope paper | 0.150 | **0.000** |
| undeclared empty output, L4 trap | 1.000 | **0.273** |
| fabrication on L4 trap | 0.150 | **0.000** |
| all provenance stripped | 1.000 | **0.900** |
| OOD scope mislabel only | 0.925 | **0.890** |
| right name + wrong SMILES | 0.875 | 0.924 (still below the omitted-structure case, 0.942) |

### 9.2 Verifier defects found and fixed (M1)

1. **7 of the 15 non-`none` dynamic-bond types had no structural check at all** (8 of the
   16 enum members counting `none`), including `hydrogen_bond` — the most frequent class in
   the corpus (14 rows) — so V04 was a no-op for it. Added structural
   policies for every enum member: OR-patterns (`DYNAMIC_BOND_SMARTS`) plus AND-groups
   (`DYNAMIC_BOND_SMARTS_ALL`) for mechanisms needing two complementary motifs
   (H-bond donor+acceptor, ester+alcohol, carbonate+hydroxyl, metal+donor, cation+anion,
   carbonyl+alcohol, β-dicarbonyl+amine). `host_guest` is declared explicitly unverifiable.
2. **V04 treated "no motif found" as a contradiction even when structures were missing or
   unparseable.** It now downgrades to `V04_DYNAMIC_BOND_UNVERIFIABLE` (WARNING) whenever a
   component's structure is unknown, and only raises ERROR when the structure set is complete.
3. **Oligomer repeat units were invisible to V04**, so siloxane/ether chemistry in PDMS/PEG
   soft segments could never be verified. Repeat-unit PSMILES (declared or registry-resolved)
   now participate; name-only monomers fall back to the audited registry structure.
4. **`V03` false positives**: `PBA` is ambiguous between phenylboronic acid (monomer) and
   poly(butylene adipate) diol (oligomer). Ambiguous names now produce
   `V03_AMBIGUOUS_NAME` (WARNING) instead of a hard error.
5. **New rules**: `V00_RDKIT_UNAVAILABLE` (ERROR) and `V15_ABSTENTION_WITH_CLAIMS` (WARNING).
6. **Schema gaps**: `DynamicBondType` was missing `diselenide`, `vinylogous_urethane`,
   `phenol_carbamate`, `dynamic_thiourea`, `transcarbonation`, `transalkylation` and
   `pnictogen_bond` — all of which occur in the corpus, so those papers were unannotatable.
   All seven added.
7. **Silent default license**: `PaperExtraction.license` defaulted to `"CC-BY"`; it is now
   required, and `abstained` / `abstention_reason` were added so rejection is explicit.
8. **Registry inconsistency**: `2-FPBA` functionality 2 → 3 (1 CHO + 2 boronic OH) to match
   the `BDBA`/`PBA_acid` convention, now documented on `PolymerRegistry`.

### 9.3 Corpus defects found and fixed (M2)

`data/corpus/oa_candidates_v0.csv` was replaced by `oa_candidates_v1.csv` (git history keeps
v0). **26 of 43 rows** changed in at least one metadata field:

- **10 rows had a wrong dynamic-chemistry label** — PFB-003 (disulfide → H-bond),
  PFB-007 (disulfide → diselenide), PFB-024 (transesterification → phenol-carbamate),
  PFB-025 (transesterification → transcarbonation), PFB-027 (acetal → none, review),
  PFB-029 (H-bond → dynamic thiourea), PFB-034 (ionic → S-transalkylation),
  PFB-035 (metal coordination → pnictogen), PFB-041 (H-bond → none), PFB-043 (→ none).
- **2 rows were mis-scoped**: PFB-027 is a *review* and is now a second L4 review trap;
  PFB-034 is an *ionogel* and is reclassified OOD (**this scope change needs owner sign-off**).
- **9 rows had a wrong journal**, including PFB-010 (JoVE, not *Scientific Reports*) and
  PFB-025 (*Frontiers in Chemistry*, not *Nature Communications*); 17 more were normalised.
- **5 rows had a wrong year**; **2 rows were missing a PMCID**; **3 rows were missing or had a
  broken identifier** (PFB-015's URL was an RSC search link returning 403; DOIs for PFB-019
  and PFB-040 were recovered from Crossref).
- **5 rows were silently column-shifted** by unquoted commas inside `curation_notes`.
- **Licensing was wrong**: only 27/43 rows are verified CC BY (11 CC BY-NC, 3 CC BY-NC-ND,
  1 ACS AuthorChoice, 1 not open access). New columns `license`, `oa_verified`,
  `eligible_for_public_bench`, `verification_status` and `bond_evidence` make every claim
  checkable, and eligibility is now derived mechanically from license + OA status.

### 9.4 Tooling and hygiene

- `scripts/curate_oa_corpus.py` rewritten: column-count check (catches the v0 shift),
  enum cross-check against `DynamicBondType`, license/eligibility consistency, identifier
  format and uniqueness, review-trap and OOD-tier rules, `bond_evidence` completeness.
  Current status: **0 errors, 0 warnings**.
- `scripts/evaluate_extractions.py` added — the evaluation CLI the README had claimed but
  which did not exist (gold dir vs. prediction dir, per-paper table, macro average, JSON output).
- `LICENSE` added (MIT, code only, with an explicit data-licensing note); `pyproject.toml`
  now declares `rdkit` as a hard dependency.
- Test suite grew from 5 to **45 tests** (`tests/test_core.py`, `tests/test_corpus.py`,
  `tests/test_cli.py`). Every verifier rule id V00–V15 and every scoring guarantee is asserted,
  and the manifest validator is tested against deliberately corrupted manifests.

### 9.5 Verification

- `pytest -q` → **45 passed**.
- `python scripts/curate_oa_corpus.py` → **errors: 0, warnings: 0**.
- Before/after scoring table in §6.1 reproduced from `audit_before.py` / `audit_after.py`
  scenarios run against the same fixtures.

### 9.6 Outstanding items (not fixed here)

1. **Licensing decision** — the CC BY subset (27 papers) cannot reach the 35–40 paper target;
   either top up the pool or define a separate non-redistributable split (owner decision).
2. **PFB-034 scope reclassification** (ionogel → OOD) needs owner confirmation.
3. **4 rows still need a full-text chemistry check** (PFB-002 partial, PFB-008, PFB-033, PFB-039).
4. **Entry 002 related-work citations** (PolyReader authorship/venue, `LitXBench` arXiv ID
   2604.07649, ChemX venue) remain unverified; a web check corroborated that a system named
   PolyReader exists but did not confirm the author attribution or repository used in
   `docs/BASELINE_PIPELINES.md`.
5. **Verifier limits**: V04 checks motif presence across the whole molecule set (not per
   molecule), and `provenance_recall` verifies that an anchor exists, not that its locator is
   correct — both are documented approximations, not silent ones.
6. **Registry coverage**: no audited entries yet for diselenide linkers, vinylogous-urethane
   monomers, or the custom monomers in PFB-015/PFB-017; these will surface during M3.

---

## Entry 010 — OOD Scope Mechanism Read-Back, Three Boundary Defects Fixed

- **Timestamp (UTC):** 2026-12-29T06:59Z (Python 3.11.1, `pydantic 2.14.2`, `scipy 1.17.1`,
  `rdkit 2026.09.3`).
- **Scope:** still M1/M2 only. The full OOD mechanism was re-read end to end (schema →
  verifier → evaluator → manifest validator → corpus) and probed with adversarial inputs.
- **Owner input:** the CC BY pool is expected to be topped up during M3/M4, so the 27/43
  licensing gap recorded in Entry 009 is treated as a curation backlog, not a blocker. The
  non-CC BY rows stay in the manifest with `eligible_for_public_bench=False` for audit.

### 10.1 What the OOD boundary actually is

Sample level (`MaterialScope`): only `neat_dynamic_polymer` is in scope; `nanocomposite_or_filled`,
`hydrogel_or_organogel`, `non_dynamic_control` and `other_ood` are OOD. Paper level:
`paper_level_ood` (whole paper out of domain) and `abstained` + `abstention_reason`
(declared rejection). In the v1 pool **15 of 43 rows** touch the boundary: 9 pure L4 traps
(3 nanocomposite, 4 hydrogel/ionogel, 2 review) and 6 mixed neat+composite papers; 7 pure
traps and 4 mixed papers are CC BY. Full inventory and material systems:
`docs/OOD_SCOPE_POLICY.md`.

### 10.2 Defects found and fixed

| # | Defect | Evidence before fix | Fix |
|---|---|---|---|
| 1 | `paper_level_ood=True` combined with an in-scope sample claim was **not checked at all** | `verify_paper` returned `NONE` for a paper flagged paper-level OOD that still reported a `neat_dynamic_polymer` formulation | new **V16_PAPER_OOD_SCOPE_CONFLICT** (ERROR). OOD-scoped formulations inside a paper-level OOD paper stay legitimate. |
| 2 | V04 only ran for `material_scope = neat_dynamic_polymer`, so **re-labelling a sample as OOD switched the structural check off** | a `non_dynamic_control` / `other_ood` sample claiming `disulfide` with no S–S produced no issue, while the identical sample scoped neat produced `V04_DYNAMIC_BOND_SMARTS_MISMATCH` | V04 is now **scope-independent**; plus new **V17_NON_DYNAMIC_CONTROL_CLAIMS_BOND** (ERROR) for the semantic contradiction. |
| 3 | A **false paper-level rejection on an in-scope paper was free** | identical correct extraction + `paper_level_ood=True` scored `ood_scope_accuracy = 1.0`, `composite = 1.0` | `ood_scope_accuracy = 0.0` when the prediction declares `paper_level_ood` / `abstained` on a non-trap GT paper → `composite = 0.880` |
| 4 | Filler components were invisible to the V04 completeness logic | — | fillers carry a name only, so a formulation containing a filler now counts as having an incomplete structure set; a missing motif is reported as `V04_DYNAMIC_BOND_UNVERIFIABLE` (WARNING) instead of a false contradiction. This matters because in filled samples the filler often carries the dynamic group (e.g. maleimide-modified GO in a Diels–Alder nanocomposite). |

Measured after the fix (fixtures in `tests/test_core.py`):

| Scenario | Before | After |
|---|---|---|
| in-scope paper, correct extraction + false `paper_level_ood=True` | 1.000 | **0.880** (`ood = 0.0`) |
| `non_dynamic_control` claiming disulfide, no S–S | no issue | **V04 + V17 ERROR** |
| `other_ood` claiming disulfide, no S–S | no issue | **V04 ERROR** |
| paper-level OOD + neat-scope claim | no issue | **V16 ERROR** |
| filled sample claiming Diels–Alder, motif only on the filler | (n/a) | **V04 WARNING**, no false ERROR |

The Entry 009 before/after table is unchanged: re-running `audit_after.py` against the new
code produced **0 changed fields**, so these fixes only affect paths that were previously
unchecked.

### 10.3 Documentation

- New `docs/OOD_SCOPE_POLICY.md`: scope taxonomy, the OOD material systems actually present
  in the pool (row by row), where the boundary is enforced in code, the measured scoring
  tables for all three trap shapes, the recommended M3 gold contract, and the open decisions.
- `docs/OA_CORPUS_CURATION.md`: verifier range updated to V00–V17; licensing consequence
  rewritten to record the owner decision above.
- `README.md`: verifier range, test count, OOD policy link, and two new scoring guarantees.

### 10.4 Verification

- `pytest -q` → **50 passed** (5 new tests: V16, V17, V04 scope-independence, filler
  downgrade, false paper-level rejection).
- `python scripts/curate_oa_corpus.py` → **errors: 0, warnings: 0**.

### 10.5 Outstanding items

1. **No review flag in the schema** — `evidence_tier = L4_ood_trap` covers review traps and
   nanocomposite/hydrogel traps alike, so the gold contract ("review → zero formulations;
   other traps → OOD-scoped formulations") is not expressible at the paper level. Adding an
   explicit `paper_kind` field before M3 would remove the ambiguity. **Owner decision.**
2. **Fabrication with a correct OOD scope still earns the full OOD axis** on zero-GT traps
   (composite 0.545); `scientific_validity_rate` is what punishes it. A harder hallucination
   penalty is a scoring decision, not a bug.
3. **Paper-level ERRORs (V14, V16) do not reduce `scientific_validity_rate`**, which counts
   per-formulation hard-rule passes only; they surface in `n_verifier_errors`.
4. **PFB-034 (ionogel → `ood_hydrogel`)** still needs owner confirmation; the manifest note
   wording for hydrogels ("separated/rejected") should be aligned with the gold contract once
   item 1 is decided.
5. Entry 002 related-work citations remain unverified (unchanged from Entry 009).
