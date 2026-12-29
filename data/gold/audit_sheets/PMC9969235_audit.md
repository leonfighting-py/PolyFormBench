# Audit Sign-Off Sheet — `PMC9969235`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Vitrimer ionogels towards sustainable solid-state electrolytes
- **DOI:** `10.1039/d2ra06829j` | **Journal:** RSC Advances (2023) | **License:** `CC BY 3.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **6** formulations · **6** treatment branches · **32** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Mixed neat dry S-transalkylation polythioether vitrimers (PTE-BuOBrs1/2/5) + non-dynamic control (PTE) + 50 wt% ionic-liquid-swollen ionogels (HYDROGEL_OR_ORGANOGEL OOD scope). All DSC Tg, DMA Talpha, moduli, elongations, extractable contents, and Arrhenius Ea verified verbatim from main-text Tables 1-3.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `PTE`
- **Scope:** `non_dynamic_control` | **Dynamic Bonds:** `none` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `gel_content_pct` | 96.4 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -44.7 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -30.0 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.7 MPa | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 90.0 % | main:Table 1 |

### Sample `PTE-BuOBrs1`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `ionic_interaction` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `dynamic_linker` | `BuOBrs` | butyl-4-bromobenzenesulfonate (BuOBrs) | `CCCCOS(=O)(=O)c1ccc(Br)cc1` | f=1.0 | 0.042 mmol | main:Experimental - Preparation of PTE-BuOBrs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `gel_content_pct` | 96.2 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -44.5 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -25.6 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.3 MPa | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 71.0 % | main:Table 1 |

### Sample `PTE-BuOBrs2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `ionic_interaction` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `dynamic_linker` | `BuOBrs` | butyl-4-bromobenzenesulfonate (BuOBrs) | `CCCCOS(=O)(=O)c1ccc(Br)cc1` | f=1.0 | 0.084 mmol | main:Experimental - Preparation of PTE-BuOBrs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `gel_content_pct` | 92.3 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -44.6 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -24.3 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.2 MPa | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 71.0 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 73.6 kJ/mol | main:Table 2 |

### Sample `PTE-BuOBrs5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `ionic_interaction` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `dynamic_linker` | `BuOBrs` | butyl-4-bromobenzenesulfonate (BuOBrs) | `CCCCOS(=O)(=O)c1ccc(Br)cc1` | f=1.0 | 0.21 mmol | main:Experimental - Preparation of PTE-BuOBrs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `gel_content_pct` | 85.7 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -45.0 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -21.0 C | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.1 MPa | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 53.0 % | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 60.6 kJ/mol | main:Table 2 |

### Sample `PTE-BuOBrs2-TFSI50`
- **Scope:** `hydrogel_or_organogel` | **Dynamic Bonds:** `ionic_interaction` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `dynamic_linker` | `BuOBrs` | butyl-4-bromobenzenesulfonate (BuOBrs) | `CCCCOS(=O)(=O)c1ccc(Br)cc1` | f=1.0 | 0.084 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `filler_or_nanomaterial` | `FILLER` | EMIM TFSI ionic liquid (ionogel phase) | — | — | 50.0 wt_pct | main:Table 3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -51.2 C | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -29.5 C | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 0.9 MPa | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 55.0 % | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 119.0 kJ/mol | main:Results - Dynamic behavior of the ionogels |

### Sample `PTE-BuOBrs2-Trif50`
- **Scope:** `hydrogel_or_organogel` | **Dynamic Bonds:** `ionic_interaction` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PEGDA` | poly(ethylene glycol) diacrylate (PEGDA, Mn = 700 g mol-1) | `[*]CCO[*]` | Mn=700.0, f=2.0 | 2.1 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `chain_extender` | `DT` | 1,4-butanediol bis(thioglycolate) (DT) | `O=C(CS)OCCCCOC(=O)CS` | f=2.0 | 1.05 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `crosslinker` | `TT` | trimethylolpropane tris(3-mercaptopropionate) (TT) | `CCC(COC(=O)CCS)(COC(=O)CCS)COC(=O)CCS` | f=3.0 | 0.7 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `dynamic_linker` | `BuOBrs` | butyl-4-bromobenzenesulfonate (BuOBrs) | `CCCCOS(=O)(=O)c1ccc(Br)cc1` | f=1.0 | 0.084 mmol | main:Experimental - Preparation of PTE-BuOBrs |
| `filler_or_nanomaterial` | `FILLER` | EMIM triflate ionic liquid (ionogel phase) | — | — | 50.0 wt_pct | main:Table 3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -55.8 C | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -29.5 C | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 0.9 MPa | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 33.0 % | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 96.0 kJ/mol | main:Results - Dynamic behavior of the ionogels |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
