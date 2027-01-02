# v0.4.2 scorer reliability

## What changed

The [v0.4.1 development data](V041_SOURCES.md) remain fixed. This revision tests whether the evaluator distinguishes an incorrect sample assignment from an equivalent representation. All experiments below manipulate draft references locally. They measure scorer behavior on constructed cases. They cannot estimate upstream system quality or error prevalence.

| Controlled input | Scorer 0.4.1 | Scorer 0.4.2 |
|---|---:|---:|
| Stress and strain recovery exchanged, undetected by measurement F1 | 8/50 | 0/50 |
| WPU2 and WPU3 exchanged, measurement F1 | 1.000000 | 0.945946 |
| Same exchange, complete record F1 | 1.000000 | 0.945946 |
| Same exchange, development composite | 1.000000 | 0.989189 |
| Equivalent units and reversed lists, perfect measurement F1 | 21/21 | 21/21 |

For [PMC8434390, Table 3](https://doi.org/10.3390/polym13172936), WPU3 leads WPU2 at 70 °C after four hours, 97.28% versus 96.14%. Exchanging these figures changes the winner. The former 3% tolerance accepted both. The new measurement score gives credit to 35 of 37 observations. The composite remains high, so inspect the separate ranking result. The two-threshold screen in this experiment still selects WPU2. A changed ranking need not change every downstream conclusion.

## Reproduce

```bash
python scripts/prepare_inputs.py
python scripts/check_reliability.py
cmp results/v0.4.2/reliability.json outputs/v0.4.2/reliability.json
python -m pytest -q
```

[Paired results](../results/v0.4.2/reliability.json) include each paper and branch, scores under both versions, the ranking counterexample, positive controls and decision challenges. Each stress/strain trial starts from a fresh reference and exchanges only two distinct reported values within one branch. Equal pairs cannot identify a swap and are excluded. Positive controls reverse record ordering and independently convert 255 percentages, 171 pressures, 63 temperatures, 21 toughness values, 13 activation energies and one crosslink density. Four paper-level scope traps have no measurements. The run exits with an error for new missed exchanges, failed positive controls, decision errors or changed coverage.

Use the same predictions from the v0.4.1 input bundle for an A/B comparison. Run each version in a separate output directory. Substitute the appropriate adapter and prediction directory.

```bash
python scripts/run_eval.py --adapter native --pred-dir predictions --out-dir outputs/reference --scorer 0.4.1
python scripts/run_eval.py --adapter native --pred-dir predictions --out-dir outputs/current --scorer 0.4.2
```

The default scorer is 0.4.2. The archive command selects 0.4.0 for the older v0.4 bundle. Leaderboards reject mixed scorers, fingerprints, splits and RDKit versions.

## Numeric policy

- Reported values must match after unit normalization. The relative and absolute floating point tolerances are both 1e-12. Unknown dimensions fail. Standard deviations do not relax transcription checks. Feed quantities require the same basis. Test speeds, temperatures, Mn and annotated NCO ratios use strict matching. The [policy](../src/polyformbench/precision.py) also normalizes the frozen rounded hour encodings for 5, 8, 10, 20 and 1,460 minutes.
- Eight approximate temperatures in prose have provisional bounds of ±2.5 °C. Each exception names the paper, sample, branch and property. Other measurements sharing the same source note receive no extra tolerance. Predicted provenance cannot opt into a wider bound. This strict policy can reject legitimately rounded answers and needs independent validation.
- Digitized figures require an explicit, positive calibrated bound in the canonical unit. The text bundle contains no chart targets and its evidence audit blocks missing images. The calibration guard is tested with a synthetic target. Real curve digitization remains outside this release.
- Sample IDs tolerate case, outer whitespace and common dash and prime variants. Chemical matching uses existing registry and structure rules. A missing feed reference gives no verdict on the amount of a matching identity. No property-based relabeling or arbitrary sample alias inference is allowed.

## Decision probes

The [task definitions](../src/polyformbench/decisions.py) preselect comparable samples within four papers. They test the reported order of estimates, without any claim of statistical significance, experimental reproducibility or causality.

| Paper | Cohort | Questions |
|---|---|---|
| PMC8434390 | WPU1–3 | Rank stress recovery after 70 °C for 4 h and 25 °C for 24 h. At 70 °C screen for pristine strength >2 MPa and recovery >90%. |
| PMC9101531 | BDM-1.7 and BDH-1.7 | Screen for pristine strength >20 MPa and stress recovery >90% after 60 °C for 24 h. |
| PMC7240400 | P22-2 through P22-10 | Rank pristine strength. At 50 °C for 24 h screen for >20 MPa pristine and >60% recovery. Compare adjacent recovery changes in order of extracted 2-DTDA mmol. |
| PMC6648753 | WPU-5 through WPU-10 | Rank stress recovery after 20 min at 70 and 75 °C. At 75 °C compare adjacent changes by extracted HEDS molar ratio. |

Rankings compare all tie groups. Screening compares the full set under strict inequalities. Trends compare ordered sample pairs and directions, including reversals and ties. Duplicate doses make the trend ambiguous. Inputs require a unique sample, matching scope, stimulus, cycle, duration, temperature, property and applicable test speed. Free-text treatment details are not semantically scored. Extra samples outside a specified cohort are assessed in the extraction metrics.

Each task receives one of three outcomes. Correct answers count toward accuracy. Changed answers and unanswerable tasks both stay in the denominator. Unavailable, ambiguous and incompatible records are unanswerable. Each of the ten tasks has a correct unit-converted control, a result-changing mutation and an omission check. These are ten development probes, not ten independent studies. They do not contribute to the extraction composite.

## Failure review

Inspect `review_events` in the run summary alongside input anchors, adapter counts, raw predictions, verifier paths and `decision_checks`. Events can overlap. They locate the stage for investigation and do not prove a root cause.

| Stage | Interpretation |
|---|---|
| source_or_gold | Missing evidence or disagreement with the reference. Check the original paper. |
| gold_or_task | Reference verification, calibration or cohort definition failed. |
| submission | Missing or malformed output, including native schema errors. |
| adapter_or_schema / adapter_retention | Conversion failed or rows were lost. Compare raw and normalized records before attributing an extraction error. |
| scorer | Evaluation raised an exception. Keep this separate from low-scoring answers. |
| output_mismatch / decision | Normalized results differ, or the decision changed or could not be reconstructed. |

Missing or invalid submissions, blocked evidence, invalid references and scoring errors disable aggregation. Conversion losses remain visible for valid runs. No official release or ranking is implied. Expert sign-off and held-out evaluation are pending.
