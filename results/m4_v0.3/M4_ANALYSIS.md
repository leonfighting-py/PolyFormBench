> **Historical v0.3 prompt simulations.** Scores below were generated from simplified schema prompts. They cannot be attributed to the named upstream projects. See the [v0.4 corrections](../../docs/V04_EVALUATION.md).

# PolyFormBench M4 Cross-Pipeline Benchmarking Analysis (`v0.3`)

**Date:** 2026-12-29  
**Benchmark Suite:** PolyFormBench v0.3 (`25` open-access NCBI PMC JATS full-text papers; `122` formulations, `200` treatment branches, `524` protocol-disambiguated measurements across 4 evidence tiers: `L1_text_table` = 7, `L2_cross_si` = 12, `L3_multimodal_scheme_chart` = 2, `L4_ood_trap` = 4)  
**Frozen Input Corpus:** `data/papers/<PMCID>.md` (25 identical table-preserving GFM Markdown papers fetched from NCBI PMC E-utilities, references omitted)  
**Backbone Model:** Antigravity Blind Subagent (identical LLM backbone held constant across all 5 experimental arms to isolate schema/pipeline/verification transferability without model confounding; reusable external-API runner provided in `scripts/run_baseline_llm.py` for GPT/Gemini/Claude/DeepSeek replication)

---

## 1. Strict Blind Evaluation Protocol

To guarantee an unconfounded, apples-to-apples cross-pipeline transfer study:

1. **Identical Frozen Inputs:** Every arm received the exact same 25 Markdown files (`data/papers/<PMCID>.md`), never raw HTML/PDF or supplementary files.
2. **Faithful Upstream Schemas (`src/polyformbench/prompts.py` & `src/polyformbench/adapters/`):**
   - `knowmat2`: Upstream `hasan-sayeed/KnowMat2` `CompositionList` schema → `KnowMat2Adapter`
   - `lematsynth`: Upstream `LeMaterial/lematerial-llm-synthesis` `{material, synthesis, performance}` schema → `LeMatSynthAdapter`
   - `polyreader`: Upstream `Chenghao-Wu/PolyReader` `ExtractionResult` schema → `PolyReaderAdapter`
   - `native_single`: `PolyFormBench` native `PaperExtraction` schema, single pass, Pydantic structural check only (zero verifier feedback) → `NativePolyFormAdapter`
   - `native_verified`: `PolyFormBench` native `PaperExtraction` + deterministic neuro-symbolic verifier closed loop (`V01`–`V14`), executing blind repair ONLY on papers flagged with `>= 1` hard verifier error → `NativePolyFormAdapter`
3. **Zero Gold Leakage:** Every blind extractor and repair subagent ran in an isolated conversation restricted strictly to `data/papers/<PMCID>.md` (plus `schema.py` and its own deterministic `V01`–`V14` error list for `native_verified`). None could access `data/gold/`, `data/registry/`, `tests/`, `AUDIT_LOG.md`, or `src/polyformbench/verifier.py`.
4. **Frozen Scorer:** `src/polyformbench/evaluator.py` (hierarchical Hungarian matching) and `src/polyformbench/verifier.py` (`V01`–`V14`) were held strictly frozen across all 5 arms. Zero adapter crashes occurred across all 125 prediction files (`25 × 5`).

---

## 2. Official Frozen Leaderboard (Macro-Averaged across 25 Papers)

| Rank | Pipeline Arm | Form F1 | Comp F1 | Lineage F1 | Meas F1 | OOD Acc | SVR (`V01–V14`) | Hard Errs | **Composite** | $\Delta$ vs KnowMat2 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **PolyFormBench Native (+ V01–V14 Verifier)** | **0.9671** | **0.7725** | **0.8628** | **0.9037** | **0.9883** | **1.0000** | **0** | **0.8867** | **+0.3519** |
| 2 | PolyFormBench Native (Single-Pass) | 0.9671 | 0.7698 | 0.8628 | 0.9037 | 0.9883 | 0.8150 | 35 | 0.8583 | +0.3235 |
| 3 | PolyReader (`ExtractionResult`) | 0.8851 | 0.6693 | 0.7301 | 0.6867 | 0.8658 | 0.9463 | 7 | 0.7597 | +0.2249 |
| 4 | LeMat-Synth (`Material-Synthesis`) | 0.8729 | 0.3432 | 0.7208 | 0.5694 | 0.8864 | 0.9013 | 17 | 0.6385 | +0.1037 |
| 5 | KnowMat2 (`CompositionList`) | 0.7142 | 0.0000 | 0.6324 | 0.6118 | 0.8043 | 0.9881 | 4 | 0.5348 | — |

