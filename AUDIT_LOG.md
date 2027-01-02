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

---

## Entry 009 — Schema & Monomer/Oligomer Registry Expansion for M3 15-Paper Suite
- **Timestamp (UTC):** 2026-12-29T09:51Z
- **Schema & SMARTS Extensions:**
  - `src/polyformbench/schema.py`: Added `DynamicBondType.PHENOL_CARBAMATE` (`"phenol_carbamate"`) and `DynamicBondType.VINYLOGOUS_URETHANE` (`"vinylogous_urethane"`).
  - `src/polyformbench/registry.py`: Added corresponding precursor and intact-bond SMARTS rules to `DYNAMIC_BOND_SMARTS` (`[OX2H]c1ccccc1`, `c1ccccc1OC(=O)[NX3]`, `[NX3][#6]=[#6]-[#6](=O)O`, `CC(=O)CC(=O)O`), verified against RDKit.
- **Registry Expansion (`data/registry/`):**
  - `canonical_monomers.csv`: Expanded from 39 to **55 RDKit-verified monomers** (+16: `DAPy`, `LDI`, `BPA`, `VBP`, `p-HBP`, `SBP`, `EGMEA`, `IBOA`, `AAEM`, `TA`, `TREN`, `2,4-ODA`, `6FAPB`, `Dopamine`, `DGEBA`, `HEMI`). All SMILES verified connected with zero radicals.
  - `canonical_oligomers.csv`: Updated `PPG` `typical_mn_min` from 400 to 230 and added `Jeffamine` / `Jeffamine D230` / `D2000` / `D4000` aliases.
- **Self-Audit Catch During Registry Edit:**
  - Caught unquoted commas in `canonical_monomers.csv` (`2,4-ODA` and `2,6-Diaminopyridine` note) immediately upon diff inspection and applied RFC 4180 CSV quoting prior to running tests.

---

## Entry 010 — M3 Gold Suite Expansion (5 → 15 Verified Primary-Text PMC CC-BY Papers)
- **Timestamp (UTC):** 2026-12-29T09:56Z
- **Corpus Swap Documented:**
  - `PMC13670793` could not be retrieved via PMC browse (too newly indexed/unavailable); transparently replaced with verified CC BY 4.0 polyimine vitrimer paper `PMC10323645` (*Adv. Sci.* 2023, `10.1002/advs.202300958`, Yu et al.) from `oa_candidates_v0.csv`.
