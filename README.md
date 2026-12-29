# PolyFormBench

**PolyFormBench** is an open, auditable, high-trustworthiness benchmark for evaluating LLM, VLM, and agentic scientific data extraction pipelines on **multi-component dynamic polymer formulations** (self-healing polyurethanes, vitrimers, and dynamic covalent/supramolecular elastomer networks).

## Why PolyFormBench?

Existing literature-extraction benchmarks either target flat single-entity records (e.g., `PolyIE`, `PolyReader` on general linear polymers) or inorganic/alloy systems (`LitXBench` / `LitXAlloy`, `ChemX`), leaving four critical failure modes of real polymer formulation workflows under-evaluated:

1. **Heterogeneous Reactant Formulations (Not Single Polymer SMILES):** Real dynamic polymers combine small-molecule monomers (validated canonical SMILES), oligomeric soft segments (repeat unit + end-group functionality + $M_n$), crosslinkers, catalysts, and stoichiometric ratios ($r = n_{\text{NCO}}/n_{\text{OH}}$).
2. **Branching Synthesis–Stimulus–Testing Lineage:** A single synthesized formulation (e.g., `PU-1`) is tested as-synthesized *and* across multiple healing/reprocessing branches (different temperatures, durations, stimuli, and damage–healing cycles). Flat extraction collapses or leaks these branches.
3. **Cross-Document & Multimodal Evidence:** Crucial monomer structures often live in reaction schemes, formulation tables in Supporting Information (SI), and mechanical/thermal protocols ($T_g$ via DSC vs. DMA; healing efficiency by stress vs. strain vs. toughness) in footnotes or captions.
4. **Scientific Validity & Out-of-Domain (OOD) Rejection:** Real literature queries pull in nanocomposites (CNT, graphene, MXene, $\text{Al}_2\text{O}_3$), hydrogels, or mixed papers that evaluate both neat elastomers and filled composites. Pipelines must preserve physical/stoichiometric invariants *and* reject or isolate OOD filled samples. The exact domain boundary, the OOD material systems in the pool, and how OOD behaviour is scored are specified in [docs/OOD_SCOPE_POLICY.md](./docs/OOD_SCOPE_POLICY.md).

## Architecture

```text
PolyFormBench/
├── AUDIT_LOG.md                        # Chronological, verifiable engineering & curation log
├── LICENSE                             # MIT (code only — see the data-licensing note inside)
├── pyproject.toml
├── src/polyformbench/
│   ├── schema.py                       # Code-as-data Pydantic v2 polymer formulation schema
│   ├── registry.py                     # Canonical monomer/oligomer registry + dynamic-bond SMARTS
│   ├── verifier.py                     # Deterministic neuro-symbolic verifier (V00–V17)
│   ├── evaluator.py                    # Hierarchical Hungarian matching scorer (7 axes)
│   └── adapters/
│       └── base.py                     # Unified adapter interface for external extraction pipelines
├── data/
│   ├── registry/                       # Audited canonical monomers, oligomers & SMARTS-backed bond policies
│   ├── corpus/                         # License-verified OA candidate manifest (v1)
│   └── gold/                           # Auditable JSON ground-truth annotations (M3, not started)
├── scripts/
│   ├── curate_oa_corpus.py             # Strict manifest validator (structure, enums, licensing)
│   └── evaluate_extractions.py         # Scoring CLI: gold dir vs. prediction dir
├── docs/                               # Curation protocol, OOD scope policy, baseline notes
└── tests/                              # 50 tests: every verifier rule + every scoring guarantee
```

## Quickstart

```bash
pip install -e ".[dev]"     # RDKit is a hard dependency: scoring is meaningless without it
pytest -q                   # 50 passed
python scripts/curate_oa_corpus.py                       # audit the corpus manifest
python scripts/evaluate_extractions.py --gold data/gold --pred runs/<pipeline>
```

## Scoring

`evaluate_paper()` returns seven axes and a renormalised composite:

| Axis | Weight | What it measures |
|---|---|---|
| `formulation_f1` | 0.12 | sample discovery via optimal Hungarian matching |
| `component_f1` | 0.20 | reactant identity (structure tri-state) + feed amount/unit |
| `lineage_f1` | 0.16 | pristine vs. healing/reprocessing branches (stimulus, $T$, $t$, cycle) |
| `measurement_f1` | 0.20 | protocol-disambiguated values, credited **only inside the correct branch** |
| `ood_scope_accuracy` | 0.12 | OOD rejection / scope labelling |
| `provenance_recall` | 0.10 | GT-anchored field-level provenance coverage |
| `scientific_validity_rate` | 0.10 | GT-anchored hard-rule pass rate of matched predictions |

Guarantees enforced by the test suite:

* **Abstention earns nothing on in-scope papers** — a null pipeline scores `0.0`, not a floor.
* **Declared rejection is required on L4 traps** — `abstained=True` or `paper_level_ood=True`
  for full credit; an undeclared empty output earns partial credit only.
* **Provenance is scored** — stripping every anchor costs score.
* **Structure is tri-state** — correct structure > omitted structure > wrong structure, so
  hiding SMILES is never the winning strategy.
* **Non-applicable axes are excluded, never defaulted to 1.0**, and macro-averages skip papers
  where an axis does not apply.
* **A false paper-level OOD declaration on an in-scope paper costs the OOD axis**, so
  "declare the paper out of domain, then extract everything anyway" is not a free strategy.
* **The structural bond check (V04) is scope-independent** — re-labelling a sample as OOD
  cannot be used to skip it.

## Corpus status (M2)

`data/corpus/oa_candidates_v1.csv` holds 43 candidates, of which **27 are verified CC BY and
eligible for public release**; 11 are CC BY-NC, 3 CC BY-NC-ND, 1 is free-to-read but not
CC-licensed, and 1 is not open access. Every claimed dynamic-bond class carries a
`bond_evidence` quote, and rows whose chemistry could not be confirmed from title/abstract
are flagged `partial` / `needs_fulltext_check`. See
[docs/OA_CORPUS_CURATION.md](./docs/OA_CORPUS_CURATION.md) for the full audit trail and the
open licensing decision.

## Auditability Policy

Every schema design decision, registry chemical correction, corpus selection rule, and
verification check is logged chronologically in [AUDIT_LOG.md](./AUDIT_LOG.md). Ground-truth
annotations (`data/gold/`) do not exist yet; the manifest alone is not a benchmark.