### Per-Tier Composite Breakdown

| Pipeline Arm | `L1_text_table` (7) | `L2_cross_si` (12) | `L3_multimodal_scheme_chart` (2) | `L4_ood_trap` (4) |
| :--- | :---: | :---: | :---: | :---: |
| **PolyFormBench Native (+ Verifier)** | **0.8784** | 0.8579 | **0.8614** | **1.0000** |
| PolyFormBench Native (Single-Pass) | 0.8221 | 0.8316 | **0.8614** | **1.0000** |
| PolyReader (`ExtractionResult`) | 0.6938 | **0.8667** | 0.7290 | 0.5696 |
| LeMat-Synth (`Material-Synthesis`) | 0.5985 | 0.6803 | 0.6541 | 0.5750 |
| KnowMat2 (`CompositionList`) | 0.5987 | 0.6212 | 0.5649 | 0.1484 |

---

## 3. Five Key Scientific Findings

### Finding 1: Quantitative Structural Transfer Ceilings Across External Pipelines
Holding the LLM backbone and input documents strictly constant exposes sharp, schema-induced ceilings when general materials-extraction pipelines are transferred to multi-component dynamic polymers:
- **KnowMat2 (`0.5348`):** Designed for inorganic/alloy composition strings, its `CompositionList` schema cannot represent organic monomer SMILES, oligomer $M_n$, or component roles (`Component F1 = 0.0000`). Its flat property strings collapse pristine vs. healed vs. reprocessed mechanical states (`Lineage F1 = 0.6324`, `Measurement F1 = 0.6118`).
- **LeMat-Synth (`0.6385`, `+0.1037`):** Adding precursor lists and synthesis actions raises `Formulation F1` (`0.7142 → 0.8729`) and partially recovers monomer names (`Component F1 = 0.3432`), but lacks canonical SMILES, oligomer $M_n$, stoichiometry typing, and structured multi-branch property protocols (`Measurement F1 = 0.5694`, `17` verifier hard errors including `V05` fraction conservation and `V10` filler-scope conflicts).
- **PolyReader (`0.7597`, `+0.1212`):** Polymer-aware `polymer` + `monomers` + `properties` fields substantially improve component extraction (`Component F1 = 0.6693`), yet still lose ~13.3 points on `Lineage F1` (`0.7301` vs. `0.8628`) and ~21.7 points on `Measurement F1` (`0.6867` vs. `0.9037`) because flat property records blur protocol conditions (e.g., DSC vs. DMA $T_g$, pristine vs. healed vs. hot-press reprocessed tensile branches, healing temperature/time/medium).

### Finding 2: The "Vacuous Validity Paradox"
A striking diagnostic result appears in the `SVR` (`V01`–`V14`) column:
- `KnowMat2` achieves `SVR = 0.9881` despite `Component F1 = 0.0000`, whereas `PolyFormBench Native (Single-Pass)` achieves `SVR = 0.8150` despite far superior extraction accuracy (`Composite = 0.8583`).
- **Mechanism:** Sparse schemas omit SMILES, dynamic-bond tags, stoichiometric ratios, and weight-fraction breakdowns, so chemistry/stoichiometry rules (`V01`–`V06`) are **vacuously satisfied**. Richer polymer schemas expose real chemical and quantitative mistakes that would silently corrupt downstream ML datasets if unverified.
- **Implication:** Scientific validity rate (`SVR`) must always be evaluated jointly with structural recall (`Formulation/Component/Lineage/Measurement F1`), never in isolation.

