# OOD Scope Policy (v0.4.2 Contract)

This document defines the domain boundary of PolyFormBench and how out-of-domain (OOD) cases are represented and scored under scorer `0.4.2`.

## 1. Sample-Level Scope (`schema.MaterialScope`)

| Value | In-domain target? | Meaning |
|---|---|---|
| `neat_dynamic_polymer` | Yes | Unfilled, bulk dynamic polymer network (self-healing PU, vitrimer, dynamic elastomer). |
| `nanocomposite_or_filled` | No (OOD) | Polymer containing inorganic/carbon/cellulose fillers or nanomaterials (CNT, GO/rGO, MXene, CNF/CNC, $\text{SiO}_2$, $\text{WS}_2$, glass fiber, Al/salt filler, etc.). |
| `hydrogel_or_organogel` | No (OOD) | Water-, solvent-, or ionic-liquid-swollen network (hydrogel, organogel, ionogel). |
| `non_dynamic_control` | No (OOD) | Synthesized control formulation lacking dynamic bonds (e.g., permanent crosslink or non-dynamic reference). |
| `other_ood` | No (OOD) | Any other specimen outside neat bulk dynamic polymers. |

In mixed papers (e.g., `PMC11851271`, `PMC11280686`, `PMC9414639`, `PMC9969235`), both neat targets and OOD/control specimens are retained with explicit `material_scope` tags. Verifier rule `V10` flags filler keywords appearing inside a `neat_dynamic_polymer` record.

## 2. Paper-Level Scope (`PaperExtraction.paper_level_ood`)

A paper is marked `paper_level_ood = True` with `formulations = []` when the entire article lies outside the extraction target:
- **Review articles** (no original experimental synthesis; e.g., `PMC13763815`, `PMC11054932`),
- **Pure nanocomposite papers** with no neat synthesized dynamic polymer (e.g., `PMC7910491`),
- **Pure hydrogel / ionogel papers** with no bulk elastomer target (e.g., `PMC13299447`).

## 3. Scoring Rules (`scorer >= 0.4.0`)

1. **Explicit rejection required:** On a paper-level OOD article, `ood_scope_accuracy = 1.0` requires `paper_level_ood == True` and `len(formulations) == 0`. Silent empty output (`paper_level_ood == False`, `formulations == []`) receives `0.0`.
2. **Contradictory output rejected:** Submitting `paper_level_ood == True` together with non-empty `formulations` raises a submission error (`stage = "submission"`).
3. **Separate reporting:** Paper-level OOD articles are **excluded** from extraction F1 averages (`sample_f1`, `formulation_f1`, `backbone_component_f1`, `lineage_f1`, `measurement_f1`, `protocol_f1`, `composite_score`) and reported separately as `ood_rejection_accuracy`.
4. **In-domain scope accuracy:** On in-domain papers, `ood_scope_accuracy` equals the count of sample-ID-aligned formulations whose predicted `material_scope` matches the reference, divided by `max(len(pred.formulations), len(gt.formulations))`.
5. **Downstream decision guard:** Every decision probe in `src/polyformbench/decisions.py` verifies `pred.material_scope == gold.material_scope`; scope mismatches render the decision probe `unanswerable` rather than silently contaminating a neat-elastomer ranking or screen.
