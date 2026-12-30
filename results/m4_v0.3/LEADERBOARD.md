> **Historical v0.3 prompt simulations.** Scores below were generated from simplified schema prompts. They cannot be attributed to the named upstream projects. See the [v0.4 corrections](../../docs/V04_EVALUATION.md).

# PolyFormBench M4 Cross-Pipeline Leaderboard (25 OA Papers)

All evaluated pipelines received the exact same frozen NCBI PMC JATS Markdown documents (`data/papers/<PMCID>.md`) and were scored via the deterministic hierarchical Hungarian evaluator (`polyformbench.evaluator`) and 14-rule neuro-symbolic verifier (`V01`–`V14`).

## 1. Overall Leaderboard (Macro-Averaged across 25 Papers)

| Rank | Pipeline | Adapter | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | Validity | Hard Errs | **Composite** |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `PolyFormBench Native (+ V01-V14 Verifier Loop)` | `native` | 0.967 | 0.772 | 0.863 | 0.904 | 0.988 | 1.000 | 0 | **0.887** |
| 2 | `PolyFormBench Native (Single-Pass)` | `native` | 0.967 | 0.770 | 0.863 | 0.904 | 0.988 | 0.815 | 35 | **0.858** |
| 3 | `PolyReader (ExtractionResult)` | `polyreader` | 0.885 | 0.669 | 0.730 | 0.687 | 0.866 | 0.946 | 7 | **0.760** |
| 4 | `LeMat-Synth (Material-Synthesis)` | `lematsynth` | 0.873 | 0.343 | 0.721 | 0.569 | 0.886 | 0.901 | 17 | **0.638** |
| 5 | `KnowMat2 (CompositionList)` | `knowmat2` | 0.714 | 0.000 | 0.632 | 0.612 | 0.804 | 0.988 | 4 | **0.535** |

## 2. Composite Score Breakdown by Evidence Tier

| Pipeline | `L1_text_table` | `L2_cross_si` | `L3_multimodal_scheme_chart` | `L4_ood_trap` |
| :--- | :---: | :---: | :---: | :---: |
| `PolyFormBench Native (+ V01-V14 Verifier Loop)` | 0.878 | 0.858 | 0.861 | 1.000 |
| `PolyFormBench Native (Single-Pass)` | 0.822 | 0.832 | 0.861 | 1.000 |
| `PolyReader (ExtractionResult)` | 0.694 | 0.867 | 0.729 | 0.570 |
| `LeMat-Synth (Material-Synthesis)` | 0.599 | 0.680 | 0.654 | 0.575 |
| `KnowMat2 (CompositionList)` | 0.599 | 0.621 | 0.565 | 0.148 |

## 3. Verifier Hard-Error Taxonomy by Pipeline

- **`PolyFormBench Native (+ V01-V14 Verifier Loop)`**: 0 hard errors.
- **`PolyFormBench Native (Single-Pass)`**: `V04_DYNAMIC_BOND_SMARTS_MISMATCH` (8), `V02_SMILES_DISCONNECTED_FRAGMENT` (8), `V06_STOICHIOMETRY_R_MISMATCH` (7), `V02_SMILES_RADICAL` (6), `V05_FRACTION_CONSERVATION` (6)
- **`PolyReader (ExtractionResult)`**: `V02_SMILES_DISCONNECTED_FRAGMENT` (3), `V07_REPROCESSED_EXCEEDS_PRISTINE` (1), `V10_SCOPE_FILLER_CONFLICT` (1), `V04_DYNAMIC_BOND_SMARTS_MISMATCH` (1), `V02_SMILES_RADICAL` (1)
- **`LeMat-Synth (Material-Synthesis)`**: `V05_FRACTION_CONSERVATION` (7), `V10_SCOPE_FILLER_CONFLICT` (5), `V07_REPROCESSED_EXCEEDS_PRISTINE` (2), `V08_HEALING_EFF_MISMATCH` (2), `V06_STOICHIOMETRY_IMPLAUSIBLE` (1)
- **`KnowMat2 (CompositionList)`**: `V07_REPROCESSED_EXCEEDS_PRISTINE` (2), `V09_PHYSICAL_RANGE_VIOLATION` (2)