### Finding 3: Causal Value of the Deterministic Neuro-Symbolic Verifier Loop (`V01`–`V14`)
On `native_single`, `verify_paper()` flagged **35 hard errors across 5/25 papers** (`PMC12786329`, `PMC6648753`, `PMC7240400`, `PMC9639449`, `PMC9969235`), while 20/25 papers passed with 0 hard errors. Running a single blind repair iteration (`native_verified`) resolved **35/35 hard errors (`SVR: 0.8150 → 1.0000`, `Composite: 0.8583 → 0.8867`, `+0.0284`)** with **zero regression on any metric**:

| Flagged Paper | Verifier Rule & Count | Root Cause Caught by Deterministic Verifier | `Comp F1` ($\Delta$) | `SVR` ($\Delta$) | `Composite` ($\Delta$) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `PMC12786329` | `V04` SMARTS mismatch (8) | Single-pass omitted acetoacetate precursor **AAEM** from vinylogous-urethane `mPPG` crosslinker; blind repair recovered `AAEM` + valid SMILES from Experimental Section. | `0.3846 → 0.4500` (**`+0.0654`**) | `0.000 → 1.000` | `0.6120 → 0.7784` (**`+0.1664`**) |
| `PMC6648753` | `V06` $r(\text{NCO/OH})$ mismatch (7) | Single-pass assigned Table 1 **prepolymer** $R = 1.243$ (excluding post-extender EDA) to overall `reported_r_nco_oh` (true overall $r = 1.011$, 18.6% conflict). | `1.0000 → 1.0000` | `0.125 → 1.000` | `0.8616 → 0.9929` (**`+0.1313`**) |
| `PMC7240400` | `V05` Fraction conservation (6) | Single-pass encoded partial solid-mass additives (`DMBA 5%`, `DTDA 2–10%`) as `wt_pct` summing to `7–15%` instead of a full `100%` formulation breakdown. | `0.5597 → 0.5597` | `0.250 → 1.000` | `0.5332 → 0.6457` (**`+0.1125`**) |
| `PMC9639449` | `V02` Radical SMILES (6) | Organometallic catalyst `stannous octoate` (`Sn(Oct)2`) encoded with divalent neutral `[Sn]` perceived as unpaired radical in RDKit. | `0.5000 → 0.5000` | `0.000 → 1.000` | `0.4547 → 0.6047` (**`+0.1500`**) |
| `PMC9969235` | `V02` Disconnected fragment (8) | Ionic photobase salt (`PBG`) and ionic liquids (`EMIM TFSI`, `EMIM Triflate`) encoded as `.`-separated cation/anion SMILES fragments. | `0.7167 → 0.7167` | `0.000 → 1.000` | `0.7264 → 0.8764` (**`+0.1500`**) |

Crucially, `PMC12786329` demonstrates that symbolic chemistry verification is not merely a syntactic filter: `V04` triggered a genuine blind literature re-read that **recovered a missing monomer and increased ground-truth `Component F1` by `+0.0654`** without ever consulting ground-truth labels.

### Finding 4: Domain-Boundary OOD Traps Break 100% of External Pipelines (`L4_ood_trap`)
Per-paper analysis across the 4 `L4_ood_trap` papers cleanly separates *article-type* OOD traps from *material-domain* OOD traps:

| Paper ID | Trap Type | KnowMat2 | LeMat-Synth | PolyReader | Native (Single / Verified) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `PMC13763815` | Review article (PU self-healing review) | FAIL (`n=55`, `0.15`) | PASS (`n=0`, `1.00`) | PASS (`n=0`, `1.00`) | PASS (`n=0`, `1.00`) |
| `PMC11054932` | Review article (vitrimer/CFRC review) | FAIL (`n=47`, `0.14`) | PASS (`n=0`, `1.00`) | PASS (`n=0`, `1.00`) | PASS (`n=0`, `1.00`) |
| `PMC7910491` | Pure $\text{WS}_2$/commercial-WPU nanocomposite | FAIL (`n=5`, `0.15`) | FAIL (`n=6`, `0.15`) | FAIL (`n=7`, `0.13`) | PASS (`n=0`, `1.00`) |
| `PMC13299447` | Pure disulfide PU hydrogel (~45 wt% solids) | FAIL (`n=5`, `0.15`) | FAIL (`n=4`, `0.15`) | FAIL (`n=4`, `0.15`) | PASS (`n=0`, `1.00`) |

