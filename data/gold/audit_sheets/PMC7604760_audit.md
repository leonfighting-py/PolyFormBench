# Audit Sign-Off Sheet — `PMC7604760`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** A Degradable and Self-Healable Vitrimer Based on Non-isocyanate Polyurethane
- **DOI:** `10.3389/fchem.2020.585569` | **Journal:** Frontiers in Chemistry (2020) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L2_cross_si` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **5** formulations · **6** treatment branches · **8** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Non-isocyanate polyurethane (NIPU) transcarbonation vitrimer series (PUE-1 to PUE-5). Complete molar feed table (SI Table S1) and per-sample mechanical/thermal tables (SI Tables S2 & S4) reside in the DOCX SI file.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `PUE-1`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `transesterification, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `dynamic_linker` | `Bcc` | bis(6-membered cyclic carbonate) (Bcc) | `CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1` | f=2.0 | — | main:Experimental - Preparation of Polymer PUE |
| `oligomer_soft_segment` | `ATBN` | amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol) | `[*]CC=CC[*]CC(C#N)[*]` | Mn=402.0, f=2.0 | — | main:Experimental - Preparation of Polymer PUE |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.79 MPa | main:Results - Mechanical Properties |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1696.0 % | main:Results - Mechanical Properties |

### Sample `PUE-2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `transesterification, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `dynamic_linker` | `Bcc` | bis(6-membered cyclic carbonate) (Bcc) | `CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1` | f=2.0 | — | main:Experimental - Preparation of Polymer PUE |
| `oligomer_soft_segment` | `ATBN` | amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol) | `[*]CC=CC[*]CC(C#N)[*]` | Mn=402.0, f=2.0 | — | main:Experimental - Preparation of Polymer PUE |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `PUE-3`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `transesterification, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `dynamic_linker` | `Bcc` | bis(6-membered cyclic carbonate) (Bcc) | `CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1` | f=2.0 | — | main:Experimental - Preparation of Polymer PUE |
| `oligomer_soft_segment` | `ATBN` | amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol) | `[*]CC=CC[*]CC(C#N)[*]` | Mn=402.0, f=2.0 | — | main:Experimental - Preparation of Polymer PUE |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `PUE-4`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `transesterification, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `dynamic_linker` | `Bcc` | bis(6-membered cyclic carbonate) (Bcc) | `CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1` | f=2.0 | — | main:Experimental - Preparation of Polymer PUE |
| `oligomer_soft_segment` | `ATBN` | amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol) | `[*]CC=CC[*]CC(C#N)[*]` | Mn=402.0, f=2.0 | — | main:Experimental - Preparation of Polymer PUE |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 55.09 kJ/mol | main:Results - Thermal Properties and Dynamic Nature |
| `pristine` | `none_pristine` | — | — | 0 | `Td_5pct_C` | 214.0 C | main:Results - Thermal Properties and Dynamic Nature |
| `heal_85C_12h_c1` | `thermal` | 85.0 | 12.0 | 1 | `healing_eff_stress_pct` | 34.9 % | main:Results - Self-Healing Properties |
| `heal_100C_6h_c1` | `thermal` | 100.0 | 6.0 | 1 | `healing_eff_stress_pct` | 62.8 % | main:Results - Self-Healing Properties |
| `heal_100C_12h_c1` | `thermal` | 100.0 | 12.0 | 1 | `healing_eff_stress_pct` | 88.4 % | main:Results - Self-Healing Properties |

### Sample `PUE-5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `transesterification, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `dynamic_linker` | `Bcc` | bis(6-membered cyclic carbonate) (Bcc) | `CCC1(COCC2(CC)COC(=O)OC2)COC(=O)OC1` | f=2.0 | 1.72 mmol | main:Experimental - Preparation of Polymer PUE |
| `oligomer_soft_segment` | `ATBN` | amino-terminated liquid nitrile rubber (ATBN, Mn = 402 g/mol) | `[*]CC=CC[*]CC(C#N)[*]` | Mn=402.0, f=2.0 | — | main:Experimental - Preparation of Polymer PUE |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 2.09 MPa | main:Results - Mechanical Properties |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