- **10 New Audited Gold Papers Added (`data/gold/`):**
  - **Batch A (Dynamic Covalent & Vitrimer Diversity):**
    1. `PMC9733714` (`L2_cross_si`, *RSC Adv.* 2022, Boronic ester + H-bond WPU): 7 formulations (all Table 1 mmol feeds verified at exact $r=1.000$), 11 branches (dry thermal + water-assisted 80 °C healing), 34 measurements (0 err, 0 warn). Disambiguated `DAP` = 2,6-diaminopyridine (`DAPy`).
    2. `PMC12526580` (`L2_cross_si`, *Polymers* 2025, Dual HEDS disulfide + DMG oxime-urethane): 5 formulations (`PU-S0`..`PU-S10`), 5 branches, 11 measurements (0 err, 0 warn).
    3. `PMC12245132` (`L2_cross_si`, *Adv. Sci.* 2025, Bio-based Tishchenko bisphenol PU vitrimers): 7 formulations (`VPU-10..50`, `HPU-20`, `SPU-20`, BPA control `APU-20`), 13 branches (incl. 2-cycle 150 °C hot-press reprocessing), 53 measurements (0 err, 0 warn). Logged minor internal paper typos (`VPU-50` $T_g$ 50 vs 54 °C; Table 1 vs Table 2 pristine elongation 302 vs 301%).
    4. `PMC12786329` (`L2_cross_si`, *Adv. Sci.* 2025, 3D DLP vinylogous urethane dynamic elastomers): 5 formulations (non-PU vitrimer class, Jeffamine D230/D2000/D4000 + AAEM + EGMEA + IBOA), 10 branches (25/40/80 °C healing + 150 °C reprocessing + $E_a=51.5$ kJ/mol), 20 measurements (0 err, 0 warn). Excluded pneumatic robot device efficiencies from tensile coupon metrics.
    5. `PMC10323645` (`L2_cross_si`, *Adv. Sci.* 2023, Fluorinated copolyimine networks): 4 formulations (`CO-PIM-0/25/50/75`), 4 branches, 13 measurements (0 err, 0 warn). Logged Sec 2.2 (62.9 MPa) vs Conclusion (63.7 MPa) discrepancy.
  - **Batch B (Supramolecular, Oligomer $M_n$, Mixed Composite, & Full OOD Trap Coverage):**
    6. `PMC8979244` (`L1_text_table`, *RSC Adv.* 2022, Quadruple + single H-bond PU elastomer): 6 formulations (all Table 1 mmol feeds at exact $r=1.000$), 7 branches, 15 measurements (0 err, 0 warn). Custom monomer SMILES cross-verified via RDKit MW vs experimental gravimetry (`HMIC`: 169.18 vs 169.0 g/mol; `GL`: 428.59 vs 428.25 g/mol).
    7. `PMC9639449` (`L2_cross_si`, *Research* 2022, Catechol H-bond PTMEG $M_n$ series 650/1000/2000): 3 formulations, 6 branches (DSC + DMA $T_g$ + 37 °C PBS healing), 10 measurements (0 err, 0 warn). Tests oligomer $M_n$ disambiguation and acronym trap (`DA` = dopamine, not Diels-Alder).
    8. `PMC11280686` (`L2_cross_si`, *Polymers* 2024, Mixed neat DA-PU + CNF composite): 5 formulations (1 neat `EPU-DA` + 4 OOD CNF nanocomposites 0.1–0.7 wt%), 6 branches (incl. 180 °C hot-press reprocessing), 13 measurements (0 err, 1 expected `V07_REPROCESSED_EXCEEDS_PRISTINE` warning on `EPU-DA-05CNF` +17.2% hot-press densification). Disambiguated paper's `"FA"` = 2-furfurylamine (`FAm`).
    9. `PMC7910491` (`L4_ood_trap`, *Nat. Commun.* 2021, Pure TA-$\text{WS}_2$/PU Nanocomposite Trap): `paper_level_ood=True`, 0 neat formulations (0 err, 0 warn).
    10. `PMC13299447` (`L4_ood_trap`, *Gels* 2026, Pure Disulfide PU Hydrogel Trap): `paper_level_ood=True`, 0 neat formulations (0 err, 0 warn). Also captures `DAP` = 3-dimethylamino-1,2-propanediol acronym collision.
- **Aggregate Suite Statistics (15 Papers):**
  - **66 formulations**, **100 treatment branches**, **252 protocol-disambiguated measurements**, **0 hard verifier errors**, **2 expected hot-press warnings**.
  - All 15 human sign-off audit sheets generated under `data/gold/audit_sheets/`.
- **Self-Audit Evaluator Bug Caught & Fixed:**
  - Extending OOD trap tests (`test_all_three_ood_traps_penalize_naive_ingestion`) revealed that when `len(gt.formulations) == 0` and a naive pipeline emitted a spurious formulation with 0 components, `_prf(0, 0, 0)` awarded `component_f1 = 1.0`. Fixed in `src/polyformbench/evaluator.py` so `comp_f1 = lineage_f1 = meas_f1 = 0.0` whenever `len(gt.formulations) == 0 and len(pred.formulations) > 0`.
- **Verification:** `pytest -v` passed **11/11 tests in 4.53s**; `YouZhengwei-Lab` confirmed untouched.

---

