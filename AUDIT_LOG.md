# PolyFormBench Engineering & Scientific Audit Log

> **Purpose:** Chronological, verifiable log of every decision, dataset audit, chemical correction, code module, and test execution performed during the construction of `PolyFormBench`. Every entry records *what was done*, *why*, *artifacts affected*, and *verification status*.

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
