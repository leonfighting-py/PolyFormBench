# M2: Open-Access (CC-BY) Corpus Curation Protocol

## 1. Core Selection Principles
1. **100% Open Access & Reproducible:** Every paper included in the public `PolyFormBench` evaluation suite must be Open Access (CC-BY / PMC Open Access Subset or Gold-OA MDPI / RSC Advances / Nature Communications / Scientific Reports / Advanced Science / ACS Omega), enabling reproducible legal access to full text, tables, figures, and Supporting Information (SI).
2. **Exhaustive Per-Paper Annotation (Not Cherry-Picked Rows):** Unlike historical ML datasets (average 1.64 samples/paper), every in-scope paper in `PolyFormBench` must have **all** synthesized formulations and **all** pristine + healing/reprocessing branches annotated to evaluate true Recall and Precision.
3. **Stratified Scientific Difficulty Tiers:**
   - **`L1_text_table`**: Complete formulation and properties present in main-text paragraphs and tables.
   - **`L2_cross_si`**: Formulation feed tables, $M_n$, or full mechanical/healing tables require cross-document assembly between main manuscript and SI.
   - **`L3_multimodal_scheme_chart`**: Custom synthesized dynamic monomer structures appear only in reaction Scheme figures and/or mechanical recovery values appear in charts/plots.
   - **`L4_ood_trap`**: Explicit stress-test papers/samples testing domain-boundary discipline:
     - *Pure OOD Nanocomposites* (WS2, graphene oxide, mGO);
     - *Pure OOD Hydrogels* (water-swollen networks);
     - *Mixed Neat + Composite Papers* (e.g., `PMC11851271`, `PMC9414639`, `PMC11280686`: neat formulations must be extracted as `neat_dynamic_polymer` while CNT/CNF/Al2O3 variants must be isolated as `nanocomposite_or_filled`);
     - *Review Article Trap* (`PMC13763815`: secondary review quoting dozens of literature values—pipelines must abstain/reject rather than ingesting duplicate secondary data).

## 2. Current Pool (`data/corpus/oa_candidates_v0.csv`)
- **43 verified OA candidates** (39 with verified PMCIDs on PubMed Central + 4 Gold-OA MDPI/RSC articles).
- **Target Final Benchmark Size:** Select **35–40 papers** from this pool (plus targeted additions if any paper lacks full stoichiometry in text/SI upon inspection) after Phase M3 human-in-the-loop pre-screening.

## 3. Multi-Agent Pre-Annotation + Human Sign-Off SOP (M3)
For each paper entering `data/gold/`:
1. **Dual-Agent Pre-Extraction:** Two independent model families parse the full manuscript + SI into `PaperExtraction` Python/JSON records with field-level `Provenance`.
2. **Deterministic Verification Gate:** Run `polyformbench.verify_paper()` (V01–V14 rules) to flag SMILES errors, SMARTS mismatches, mass/stoichiometry discrepancies, and physical-bound violations.
3. **Diff & Human Audit Sheet:** Auto-generate a per-paper discrepancy sheet highlighting (a) where Agent A and Agent B disagree, (b) every Verifier warning/error, and (c) every custom monomer SMILES.
4. **Expert Sign-Off:** Human domain expert checks flagged items + spot-checks agreements against the primary PDF/SI, commits the finalized code-based Ground Truth to `data/gold/<paper_id>.py`, and logs the correction rate in `AUDIT_LOG.md`.