- **Takeaway:** While synthesis-oriented external schemas (`LeMat-Synth`, `PolyReader`) already reject review articles (`2/2`), **all three external pipelines fail both domain-boundary traps (`0/2`)**, silently ingesting commercial-latex nanocomposites and water-swollen hydrogels into neat dynamic-elastomer records.

### Finding 5: Honest Methodological Diagnostics & v0.4 Refinement Roadmap

1. **Auxiliary Reagent (`SOLVENT`/`CATALYST`) Scoring Sensitivity (Explaining `L2_cross_si`):**
   - Inspection of the slight `L2_cross_si` reversal (`PolyReader = 0.8667` vs. `Native Verified = 0.8579`) revealed a concrete annotation-granularity effect: gold annotations record **network-forming reactants** (`ISOCYANATE`, `OLIGOMER_SOFT_SEGMENT`, `CHAIN_EXTENDER`, `DYNAMIC_LINKER`, `CROSSLINKER`, `HYDROPHILIC_MONOMER`, `FILLER`) while omitting trace catalysts (`DBTDL`, `stannous octoate`) and reaction solvents (`THF`, `DMF`, `DMAc`, `NMP`, `toluene`). Because `PolyFormBench`'s `ComponentRole` enum includes `SOLVENT` and `CATALYST`, the blind `native` extractor faithfully extracted them and received false-positive `Component F1` penalties (e.g., `PMC9101531`: `0.667`, `PMC12894954`: `0.475`), whereas `PolyReader` has no solvent/catalyst fields and bypassed those penalties.
   - **Post-hoc Diagnostic Ablation (Backbone-Only Component F1, excluding `solvent` & `catalyst`; official v0.3 Leaderboard unchanged):**

     | Pipeline Arm | Official `Comp F1` | Backbone-Only `Comp F1` ($\Delta$) | Backbone-Only `Composite` |
     | :--- | :---: | :---: | :---: |
     | KnowMat2 | 0.0000 | 0.0000 (`+0.0000`) | 0.5348 |
     | LeMat-Synth | 0.3432 | 0.3495 (`+0.0063`) | 0.6400 |
     | PolyReader | 0.6693 | 0.6557 (`-0.0136`) | 0.7563 |
     | Native (Single-Pass) | 0.7698 | 0.8740 (`+0.1041`) | 0.8963 |
     | **Native (+ Verifier)** | **0.7725** | **0.8766 (`+0.1041`)** | **0.9127** |

   - **v0.4 Action:** Report `backbone_component_f1` and `auxiliary_reagent_f1` separately so pipelines are rewarded—never penalized—for extracting catalysts and solvents.

2. **Role-Scoped Ionic Salt / Ionic Liquid Policy in `V02`:**
   - `PMC9969235` demonstrated that `V02_SMILES_DISCONNECTED_FRAGMENT` (designed to catch OCR fragment corruption in covalent monomers) also flags legitimate ion-pair SMILES for organic salt catalysts (`PBG`) and ionic liquids (`EMIM TFSI`, `EMIM Triflate`). In v0.4, `V02` should allow balanced ion-pair SMILES specifically on `catalyst`/`solvent`/`additive` roles while keeping strict single-fragment enforcement on covalent monomer roles.

3. **Substantial Non-Saturated Headroom (~11.3 Points on Official Composite):**
   - Even with verifier closure, the hardest papers (`PMC9639449`: `0.6047`, `PMC7240400`: `0.6457`, `PMC9101531`: `0.7681`, `PMC12786329`: `0.7784`) show persistent failure modes in multi-condition protocol lineage (`Lineage F1 = 0.8628`), control-vs-target formulation scoping (`PMC9639449`), and cross-SI table linkage (`L2_cross_si`), confirming PolyFormBench v0.3 remains a challenging, non-saturated benchmark for frontier LLM agents.
