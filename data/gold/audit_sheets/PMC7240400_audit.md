# Audit Sign-Off Sheet — `PMC7240400`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Achievement of Both Mechanical Properties and Intrinsic Self-Healing under Body Temperature in Polyurethane Elastomers: A Synthesis Strategy from Waterborne Polymers
- **DOI:** `10.3390/polym12040989` | **Journal:** Polymers (2020) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **9** formulations · **32** treatment branches · **107** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Complete 9-formulation ortho/para disulfide isomerism benchmark verified verbatim from main-text Tables 1 & 2 plus Sections 4.4-4.5 (including ultrasound-induced healing on P22-6 and 44ODA non-disulfide control P44'-4).

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `P-0`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P-0) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 6.39 mmol | main:Table 1 (P-0) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.88 mmol | main:Table 1 (P-0) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.88 mmol | main:Table 1 (P-0) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P-0) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 0.57 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 0.16 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1205.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 0.14 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 1154.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 85.2 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 95.8 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 0.14 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 1142.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 85.3 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 94.8 % | main:Table 2 |

### Sample `P22-2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P22-2) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 5.88 mmol | main:Table 1 (P22-2) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.41 mmol | main:Table 1 (P22-2) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.41 mmol | main:Table 1 (P22-2) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P22-2) |
| `dynamic_linker` | `2-DTDA` | 2,2'-disulfanediyldianiline (22DTDA) | `Nc1ccccc1SSc1ccccc1N` | f=2.0 | 1.29 mmol | main:Table 1 (P22-2) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.74 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 2.58 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1439.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 2.24 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 1393.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 86.8 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 96.8 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 2.08 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 1386.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 80.5 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 96.3 % | main:Table 2 |

### Sample `P44-2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P44-2) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 5.88 mmol | main:Table 1 (P44-2) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.41 mmol | main:Table 1 (P44-2) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.41 mmol | main:Table 1 (P44-2) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P44-2) |
| `dynamic_linker` | `DTDA` | 4,4'-disulfanediyldianiline (44DTDA) | `Nc1ccc(SSc2ccc(N)cc2)cc1` | f=2.0 | 1.29 mmol | main:Table 1 (P44-2) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 2.9 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 8.06 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1449.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 2.97 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 514.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 36.8 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 35.5 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 1.93 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 290.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 23.9 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 20.0 % | main:Table 2 |

### Sample `P22-4`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P22-4) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 4.9 mmol | main:Table 1 (P22-4) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.0 mmol | main:Table 1 (P22-4) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.0 mmol | main:Table 1 (P22-4) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P22-4) |
| `dynamic_linker` | `2-DTDA` | 2,2'-disulfanediyldianiline (22DTDA) | `Nc1ccccc1SSc1ccccc1N` | f=2.0 | 2.38 mmol | main:Table 1 (P22-4) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 6.51 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 18.4 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1260.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 15.4 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 1215.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 83.4 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 96.4 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 13.8 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 1150.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 75.2 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 91.3 % | main:Table 2 |
| `heal_50C_1h_c1` | `thermal` | 50.0 | 1.0 | 1 | `tensile_strength_MPa` | 10.24 MPa (@50 mm/min) | main:Section 4.4.1 |
| `heal_50C_1h_c1` | `thermal` | 50.0 | 1.0 | 1 | `elongation_at_break_pct` | 1024.0 % (@50 mm/min) | main:Section 4.4.1 |
| `heal_37C_1h_c1` | `thermal` | 37.0 | 1.0 | 1 | `tensile_strength_MPa` | 6.3 MPa (@50 mm/min) | main:Section 4.4.1 |
| `heal_37C_1h_c1` | `thermal` | 37.0 | 1.0 | 1 | `elongation_at_break_pct` | 684.0 % (@50 mm/min) | main:Section 4.4.1 |
| `reprocess_100C_10min_c1` | `hot_press_reprocess` | 100.0 | 0.1667 | 1 | `healing_eff_stress_pct` | 100.0 % | main:Section 4.5 |
| `reprocess_100C_10min_c1` | `hot_press_reprocess` | 100.0 | 0.1667 | 1 | `healing_eff_strain_pct` | 100.0 % | main:Section 4.5 |

### Sample `P44-4`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P44-4) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 4.9 mmol | main:Table 1 (P44-4) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.0 mmol | main:Table 1 (P44-4) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.0 mmol | main:Table 1 (P44-4) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P44-4) |
| `dynamic_linker` | `DTDA` | 4,4'-disulfanediyldianiline (44DTDA) | `Nc1ccc(SSc2ccc(N)cc2)cc1` | f=2.0 | 2.38 mmol | main:Table 1 (P44-4) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 9.59 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 23.7 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1155.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 3.1 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 133.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 13.1 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 11.5 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 2.39 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 135.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 10.1 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 11.7 % | main:Table 2 |