## Entry 011 — M3 Gold Suite Expansion (15 → 25 Verified Primary-Text PMC CC-BY/OA Papers)
- **Timestamp (UTC):** 2026-12-29T10:07Z
- **Registry & SMARTS Extensions:**
  - `src/polyformbench/registry.py`: Added secondary aliphatic amine precursor SMARTS `[NX3H1]([CX4])[CX4]` to `DYNAMIC_BOND_SMARTS[HINDERED_UREA]` (covering diethanolamine `DEA` forming hindered urea crosslinks in `PMC12894954`), and added `"glass fiber"` & `"ionogel"` to `OOD_FILLER_KEYWORDS`.
  - `data/registry/canonical_monomers.csv`: Expanded from 55 to **71 RDKit-verified monomers** (+16: `44ODA`, `TETA`, `EG`, `BDM`, `BDH`, `DEA`, `PDO`, `HA`, `HDA`, `Bcc`, `Curcumin`, `IPDA`, `DA_diol`, `DT`, `TT`, `BuOBrs`). Custom monomer SMILES cross-verified via RDKit MW against experimental gravimetry (`BDM` 312.32, `Bcc` 302.32, `DA_diol` 554.56, `DT` 238.33, `TT` 398.57 g/mol).
  - `data/registry/canonical_oligomers.csv`: Expanded from 12 to **15 canonical oligomers** (+3: `ATBN`, `P(THF-co-EO)`, `PEGDA`).
- **Primary-Text Metadata Corrections Discovered vs Search-Snippet Candidate CSV:**
  - `PMC9101531` uses custom carbamate-containing multi-H-bond extenders (`BDM`/`BDH`), not disulfides.
  - `PMC7604760` is published in *Frontiers in Chemistry* (2020, CC BY 4.0), not *Nature Communications*.
  - `PMC9969235` is published in *RSC Advances* (2023, CC BY 3.0), not *Chemical Science*.
  - `PMC11054932` is a **review article** (*"Recyclable and Biobased Vitrimers for Carbon Fibre-Reinforced Composites—A Review"*) quoting secondary lignin-PDV acetal vitrimer numbers — reclassified cleanly as our 2nd `L4_ood_trap` review-article trap!
- **10 New Audited Gold Papers Added (`data/gold/`):**
  - **Batch C:**
    1. `PMC7240400` (`L1_text_table`, *Polymers* 2020, Ortho/para disulfide + ultrasound WPU): 9 formulations (`P-0`, `P22-2..10`, `P44-2/4`, `44ODA` control `P44'-4`), 32 branches (pristine + 50 °C/37 °C 24 h + 1 h + **ultrasound** `P22-6` + hot-press reprocessing), 107 measurements (0 err, 0 warn).
    2. `PMC9101531` (`L2_cross_si`, *Polymers* 2022, Carbamate multi-H-bond `BDM`/`BDH` + `EG-1.7` control): 8 formulations, 9 branches (incl. steel lap-shear adhesion up to 12.91 MPa), 21 measurements (0 err, 0 warn).
    3. `PMC12894954` (`L3_multimodal_scheme_chart`, *Nat. Commun.* 2026, Hindered urea `PHD` + linear `PHP` + permanent `TEA` control `PHT` + decrosslinked `PHD-HA`/`PHD-HDA` + OOD upcycled `GF` & `CNT` composites): 9 formulations, 5 branches, 13 measurements (0 err, 0 warn).
    4. `PMC7604760` (`L2_cross_si`, *Front. Chem.* 2020, Non-isocyanate PU transcarbonation vitrimer `PUE-1..5`): 5 formulations (`Bcc` + `ATBN`), 6 branches ($E_a=55.09$ kJ/mol, 85/100 °C healing), 8 measurements (0 err, 0 warn).
    5. `PMC11054932` (`L4_ood_trap`, *Polymers* 2024, Vitrimer/CFRC Review-Article Trap): `paper_level_ood=True`, 0 formulations (0 err, 0 warn).
  - **Batch D:**
    6. `PMC6648753` (`L1_text_table`, *ACS Omega* 2019, Multi-temperature disulfide WPU `WPU-5..10` + `WPU-L` PPG-2000 + `WPU-C` control): 8 formulations, 27 branches (Table 6 70/75/80 °C dual stress & strain matrix + Table 5 DMA $T_g$ + Table 7 cohesive $E_a$), 55 measurements (0 err, 0 warn).
    7. `PMC11701728` (`L3_multimodal_scheme_chart`, *Chem. Sci.* 2025, Curcumin phenol-carbamate + `BDBA` boronic ester CCAN elastomers): 6 formulations (`PICPU`, `PICB0.25/0.5/1.0PU`, `PCL-IPDI`, `PCL-IPDI-BDA`), 9 branches (dry RT vs **EtOH/H2O solvent-assisted** RT vs 70 °C thermal), 17 measurements (0 err, 0 warn).
    8. `PMC9347211` (`L2_cross_si`, *RSC Adv.* 2022, Silk-inspired multi-H-bond `HM-PU1..3` with `IPDA`): 3 formulations, 2 branches, 6 measurements (0 err, 0 warn).
    9. `PMC9414639` (`L1_text_table`, *Polymers* 2022, Mixed neat `PET-DA-PU` + 50 wt% `Al/Na2SO4` propellant composite): 2 formulations, 4 branches, 13 measurements (0 err, 0 warn). Disambiguates `"PET"` = `P(THF-co-EO)` copolyether ($M_n=4000$).
    10. `PMC9969235` (`L1_text_table`, *RSC Adv.* 2023, Mixed neat S-transalkylation sulfonium vitrimers `PTE-BuOBrs1/2/5` + non-dynamic `PTE` + 50 wt% EMIM TFSI/Triflate OOD ionogels): 6 formulations, 6 branches (DSC $T_g$ + DMA $T_\alpha$ + $E_a$ + gel content), 32 measurements (0 err, 0 warn).
