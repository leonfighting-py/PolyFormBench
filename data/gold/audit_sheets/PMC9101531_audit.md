# Audit Sign-Off Sheet — `PMC9101531`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Self-Healable, Strong, and Tough Polyurethane Elastomer Enabled by Carbamate-Containing Chain Extenders Derived from Ethyl Carbonate
- **DOI:** `10.3390/polym14091673` | **Journal:** Polymers (2022) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L2_cross_si` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **8** formulations · **9** treatment branches · **21** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> 8 main-text verified carbamate-H-bond TPU formulations (including custom extenders BDM and BDH plus EG-1.7 control). Full R-series feed & mechanical tables reside in SI Tables S3-S12. Note paper defines R = [NCO]/[OH_PTMEG] rather than total r(NCO/OH).

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `BDM-1.4`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDM` | bis(2-hydroxyethyl) (1,3-phenylenebis(methylene))dicarbamate (BDM) | `O=C(NCc1cccc(CNC(=O)OCCO)c1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.61 MPa (@100 mm/min) | main:Section 3.2 |

### Sample `BDM-1.7`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDM` | bis(2-hydroxyethyl) (1,3-phenylenebis(methylene))dicarbamate (BDM) | `O=C(NCc1cccc(CNC(=O)OCCO)c1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 20.55 MPa (@100 mm/min) | main:Section 3.2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1667.0 % (@100 mm/min) | main:Section 3.2 |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 83.5 MJ/m^3 (@100 mm/min) | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | 30.4 C | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `lap_shear_strength_MPa` | 4.59 MPa (@50 mm/min) | main:Section 3.4 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_stress_pct` | 100.0 % | main:Section 3.3 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_strain_pct` | 100.0 % | main:Section 3.3 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_toughness_pct` | 100.0 % | main:Section 3.3 |

### Sample `BDM-2.0`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Section 2.2-2.3 |
| `chain_extender` | `BDM` | bis(2-hydroxyethyl) (1,3-phenylenebis(methylene))dicarbamate (BDM) | `O=C(NCc1cccc(CNC(=O)OCCO)c1)OCCO` | f=2.0 | 20.0 mmol | main:Section 2.2-2.3 |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `BDM-2.3`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDM` | bis(2-hydroxyethyl) (1,3-phenylenebis(methylene))dicarbamate (BDM) | `O=C(NCc1cccc(CNC(=O)OCCO)c1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `lap_shear_strength_MPa` | 12.91 MPa (@50 mm/min) | main:Section 3.4 |

### Sample `BDH-1.1`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDH` | bis(2-hydroxyethyl) (methylenebis(cyclohexane-4,1-diyl))dicarbamate (BDH) | `O=C(NC1CCC(CC2CCC(NC(=O)OCCO)CC2)CC1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.19 MPa (@100 mm/min) | main:Section 3.2 |

### Sample `BDH-1.7`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDH` | bis(2-hydroxyethyl) (methylenebis(cyclohexane-4,1-diyl))dicarbamate (BDH) | `O=C(NC1CCC(CC2CCC(NC(=O)OCCO)CC2)CC1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 37.07 MPa (@100 mm/min) | main:Section 3.2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1128.0 % (@100 mm/min) | main:Section 3.2 |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 118.8 MJ/m^3 (@100 mm/min) | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | 29.8 C | main:Section 3.3 |
| `pristine` | `none_pristine` | — | — | 0 | `lap_shear_strength_MPa` | 4.82 MPa (@50 mm/min) | main:Section 3.4 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_stress_pct` | 95.0 % | main:Section 3.3 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_strain_pct` | 95.0 % | main:Section 3.3 |
| `heal_60C_24h_c1` | `thermal` | 60.0 | 24.0 | 1 | `healing_eff_toughness_pct` | 95.0 % | main:Section 3.3 |

### Sample `BDH-2.0`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `BDH` | bis(2-hydroxyethyl) (methylenebis(cyclohexane-4,1-diyl))dicarbamate (BDH) | `O=C(NC1CCC(CC2CCC(NC(=O)OCCO)CC2)CC1)OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `lap_shear_strength_MPa` | 11.32 MPa (@50 mm/min) | main:Section 3.4 |

### Sample `EG-1.7`
- **Scope:** `non_dynamic_control` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 2.2-2.3 |
| `chain_extender` | `EG` | ethylene glycol (EG) | `OCCO` | f=2.0 | — | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.13 MPa (@100 mm/min) | main:Section 3.2 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
