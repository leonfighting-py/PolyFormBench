# v0.5 preparation: upstream pins, license audit, and strictly CC-BY-4.0 held-out pilot

This work sits atop frozen `v0.4.2` (`codex/v0.4-evaluation` commit `94177cb`) without modifying the `v0.4.1` development inputs, `v0.4.2` scorer tolerances, or `results/v0.4.2/reliability.json` (which remains byte-for-byte identical).

## 1. Pinned upstream baseline contracts (`data/upstream_pins.json`)

Direct inspection of the three target upstream repositories surfaced concrete schema-wrapper differences between archived M4 prompt simulations and unmodified upstream outputs:

| Pipeline | Pinned SHA | License | Upstream output contract | Adapter update |
|---|---|---|---|---|
| `Chenghao-Wu/PolyReader` | `91000a6e7b02a8af42bb72e868964319be422353` | Unspecified in API | `ExtractionResult(samples=[PolymerSample(...)])` | Already compatible in `v0.4.2`. |
| `hasan-sayeed/KnowMat2` | `48958c15100b877a781c42152dc574988e7d78d8` | MIT | `ManagerFeedback(final_extracted_data=CompositionList)` & `Property.value_type` | Unwrap `final_extracted_data` and ignore `missing`/`qualitative` rows lacking `value_numeric`. |
| `LeMaterial/lematerial-llm-synthesis` | `e4bacbcbac084544ca68d48242336c2e36f6ee15` | Apache-2.0 | Direct `GeneralSynthesisOntology(target_compound, target_compound_type, starting_materials)` | Accept unwrapped `GeneralSynthesisOntology` dicts and map `target_compound_type == "composites"` to `nanocomposite_or_filled`. |

`scripts/run_upstream.py` wraps native upstream CLI runs per paper, verifies clean checkout SHAs when `--repo-dir` is passed, writes `input_bundle.txt`, records wall-clock runtime and failures, and preserves unmodified raw JSON outputs. No third-party LLM API or installed upstream system was executed in this commit.

## 2. Authoritative license audit (`data/licenses_v041.json`)

Querying NCBI PMC JATS `<license>` XML elements directly for the 25 `v0.4.1` development papers yields:
- **16** unrestricted `CC-BY-4.0`,
- **7** `CC-BY-NC-3.0`,
- **1** `CC-BY-NC-ND-4.0` (`PMC12894954`),
- **1** `ACS-AuthorChoice` (`PMC6648753`).

Four RSC gold builders (`PMC8979244`, `PMC9347211`, `PMC9733714`, `PMC9969235`) declare `CC BY 3.0` while their authoritative PMC XML specifies `CC-BY-NC-3.0`. These mismatches are recorded in `data/licenses_v041.json` without mutating frozen `v0.4.1`/`v0.4.2` fingerprints, and `LICENSE` (MIT) explicitly excludes third-party articles.

## 3. Strictly `CC-BY-4.0` held-out pilot split (`data/heldout/`)

Six new papers, 100% disjoint from the 25 development papers and machine-verified as unrestricted `CC-BY-4.0` from NCBI PMC XML (`data/sources_heldout_v05.json`, SHA-256 pinned), establish the initial `v0.5_heldout_draft` split (**18** formulations, **57** components, **27** branches, **86** measurements, **117** cell-verified table anchors, **26** prose anchors, **0** hard verifier errors, **0** evidence flags):

| Paper | Role / Chemistry | Samples | Table / Prose Anchors | Notable Stress Test |
|---|---|---:|---:|---|
| `PMC9570760` | Disulfide + imine 2K PU & control | 2 | 17 / 2 | `"HMDI"` = HDI acronym trap; 1 N vs 2 N scratch damage-load note. |
| `PMC13568437` | Dynamic ester UV-cured ESO-PU series | 5 | 45 / 5 | Explicit `R=nNCO/nOH` table; monotonic strength vs non-monotonic scratch healing peaking at `EOtB2P` (94.4%). |
| `PMC9222776` | Mixed boronic-ester vitrimers + OOD ionogels | 5 | 43 / 4 | Neat vs control vs 50 wt% EMIM TFSI/Triflate ionogels; DSC vs DMA $T_g$; Table 1 vs Table 2 discrepancy noted for expert review. |
| `PMC11991231` | Dual ester-imine photothermal epoxy vitrimer | 6 | 12 / 15 | Exact gram feeds, monotonic DMA $T_g$ (0–85 °C), $E_a=37.2541$ kJ/mol, visible-light 2 h healing & 4-cycle retention. |
| `PMC12694030` | Paper-level OOD review trap | 0 | 0 / 0 | Review article with **10 comparative data tables**. |
| `PMC13363853` | Paper-level OOD nanocomposite trap | 0 | 0 / 0 | Pure PU/CNT composite shape-memory study. |

Seven held-out downstream decision probes (`data/heldout/decisions.py`: 4 rankings, 1 multi-threshold screen, 2 dose-response trends) pass unit-converted equivalence, result-changing mutation, and omission controls in `tests/test_v05_prep.py`. All held-out drafts await human expert review before freezing a formal `v0.5` release split.
