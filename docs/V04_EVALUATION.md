# v0.4 scoring protocol and regression record

## Intended use

The 25 articles used for scorer development contain 122 formulation records, 200 treatment branches and 524 measurements. Four articles are paper-level out-of-domain (OOD) cases. The 21 other articles include both target and control specimens. All 25 remain development data. Use new papers for a frozen test split after fixing the evidence and independently reviewing annotations.

## What the metrics measure

Metrics are computed per paper and averaged across applicable papers. The following defaults are provisional. They need calibration by domain experts before a formal comparison.

| Metric | Credit |
|---|---|
| Sample F1 | One match per trimmed, case-folded sample ID. The first occurrence is used. Duplicates count towards the prediction denominator. No matching by performance values or undocumented aliases. |
| Component F1 | One-to-one matching by chemical identity, including registry synonyms. For a matched identity, 50% is identity, 25% feed, 12.5% role and 12.5% functionality and applicable oligomer end-group and repeat string. Missing gold amount imposes no feed requirement. Wrong or missing annotated oligomer Mn caps credit at 50%. |
| Backbone component F1 | Same matching, excluding solvent and catalyst roles on both sides. The all-component score remains available to reveal auxiliary omissions. |
| Feed F1 | Correct annotated amount with the same feed unit under a matched identity. Extra reported quantities count in the denominator. No conversions across molar, mass and ratio bases. |
| Dynamic bond F1 | Exact mechanism labels within the aligned sample. The external adapters do not synthesize bond claims from a registry lookup. |
| Formulation F1 | Matching sample, scope, complete non-auxiliary component set at full credit, matching bond set and reported R when annotated. |
| Lineage F1 | One-to-one branch matching by stimulus, cycle, treatment temperature and duration. |
| Measurement F1 | Within a matched branch, one-to-one matching by protocol-specific kind and dimensionally normalized value. DSC and DMA, or stress and strain recovery, remain distinct. |
| Protocol F1 | Measurement matching including test speed when annotated, within 2% or 0.001 mm/min. |
| Complete record F1 | Credit for a protocol match only under a fully matched formulation. Denominators count individual measurement records, including those under unmatched samples. |
| Common score | Equal mean of sample, lineage and measurement F1. |
| Development composite | Equal mean of sample, formulation, backbone component, lineage and protocol F1. No verifier reward. Report individual axes and raw counts alongside it. |

The full-task score measures compatibility with the entire target record. A schema without structured dynamic bonds can have zero complete records even when it recovers useful properties. Use the common score and individual axes to interpret these cases. No sample aliases, chemical equivalence of oligomer repeat strings, evidence-span accuracy or curve digitization are claimed.

The hard-rule pass rate and the number of formulations checked per rule are diagnostics. Empty predictions receive no extraction credit. OOD articles require an explicit rejection with zero samples. They are excluded from extraction averages and reported separately. Scope accuracy on in-domain papers uses correctly scoped sample matches divided by the larger sample count. Missing or invalid files prevent aggregation. Conversion retention counts output rows relative to input rows. Unsupported properties can lower retention. Plot series are counted separately.

## Numeric policy

- Measurements normalize to the units in [units.py](../src/polyformbench/units.py). Unknown dimensions cannot match. Temperature measurements use ±2.5 °C. Other measurements use 3% of the reference magnitude with an absolute floor of 0.5 percentage point for percentages and 1e-10 otherwise.
- Treatments use ±1 °C and the larger of 2% or 0.001 hours. These tolerances apply to exposure conditions independently of measurement tolerance.
- Feed amounts use 3% of the reference with absolute floors of 0.0005 for grams and molar ratios, 0.005 mmol, 0.05 percentage point and 0.01 phr. Zero only matches zero. Mn uses 3% or 1 g/mol. Reported R uses 3% or 0.001.
- V05 and V06 require complete numeric inputs for the selected reactive components. V02 accepts charge-balanced disconnected ions in solvent or catalyst roles. Rule checks are heuristics. Neither their success nor their absence proves scientific correctness.

## Offline checks against archived predictions

The original revision was `68b9e6b`. The inputs are simulated M4 outputs. All 125 files replayed locally with Python 3.12 and RDKit 2026.09.3. No new extraction or repair calls were made.

| Prompt arm | Feed rows in | With amount and unit after mapping | Scalar property rows in | Mapped properties |
|---|---:|---:|---:|---:|
| PolyReader-style | 434 | 434 | 636 | 502 |
| KnowMat-style | 0 | 0 | 1250 | 832 |
| LeMat-Synth-style | 445 | 445 | 654 | 497 |
| Native single | 429 | 429 | 456 | 456 |
| Native verified | 416 | 416 | 456 | 456 |

The regression test also checks each PolyReader-style amount and unit independently. The native arms have the same development composite (0.685996) despite different rule pass rates. This check illustrates the separation of accuracy and rule compliance. It does not establish a causal effect of verification.

## Historical evidence review queue

See [v0.4.1 source corrections](V041_SOURCES.md) for the new input set and pending expert decisions.

Structural preflight checks ingredient and measurement anchors against the frozen Markdown. Its flags indicate manual work, not a count of incorrect annotations. The frozen documents and gold labels have not been regenerated.

| Flag | Paper IDs |
|---|---|
| Table referenced but no Markdown table detected | PMC12475146, PMC11280686, PMC7240400, PMC9414639 |
| Markdown table present, numbered label unresolved | PMC9042070, PMC9733714, PMC8979244, PMC9969235 |
| Supporting information referenced outside this bundle | PMC11851271 |

For PMC7240400 alone, 97 measurement anchors point to Table 2. Finding a heading cannot establish that the referenced value is visible. Check original documents, collect missing evidence, adjudicate contested records, verify licenses, and freeze a new bundle before any system ranking. Initial difficulty labels describe candidate source types and do not certify multimodal access.

The v0.5 task is to run pinned upstream software on comparable bundles, retain unmodified outputs and log failures, model configuration, costs and runtime. Only offline adapters and historical prompt simulations were exercised here.