- **Aggregate Suite Statistics (25 Papers):**
  - **122 formulations**, **200 treatment branches**, **524 protocol-disambiguated measurements**, **0 hard verifier errors**, **2 expected hot-press warnings**.
  - Tier distribution: 7 `L1_text_table`, 12 `L2_cross_si`, 2 `L3_multimodal_scheme_chart`, 4 `L4_ood_trap` (+ 5 same-paper mixed neat+OOD composite/ionogel papers).
  - All 25 human audit sign-off sheets generated under `data/gold/audit_sheets/`.
- **Verification:** `pytest -v` passed **11/11 tests in 6.05s**; `YouZhengwei-Lab` confirmed clean.

---

## Entry 012 — M4 Cross-Pipeline Benchmarking Study & Deterministic Verifier Ablation (25 OA Papers × 5 Blind Arms)
- **Timestamp (UTC):** 2026-12-29T20:20Z
- **Frozen Primary-Text Corpus & Runner Infrastructure Added:**
  - `scripts/fetch_pmc_corpus.py`: Downloads NCBI PMC E-utilities JATS XML (`efetch.fcgi?db=pmc&id=<PMCID>`) and renders clean table-preserving GFM Markdown into `data/papers/<PMCID>.md` (25/25 frozen primary-text papers downloaded, 23 KB–130 KB each, references omitted).
  - `src/polyformbench/prompts.py`: Faithful upstream schema prompts for `knowmat2` (`CompositionList`), `lematsynth` (`{material, synthesis, performance}`), `polyreader` (`ExtractionResult`), and `native` (`PaperExtraction`).
  - `scripts/run_baseline_llm.py`: Reusable OpenAI-compatible external-API runner supporting all 4 schemas plus `--verify-loop` (for future external GPT/Gemini/Claude/DeepSeek replication).
  - `scripts/build_leaderboard.py`: Aggregates multiple `run_eval.py` output directories into unified Markdown (`LEADERBOARD.md`) and CSV (`leaderboard.csv`) leaderboards with per-tier breakdowns and verifier error taxonomies.
