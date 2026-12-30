# PolyFormBench

An independent development benchmark for literature extraction systems working on **multi-component dynamic polymers**. It tests whether a system can associate a formulation with its treatment history, the measurement protocol and the reported value. Examples include self-healing polyurethanes and vitrimers.

**v0.4 is an offline development release.** The 25 public papers are development cases. The annotations are agent drafts awaiting expert review. All five archived M4 arms used prompts on Markdown. No score here establishes the performance of an installed PolyReader, KnowMat or LeMat-Synth pipeline.

## Run locally

From a source checkout with Python 3.10+ and RDKit, run the following commands. No API credentials are required.

```bash
python -m pip install -e ".[chem,dev]"
python -m pytest -q
python scripts/replay_dev.py
```

Open `outputs/v0.4/comparison.md` for the diagnostic comparison. Each arm includes a Markdown report, a per-paper CSV and a JSON summary containing adapter retention, rule coverage, source flags and error paths.

To evaluate a prediction directory, supply one `<PMCID>.json` file per paper. For PolyReader combine per-sample objects into a list or a `samples` array. Use a separate output directory for each run.

```bash
python scripts/run_eval.py --adapter polyreader \
  --pred-dir results/m4_v0.3/preds/polyreader \
  --out-dir outputs/polyreader-prompt --label "M4 simulation / polyreader"
```

The scorer rejects incomplete runs for aggregation. Use the same suite, scorer and RDKit version across runs. Old v0.3 composites are incompatible with v0.4. The v0.3 analysis and leaderboard remain in the archive for provenance.

## What to read

- [Scoring rules, offline results and limitations](docs/V04_EVALUATION.md)
- [Planned third-party experiments](docs/BASELINE_PIPELINES.md)
- [Development annotations](data/gold) and [review sheets](data/gold/audit_sheets)
- [Engineering history](AUDIT_LOG.md)

All source documents retain their individual terms. License metadata varies across papers. The software license does not apply to third-party articles. Confirm redistribution permissions before packaging the corpus.