### Sample `P44'-4`
- **Scope:** `non_dynamic_control` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P44'-4) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 4.9 mmol | main:Table 1 (P44'-4) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 5.0 mmol | main:Table 1 (P44'-4) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 5.0 mmol | main:Table 1 (P44'-4) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P44'-4) |
| `chain_extender` | `44ODA` | 4,4'-oxydianiline (44ODA) | `Nc1ccc(Oc2ccc(N)cc2)cc1` | f=2.0 | 2.94 mmol | main:Table 1 (P44'-4) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 9.8 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 26.9 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1053.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 1.69 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 29.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 6.3 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 2.7 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 0.0 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 0.0 % | main:Table 2 |
| `reprocess_150C_10min_c1` | `hot_press_reprocess` | 150.0 | 0.1667 | 1 | `healing_eff_stress_pct` | 31.5 % | main:Section 4.5 |
| `reprocess_150C_10min_c1` | `hot_press_reprocess` | 150.0 | 0.1667 | 1 | `healing_eff_strain_pct` | 38.6 % | main:Section 4.5 |

### Sample `P22-6`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P22-6) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 4.31 mmol | main:Table 1 (P22-6) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 4.66 mmol | main:Table 1 (P22-6) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 4.66 mmol | main:Table 1 (P22-6) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P22-6) |
| `dynamic_linker` | `2-DTDA` | 2,2'-disulfanediyldianiline (22DTDA) | `Nc1ccccc1SSc1ccccc1N` | f=2.0 | 3.34 mmol | main:Table 1 (P22-6) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 12.1 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 20.3 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1173.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 12.5 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 917.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 61.8 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 78.2 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 6.6 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 572.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 32.0 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 50.8 % | main:Table 2 |
| `heal_ultrasound_37C_30min_c1` | `ultrasound` | 37.0 | 0.5 | 1 | `tensile_strength_MPa` | 16.0 MPa (@50 mm/min) | main:Section 4.4.3 |
| `heal_ultrasound_37C_30min_c1` | `ultrasound` | 37.0 | 0.5 | 1 | `elongation_at_break_pct` | 1056.0 % (@50 mm/min) | main:Section 4.4.3 |

### Sample `P22-8`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P22-8) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 3.79 mmol | main:Table 1 (P22-8) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 4.32 mmol | main:Table 1 (P22-8) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 4.32 mmol | main:Table 1 (P22-8) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P22-8) |
| `dynamic_linker` | `2-DTDA` | 2,2'-disulfanediyldianiline (22DTDA) | `Nc1ccccc1SSc1ccccc1N` | f=2.0 | 4.15 mmol | main:Table 1 (P22-8) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 15.0 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 22.1 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1102.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 8.84 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 479.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 40.0 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 43.5 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 3.51 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 71.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 15.9 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 6.4 % | main:Table 2 |

### Sample `P22-10`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 13.5 mmol | main:Table 1 (P22-10) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 3.35 mmol | main:Table 1 (P22-10) |
| `hydrophilic_monomer` | `DMBA` | 2,2'-bis(hydroxymethyl)butyric acid (DMBA) | `CCC(CO)(CO)C(=O)O` | f=2.0 | 4.05 mmol | main:Table 1 (P22-10) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 4.05 mmol | main:Table 1 (P22-10) |
| `crosslinker` | `TETA` | triethylenetetramine (TETA) | `NCCNCCNCCN` | f=4.0 | 0.62 mmol | main:Table 1 (P22-10) |
| `dynamic_linker` | `2-DTDA` | 2,2'-disulfanediyldianiline (22DTDA) | `Nc1ccccc1SSc1ccccc1N` | f=2.0 | 4.87 mmol | main:Table 1 (P22-10) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 24.9 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 30.0 MPa (@50 mm/min) | main:Table 2 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1011.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `tensile_strength_MPa` | 9.57 MPa (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `elongation_at_break_pct` | 304.0 % (@50 mm/min) | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_stress_pct` | 31.9 % | main:Table 2 |
| `heal_50C_24h_c1` | `thermal` | 50.0 | 24.0 | 1 | `healing_eff_strain_pct` | 30.1 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `tensile_strength_MPa` | 1.95 MPa (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `elongation_at_break_pct` | 9.0 % (@50 mm/min) | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_stress_pct` | 6.5 % | main:Table 2 |
| `heal_37C_24h_c1` | `thermal` | 37.0 | 24.0 | 1 | `healing_eff_strain_pct` | 0.9 % | main:Table 2 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
