# Audit Sign-Off Sheet — `PMC9414639`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Synthesis and Properties of Thermally Self-Healing PET Based Linear Polyurethane Containing Diels-Alder Bonds
- **DOI:** `10.3390/polym14163334` | **Journal:** Polymers (2022) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `False` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **2** formulations · **4** treatment branches · **13** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Mixed neat + filled composite paper testing PET acronym disambiguation (here P(THF-co-EO) Mn=4000 copolyether, NOT poly(ethylene terephthalate)), intact DA-diol SMARTS matching, and neat vs 50 wt% Al/Na2SO4 composite scope separation.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `PET-DA-PU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `diels_alder, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `P(THF-co-EO)` | poly(tetrahydrofuran)-co-(ethyleneoxide) (PET, Mn = 4000 g mol-1) | `[*]CCCCOCCO[*]` | Mn=4000.0, f=2.0 | 5.0 mmol | main:Section 2.2-2.3 |
| `isocyanate` | `TDI` | toluene-2,4-diisocyanate (TDI) | `Cc1ccc(N=C=O)cc1N=C=O` | f=2.0 | 20.0 mmol | main:Section 2.2-2.3 |
| `dynamic_linker` | `DA_diol` | DA diol (BMI + 2 furfuryl alcohol cycloadduct) | `O=C1C2C3C=CC(CO)(O3)C2C(=O)N1c1ccc(Cc2ccc(N3C(=O)C4C5C=CC(CO)(O5)C4C3=O)cc2)cc1` | f=2.0 | 15.0 mmol | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.92 MPa (@500 mm/min) | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 151.3 % (@500 mm/min) | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -59.0 C | main:Section 3.2 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `tensile_strength_MPa` | 0.82 MPa (@500 mm/min) | main:Section 3.3 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `elongation_at_break_pct` | 137.5 % (@500 mm/min) | main:Section 3.3 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 89.1 % | main:Section 3.3 |

### Sample `PET-DA-PU/Al/Na2SO4`
- **Scope:** `nanocomposite_or_filled` | **Dynamic Bonds:** `diels_alder, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `P(THF-co-EO)` | poly(tetrahydrofuran)-co-(ethyleneoxide) (PET, Mn = 4000 g mol-1) | `[*]CCCCOCCO[*]` | Mn=4000.0, f=2.0 | 5.0 mmol | main:Section 2.2-2.3 |
| `isocyanate` | `TDI` | toluene-2,4-diisocyanate (TDI) | `Cc1ccc(N=C=O)cc1N=C=O` | f=2.0 | 20.0 mmol | main:Section 2.2-2.3 |
| `dynamic_linker` | `DA_diol` | DA diol (BMI + 2 furfuryl alcohol cycloadduct) | `O=C1C2C3C=CC(CO)(O3)C2C(=O)N1c1ccc(Cc2ccc(N3C(=O)C4C5C=CC(CO)(O5)C4C3=O)cc2)cc1` | f=2.0 | 15.0 mmol | main:Section 2.2-2.3 |
| `filler_or_nanomaterial` | `FILLER` | Al powder (20 um) | — | — | 25.0 wt_pct | main:Section 2.4 |
| `filler_or_nanomaterial` | `FILLER` | Na2SO4 | — | — | 25.0 wt_pct | main:Section 2.4 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.72 MPa (@500 mm/min) | main:Table 1 & Section 3.5 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.82 MPa (@500 mm/min) | main:Table 1 & Section 3.5 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 945.8 % (@500 mm/min) | main:Table 1 & Section 3.5 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `youngs_modulus_MPa` | 1.56 MPa (@500 mm/min) | main:Table 1 & Section 3.5 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `tensile_strength_MPa` | 0.72 MPa (@500 mm/min) | main:Table 1 & Section 3.5 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `elongation_at_break_pct` | 926.2 % (@500 mm/min) | main:Table 1 & Section 3.5 |
| `heal_100C_20min_60C_48h_c1` | `thermal` | 100.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 87.8 % | main:Table 1 & Section 3.5 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
