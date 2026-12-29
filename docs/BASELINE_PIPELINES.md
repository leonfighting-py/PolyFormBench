# Baseline Extraction Pipelines & Transfer Evaluation Plan (M4)

To systematically measure whether existing materials/polymer extraction pipelines transfer reliably to **multi-component dynamic polymer formulations**, `PolyFormBench` targets 4 representative baseline families scored via `polyformbench.evaluator.evaluate_paper()`.

> **Corpus constraint (from the M2 audit):** only 27 of the 43 candidates are verified CC BY.
> All baselines must be run on the identical *eligible* subset
> (`eligible_for_public_bench=True` in `data/corpus/oa_candidates_v1.csv`); if a non-CC BY
> split is used at all, it must be reported separately and never mixed into the public
> leaderboard. See `docs/OA_CORPUS_CURATION.md` §2.

## 1. Target Baseline Matrix

| Baseline Family | Representative System | Source / License | Primary Transfer Hypothesis Tested | Adapter Strategy |
|---|---|---|---|---|
| **B1. Polymer-Specific Agentic Pipeline** | **PolyReader** (Shi et al., ChemRxiv Sep 2026) | `github.com/Chenghao-Wu/polyreader` *(verify public accessibility before run; fallback: faithful re-implementation of paperindex + scout + extraction protocol)* | Does hierarchical section-tree navigation designed for general linear polymers handle reactive multi-component stoichiometry, healing branches, and mixed neat/composite papers? | Map `PolymerSample` (`constituents`, `molecular_weight`, `properties`) into `FormulationRecord` + `TreatmentBranch`. |
| **B2. General Materials Multi-Agent Pipelines** | **KnowMat2** (Sayeed et al., ChemRxiv 2025) & **LeMat-Synth** (Lederbauer et al., NeurIPS AI4Mat 2025) | `github.com/hasan-sayeed/KnowMat2` (public); `github.com/LeMaterial/lematerial-llm-synthesis` (Apache-2.0) | Do composition-centric / inorganic-oriented materials extraction agents collapse multi-branch healing lineages or confuse oligomers with small-molecule monomers? | Map flat JSON material/property outputs into `FormulationRecord`; log unmappable fields transparently. |
| **B3. Code-as-Data / Coding Agent Paradigm** | **LitXBench-style** Python/Pydantic extraction (Frontier APIs + Coding CLIs: Claude Code / Codex / Gemini CLI) | Adapted from `github.com/Radical-AI/litxbench` (MIT) | Does prompting frontier models / coding agents to emit strongly-typed `PaperExtraction` Python/JSON objects + deterministic `verifier.py` exception feedback outperform rigid multi-agent pipelines? | `NativePolyFormAdapter` (zero translation loss). |
| **B4. Modality & Verification Ablations** | Single-pass LLM (Main Text Only) vs. Main+SI vs. Multimodal VLM (+Scheme/Chart) vs. +`verifier.py` Self-Correction Loop | Internal controlled ablations across 2–3 frontier LLM families | Quantify exact F1 drop from (i) omitting SI, (ii) omitting Scheme/Chart figures, and (iii) removing deterministic chemistry/physics verification. | `NativePolyFormAdapter` with controlled input bundles (`L1`, `L2`, `L3`). |

## 2. Fairness & Audit Rules
1. **Zero Hidden Post-Processing:** Adapters perform purely structural schema mapping and canonical enum lookup—they NEVER invoke hidden LLMs or fix chemistry mistakes on behalf of a baseline.
2. **Identical Document Bundles:** Every text-only baseline receives the exact same parsed Markdown/text + table bundle (e.g., Marker / Mistral OCR / PMC JATS XML); multimodal baselines receive the exact same extracted Scheme/Figure image folder.
3. **Cost & Latency Tracking:** Every run records wall-clock time, LLM call count, and USD cost via `ExtractionRunResult` to plot Accuracy vs. Cost Pareto fronts alongside LitXBench conventions.
4. **Reproducibility:** Raw unmodified outputs from every pipeline are archived per run so scores can be audited and recomputed independently of future API changes.
