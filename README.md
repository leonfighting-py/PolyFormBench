# PolyFormBench

An independent development benchmark for literature extraction systems working on **multi-component dynamic polymers**. It tests whether a system can associate a formulation with its treatment history, the measurement protocol and the reported value. Examples include self-healing polyurethanes and vitrimers.

**v0.4.2 pairs a revised scorer with the frozen v0.4.1 development inputs.** The 25 public papers are development cases. The annotations are agent drafts awaiting expert review. All five archived M4 arms used prompts on Markdown. No score here establishes the performance of an installed PolyReader, KnowMat or LeMat-Synth pipeline.

## Run locally

From a source checkout with Python 3.10+ and RDKit, run the following commands. No API credentials are required.

```bash
python -m pip install -e ".[chem,dev]"
python -m pytest -q
python scripts/prepare_inputs.py
python scripts/check_reliability.py
```

The [scorer reliability report](docs/V042_RELIABILITY.md) compares identical controlled errors under both scorers. The revised scorer detects all 50 stress/strain swaps in this suite and preserves all 524 equivalent unit conversions. Ten additional checks track rankings, threshold screens and formulation trends separately from the composite.

Use only `outputs/v0.4.1/inputs/` as extractor input. The adjacent `review.json` contains reference evidence. The [source audit and expert review queue](docs/V041_SOURCES.md) explain the 129 sample records, 586 checked table anchors and limits of the text checks.

For historical diagnostics run `python scripts/replay_dev.py` and open `outputs/v0.4/comparison.md`. This preserves the older inputs, drafts and scoring convention.

To evaluate a prediction directory, supply one `<PMCID>.json` file per paper. For PolyReader combine per-sample objects into a list or a `samples` array. Use a separate output directory for each run. The scorer defaults to 0.4.2 on v0.4.1 data. Select `--scorer 0.4.1` to reproduce the previous scoring policy. The archived example below explicitly selects v0.4.

```bash
python scripts/run_eval.py --bundle v0.4 --adapter polyreader \
  --pred-dir results/m4_v0.3/preds/polyreader \
  --out-dir outputs/polyreader-prompt --label "M4 simulation / polyreader"
```

The current scorer blocks aggregation for unresolved evidence and incomplete predictions. Use the same suite, scorer and RDKit version across runs. Old v0.3 composites are incompatible with v0.4. The v0.3 analysis and leaderboard remain in the archive for provenance.

## What to read

- [Historical v0.4 scoring rules and offline results](docs/V04_EVALUATION.md)
- [Planned third-party experiments](docs/BASELINE_PIPELINES.md)
- [Development annotations](data/gold) and [review sheets](data/gold/audit_sheets)
- [Engineering history](AUDIT_LOG.md)

All source documents retain their individual terms. License metadata varies across papers. The software license does not apply to third-party articles. Confirm redistribution permissions before packaging the corpus.
