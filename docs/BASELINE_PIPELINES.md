# Baseline Extraction Pipelines & Transfer Evaluation Plan (v0.5 proposal)

The M4 archive used schema prompts. Future native comparisons require pinned upstream software, full outputs and audited mappings. Separate end-to-end runs on source documents from controlled runs using compatible parsed inputs. Keep the 25 development cases out of held-out test results.

To systematically measure whether existing materials/polymer extraction pipelines transfer reliably to **multi-component dynamic polymer formulations**, `PolyFormBench` targets 4 representative baseline families evaluated on the same versioned input bundle and scored via `polyformbench.evaluator.evaluate_paper()`.

## 1. Target Baseline Matrix

| Baseline Family | Representative System | Source / License | Primary Transfer Hypothesis Tested | Adapter Strategy |
|---|---|---|---|---|
| **B1. Polymer-Specific Agentic Pipeline** | **PolyReader** (Shi et al., ChemRxiv Sep 2026) | `github.com/Chenghao-Wu/polyreader` *(pin upstream revision and run its own orchestrator)* | Does hierarchical section-tree navigation designed for general linear polymers handle reactive multi-component stoichiometry, healing branches, and mixed neat/composite papers? | Map `PolymerSample` (`constituents`, `molecular_weight`, `properties`) into `FormulationRecord` + `TreatmentBranch`. |
| **B2. General Materials Multi-Agent Pipelines** | **KnowMat2** (Sayeed et al., ChemRxiv 2025) & **LeMat-Synth** (Lederbauer et al., NeurIPS AI4Mat 2025) | `github.com/hasan-sayeed/KnowMat2` (public); `github.com/LeMaterial/lematerial-llm-synthesis` (Apache-2.0) | Do composition-centric / inorganic-oriented materials extraction agents collapse multi-branch healing lineages or confuse oligomers with small-molecule monomers? | Map flat JSON material/property outputs into `FormulationRecord`; log unmappable fields transparently. |
| **B3. Code-as-Data / Coding Agent Paradigm** | **LitXBench-style** Python/Pydantic extraction (Frontier APIs + Coding CLIs: Claude Code / Codex / Gemini CLI) | Adapted from `github.com/Radical-AI/litxbench` (MIT) | Does prompting frontier models / coding agents to emit strongly-typed `PaperExtraction` Python/JSON objects + deterministic `verifier.py` exception feedback outperform rigid multi-agent pipelines? | `NativePolyFormAdapter` (zero translation loss). |
| **B4. Modality & Verification Ablations** | Single-pass LLM (Main Text Only) vs. Main+SI vs. Multimodal VLM (+Scheme/Chart) vs. +`verifier.py` Self-Correction Loop | Internal controlled ablations across 2–3 frontier LLM families | Quantify exact F1 drop from (i) omitting SI, (ii) omitting Scheme/Chart figures, and (iii) removing deterministic chemistry/physics verification. | `NativePolyFormAdapter` with controlled input bundles (`L1`, `L2`, `L3`). |

## 2. Fairness & Audit Rules
1. **Zero Hidden Post-Processing:** Adapters perform purely structural schema mapping and canonical enum lookup—they NEVER invoke hidden LLMs or fix chemistry mistakes on behalf of a baseline.
2. **Identical Document Bundles:** Every text-only baseline receives the exact same parsed Markdown/text + table bundle (e.g., Marker / Mistral OCR / PMC JATS XML); multimodal baselines receive the exact same extracted Scheme/Figure image folder.
3. **Cost & Latency Tracking:** Every run records wall-clock time, LLM call count, and USD cost via `ExtractionRunResult` to plot Accuracy vs. Cost Pareto fronts alongside LitXBench conventions.
4. **Reproducibility:** Raw unmodified outputs from every pipeline are archived per run so scores can be audited and recomputed independently of future API changes.
