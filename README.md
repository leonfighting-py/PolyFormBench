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
│   ├── verifier.py                     # Deterministic neuro-symbolic chemistry & physics verifier
│   ├── evaluator.py                    # Hierarchical Hungarian bipartite matching scorer
│   └── adapters/
│       └── base.py                     # Unified adapter interface for external extraction pipelines
├── data/
│   ├── registry/                       # Audited canonical monomers, oligomers, & dynamic bond SMARTS
│   ├── corpus/                         # 100% Open-Access (CC-BY) candidate & curated paper manifests
│   └── gold/                           # Auditable Python/JSON ground-truth paper annotations (coming in M3)
├── scripts/                            # Reproducible corpus curation & evaluation CLI scripts
├── docs/                               # Curation protocol, baseline pipeline notes, failure taxonomy
└── tests/                              # Unit & integration tests grounded in real lab failure modes
```

## Quickstart

```bash
pip install -e ".[chem,dev]"
pytest -v
```

## Auditability Policy

Every schema design decision, registry chemical correction, corpus selection rule, and verification check is logged chronologically in [AUDIT_LOG.md](./AUDIT_LOG.md).
