# PolyFormBench

**PolyFormBench** is an open, auditable, high-trustworthiness benchmark for evaluating LLM, VLM, and agentic scientific data extraction pipelines on **multi-component dynamic polymer formulations** (self-healing polyurethanes, vitrimers, and dynamic covalent/supramolecular elastomer networks).

## Why PolyFormBench?

Existing literature-extraction benchmarks either target flat single-entity records (e.g., `PolyIE`, `PolyReader` on general linear polymers) or inorganic/alloy systems (`LitXBench` / `LitXAlloy`, `ChemX`), leaving four critical failure modes of real polymer formulation workflows under-evaluated:

1. **Heterogeneous Reactant Formulations (Not Single Polymer SMILES):** Real dynamic polymers combine small-molecule monomers (validated canonical SMILES), oligomeric soft segments (repeat unit + end-group functionality + $M_n$), crosslinkers, catalysts, and stoichiometric ratios ($r = n_{\text{NCO}}/n_{\text{OH}}$).
2. **Branching Synthesis–Stimulus–Testing Lineage:** A single synthesized formulation (e.g., `PU-1`) is tested as-synthesized *and* across multiple healing/reprocessing branches (different temperatures, durations, stimuli, and damage–healing cycles). Flat extraction collapses or leaks these branches.
3. **Cross-Document & Multimodal Evidence:** Crucial monomer structures often live in reaction schemes, formulation tables in Supporting Information (SI), and mechanical/thermal protocols ($T_g$ via DSC vs. DMA; healing efficiency by stress vs. strain vs. toughness) in footnotes or captions.
4. **Scientific Validity & Out-of-Domain (OOD) Rejection:** Real literature queries pull in nanocomposites (CNT, graphene, MXene, $\text{Al}_2\text{O}_3$), hydrogels, or mixed papers that evaluate both neat elastomers and filled composites. Pipelines must preserve physical/stoichiometric invariants *and* reject or isolate OOD filled samples.

## Architecture

```text
PolyFormBench/
├── AUDIT_LOG.md                        # Step-by-step auditable engineering & curation log
├── pyproject.toml
├── src/polyformbench/
│   ├── schema.py                       # Code-as-data Pydantic v2 polymer formulation schema
│   ├── registry.py                     # Canonical small-molecule & oligomer registry + SMARTS
│   ├── verifier.py                     # Deterministic neuro-symbolic chemistry & physics verifier (V01-V14)
│   ├── evaluator.py                    # Hierarchical Hungarian bipartite matching scorer
│   ├── prompts.py                      # Faithful upstream prompts for KnowMat2, LeMat-Synth, PolyReader & Native
│   └── adapters/                       # Unified adapters for external extraction pipelines
├── data/
│   ├── registry/                       # 71 RDKit-verified monomers & 15 canonical oligomers
│   ├── corpus/                         # 100% Open-Access (CC-BY) candidate & curated paper manifests
│   ├── papers/                         # 25 frozen NCBI PMC JATS full-text Markdown papers
│   └── gold/                           # 25 audited ground-truth papers (122 formulations, 200 branches, 524 measurements) + audit sheets
├── results/m4_v0.3/                    # M4 5-arm blind predictions, eval metrics, LEADERBOARD.md & M4_ANALYSIS.md
├── scripts/                            # PMC corpus fetcher, external LLM runner, evaluator & leaderboard CLI
├── docs/                               # Curation protocol, baseline pipeline notes, failure taxonomy
└── tests/                              # Unit & integration tests grounded in real lab failure modes
```

## M4 Cross-Pipeline Benchmark Results (`v0.3`, 25 OA Papers)

All five arms ran strictly blind on identical frozen primary-text Markdown inputs (`data/papers/<PMCID>.md`) using an identical LLM backbone (`Antigravity Blind Subagent`) to isolate schema, pipeline, and verification transferability (see [LEADERBOARD.md](./results/m4_v0.3/LEADERBOARD.md) and [M4_ANALYSIS.md](./results/m4_v0.3/M4_ANALYSIS.md) for full per-tier and error-attribution breakdowns):

| Rank | Pipeline Arm | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | SVR (`V01–V14`) | Hard Errs | **Composite** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **PolyFormBench Native (+ V01–V14 Verifier)** | **0.967** | **0.772** | **0.863** | **0.904** | **0.988** | **1.000** | **0** | **0.887** |
| 2 | PolyFormBench Native (Single-Pass) | 0.967 | 0.770 | 0.863 | 0.904 | 0.988 | 0.815 | 35 | 0.858 |
| 3 | PolyReader (`ExtractionResult`) | 0.885 | 0.669 | 0.730 | 0.687 | 0.866 | 0.946 | 7 | 0.760 |
| 4 | LeMat-Synth (`Material-Synthesis`) | 0.873 | 0.343 | 0.721 | 0.569 | 0.886 | 0.901 | 17 | 0.638 |
| 5 | KnowMat2 (`CompositionList`) | 0.714 | 0.000 | 0.632 | 0.612 | 0.804 | 0.988 | 4 | 0.535 |

## Quickstart

```bash
pip install -e ".[chem,dev]"
pytest -v

# Re-score any prediction directory against the 25-paper v0.3 gold suite
python3 scripts/run_eval.py \
  --adapter polyreader \
  --pred-dir results/m4_v0.3/preds/polyreader \
  --out-dir results/m4_v0.3/eval/polyreader

# Run an external OpenAI-compatible LLM baseline (e.g., GPT/Gemini/Claude/DeepSeek)
python3 scripts/run_baseline_llm.py --schema native --verify-loop --out-dir results/custom_run/preds
```

## Auditability Policy

Every schema design decision, registry chemical correction, corpus selection rule, blind M4 run, and verification check is logged chronologically in [AUDIT_LOG.md](./AUDIT_LOG.md).