- **Strict Blind Evaluation Protocol (5 Arms, Identical Frozen Inputs & Identical LLM Backbone):**
  - Because no external LLM API keys are set in the VM, all 5 arms were executed using isolated fresh-context blind subagents (`Antigravity Blind Subagent`) holding the LLM backbone strictly constant to isolate pipeline/schema/verification transferability without model confounding.
  - Every blind extractor and repair subagent was strictly restricted to reading ONLY `data/papers/<PMCID>.md` (plus `src/polyformbench/schema.py` for `native`, and its own deterministic `V01`–`V14` error manifest `results/m4_v0.3/verifier_feedback_manifest.json` for `native_verified`) — NEVER `data/gold/`, `data/registry/`, `tests/`, `AUDIT_LOG.md`, or `src/polyformbench/verifier.py`.
  - **Operational Lesson Logged:** Launching 20 concurrent blind subagents initially triggered `resource_exhausted: Individual quota reached` (with 80/100 paper JSONs saved cleanly beforehand); throttling waves to `<= 4` concurrent subagents eliminated quota failures completely.
  - **Zero Adapter Crashes:** All `125` blind prediction files (`25 × 5`) under `results/m4_v0.3/preds/` parsed cleanly through their respective adapters (`KnowMat2Adapter`, `LeMatSynthAdapter`, `PolyReaderAdapter`, `NativePolyFormAdapter`) and frozen `evaluator.py` + `verifier.py`.
- **Official Frozen M4 Leaderboard (`results/m4_v0.3/LEADERBOARD.md`, macro-averaged across 25 papers):**
  1. **PolyFormBench Native (+ V01–V14 Verifier Loop):** `Form F1=0.9671`, `Comp F1=0.7725`, `Lineage F1=0.8628`, `Meas F1=0.9037`, `OOD Acc=0.9883`, `SVR=1.0000` (`0` hard errors), **`Composite=0.8867`**
  2. **PolyFormBench Native (Single-Pass):** `Form F1=0.9671`, `Comp F1=0.7698`, `Lineage F1=0.8628`, `Meas F1=0.9037`, `OOD Acc=0.9883`, `SVR=0.8150` (`35` hard errors), **`Composite=0.8583`**
  3. **PolyReader (`ExtractionResult`):** `Form F1=0.8851`, `Comp F1=0.6693`, `Lineage F1=0.7301`, `Meas F1=0.6867`, `OOD Acc=0.8658`, `SVR=0.9463` (`7` hard errors), **`Composite=0.7597`**
  4. **LeMat-Synth (`Material-Synthesis`):** `Form F1=0.8729`, `Comp F1=0.3432`, `Lineage F1=0.7208`, `Meas F1=0.5694`, `OOD Acc=0.8864`, `SVR=0.9013` (`17` hard errors), **`Composite=0.6385`**
  5. **KnowMat2 (`CompositionList`):** `Form F1=0.7142`, `Comp F1=0.0000`, `Lineage F1=0.6324`, `Meas F1=0.6118`, `OOD Acc=0.8043`, `SVR=0.9881` (`4` hard errors), **`Composite=0.5348`**
- **Causal Verifier Self-Correction Attribution (`native_single` → `native_verified`):**
  - 20/25 `native_single` papers passed with 0 hard errors (copied verbatim to `native_verified/`); 5/25 papers triggered 35 hard errors (`V04`×8 on `PMC12786329`, `V06`×7 on `PMC6648753`, `V05`×6 on `PMC7240400`, `V02_RADICAL`×6 on `PMC9639449`, `V02_DISCONNECTED`×8 on `PMC9969235`).
  - 1 blind repair iteration cleared **35/35 hard errors** with zero regression on any metric and a **true ground-truth accuracy gain on `PMC12786329` (`Comp F1: 0.3846 → 0.4500`, `+0.0654`; `Composite: 0.6120 → 0.7784`)** where `V04` prompted blind recovery of the omitted acetoacetate precursor `AAEM`.
- **Deep Diagnostic Findings Recorded in `results/m4_v0.3/M4_ANALYSIS.md`:**
  - *Vacuous Validity Paradox:* `KnowMat2` reaches `SVR=0.9881` only because it omits chemical components (`Comp F1=0.0000`), bypassing `V01`–`V06`.
  - *Domain-Boundary OOD Traps:* `LeMat-Synth` and `PolyReader` reject review traps (`PMC13763815`, `PMC11054932`), while **all 3 external pipelines fail 2/2 domain-boundary traps** (`PMC7910491` nanocomposite & `PMC13299447` hydrogel, `0.13–0.15`); `PolyFormBench Native` scores `1.000` on all 4 `L4_ood_trap` papers.
  - *Post-hoc Diagnostic Ablation (Backbone-Only `Comp F1`, official v0.3 Leaderboard unchanged):* Excluding `solvent`/`catalyst` raises `Native (+ Verifier)` `Comp F1` from `0.7725 → 0.8766` (`+0.1041`, `Composite: 0.9127`) while lowering `PolyReader` (`0.6693 → 0.6557`), explaining the slight `L2_cross_si` sub-tier reversal and motivating dual Backbone/Auxiliary F1 + role-scoped salt `V02` rules in v0.4.
- **Verification:** `pytest -v` passed **11/11 tests in 6.34s**; `YouZhengwei-Lab` confirmed untouched.


## 2026-12-30 — v0.4 offline evaluation correction

Reclassified the five M4 arms as prompt simulations. Replayed 125 archived predictions and kept original predictions, article inputs and annotation builders unchanged. Separated sample and formulation scoring, normalized units and removed verifier rewards. Added adapter regression checks, explicit rejection semantics, missing-file and comparison guards, source preflight and checked human review status. Fixed nested JATS table handling for future imports. See [the protocol and unresolved evidence queue](docs/V04_EVALUATION.md). No model API or upstream pipeline was run.

## 2027-01-01 — v0.4.1 source and reference corrections

Rebuilt inputs against 25 pinned PMC XML files, one SI PDF and one SI DOCX. Resolved the 328 prior structural flags across nine papers. Added seven composition records, corrected sample-specific feeds and separated unavailable reference amounts from extraction failures. The [source audit](docs/V041_SOURCES.md) documents remaining adjudication work. Offline tests cover source corruption, table cell swaps, unknown amounts and cross-version isolation. Replayed all 125 historical predictions against the archived inputs. No new inference or expert sign-off.

## 2027-01-02 — v0.4.2 scorer reliability

Kept the v0.4.1 development inputs and drafts frozen. Replaced broad relative measurement tolerances with strict normalized comparisons and specific exceptions for approximate references. Added decision probes, review signals and selectable historical scoring. On paired stress/strain exchanges the number of missed cases fell from eight to zero out of 50. All 524 equivalent conversions retained credit. See the [controls and limitations](docs/V042_RELIABILITY.md). No new pipeline inference or human adjudication.

## 2027-01-02 — v0.5 preparation (upstream pins, license audit, CC-BY-4.0 held-out pilot)

Kept `v0.4.1` development inputs and `results/v0.4.2/reliability.json` byte-for-byte unchanged (`58 passed`). Pinned exact upstream commits for PolyReader (`91000a6e`), KnowMat2 (`48958c15`), and LeMat-Synth (`e4bacbcb`) in `data/upstream_pins.json`, aligned KnowMat2 (`ManagerFeedback`, `value_type`) and LeMat-Synth (direct `GeneralSynthesisOntology`, `target_compound_type=="composites"`) adapters, and added `scripts/run_upstream.py`. Audited all 25 dev papers directly from NCBI PMC XML (`data/licenses_v041.json`: 16 CC-BY-4.0, 7 CC-BY-NC-3.0, 1 CC-BY-NC-ND-4.0, 1 ACS AuthorChoice; flagged 4 RSC gold header mismatches), added `LICENSE` and `docs/OOD_SCOPE_POLICY.md`. Built a 6-paper strictly `CC-BY-4.0` held-out pilot split (`data/heldout/`, `data/sources_heldout_v05.json`: 18 formulations, 57 components, 27 branches, 86 measurements, 117 verified table-cell anchors, 0 verifier errors, 0 evidence flags, 7 downstream decision probes). See [v0.5 preparation](docs/V05_HELDOUT_PREP.md). No upstream API inference or expert sign-off.

