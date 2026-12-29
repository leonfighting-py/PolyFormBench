# Audit Sign-Off Sheet — `PMC9733714`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Preparation and properties of water-assisted self-healing waterborne polyurethane based on dynamic boric acid ester bonds and multiple hydrogen bonds
- **DOI:** `10.1039/d2ra07000f` | **Journal:** RSC Advances (2022) | **License:** `CC BY 3.0`
- **Evidence Tier:** `L2_cross_si` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **7** formulations · **11** treatment branches · **34** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Complete 7-formulation mmol table verified verbatim from main-text Table 1 (all r=1.000). Pristine mechanical values for IP-DAP45-BA5-WPU, IP-DAP35-BA15-WPU, and IP-DAP25-BA25-WPU reside in SI Table S2 and are left empty pending human SI PDF audit pass.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `IP-DAP50-BA0-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP50-BA0-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP50-BA0-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP50-BA0-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP50-BA0-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 25.0 mmol | main:Table 1 (IP-DAP50-BA0-WPU) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 18.89 MPa (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 898.16 % (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 54.82 MJ/m^3 (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -54.47 C | main:Results - DMA analysis |
| `heal_60C_36h_c1` | `thermal` | 60.0 | 36.0 | 1 | `tensile_strength_MPa` | 5.63 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `tensile_strength_MPa` | 7.32 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_stress_pct` | 38.61 % | main:Results - Self-healing performance |

### Sample `IP-DAP45-BA5-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 22.5 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 1.67 mmol | main:Table 1 (IP-DAP45-BA5-WPU) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `IP-DAP40-BA10-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 19.98 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 3.33 mmol | main:Table 1 (IP-DAP40-BA10-WPU) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 23.88 MPa (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 857.98 % (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 73.91 MJ/m^3 (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -55.15 C | main:Results - DMA analysis |
| `heal_60C_36h_c1` | `thermal` | 60.0 | 36.0 | 1 | `tensile_strength_MPa` | 9.41 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_60C_36h_c1` | `thermal` | 60.0 | 36.0 | 1 | `healing_eff_strain_pct` | 72.3 % | main:Results - Self-healing performance |
| `heal_80C_40h_dry_c1` | `thermal` | 80.0 | 40.0 | 1 | `tensile_strength_MPa` | 21.26 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_dry_c1` | `thermal` | 80.0 | 40.0 | 1 | `elongation_at_break_pct` | 679.52 % (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_dry_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_stress_pct` | 89.07 % | main:Results - Self-healing performance |
| `heal_80C_40h_dry_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_strain_pct` | 79.02 % | main:Results - Self-healing performance |
| `heal_80C_36h_water_c1` | `water_or_moisture` | 80.0 | 36.0 | 1 | `tensile_strength_MPa` | 21.67 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_36h_water_c1` | `water_or_moisture` | 80.0 | 36.0 | 1 | `elongation_at_break_pct` | 787.29 % (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_36h_water_c1` | `water_or_moisture` | 80.0 | 36.0 | 1 | `healing_eff_stress_pct` | 90.74 % | main:Results - Self-healing performance |
| `heal_80C_36h_water_c1` | `water_or_moisture` | 80.0 | 36.0 | 1 | `healing_eff_strain_pct` | 91.29 % | main:Results - Self-healing performance |

### Sample `IP-DAP35-BA15-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 17.5 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 5.0 mmol | main:Table 1 (IP-DAP35-BA15-WPU) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `IP-DAP30-BA20-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 15.0 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 6.67 mmol | main:Table 1 (IP-DAP30-BA20-WPU) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 30.78 MPa (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 930.12 % (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 92.74 MJ/m^3 (@50 mm/min) | main:Results - Mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -53.46 C | main:Results - DMA analysis |
| `heal_60C_36h_c1` | `thermal` | 60.0 | 36.0 | 1 | `tensile_strength_MPa` | 9.46 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `tensile_strength_MPa` | 17.34 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `elongation_at_break_pct` | 627.76 % (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_stress_pct` | 56.33 % | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_strain_pct` | 69.85 % | main:Results - Self-healing performance |

### Sample `IP-DAP25-BA25-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |
| `chain_extender` | `DAPy` | 2,6-diaminopyridine (DAP) | `Nc1cccc(N)n1` | f=2.0 | 12.5 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 8.33 mmol | main:Table 1 (IP-DAP25-BA25-WPU) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `tensile_strength_MPa` | 8.73 MPa (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `elongation_at_break_pct` | 422.7 % (@50 mm/min) | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_stress_pct` | 36.74 % | main:Results - Self-healing performance |
| `heal_80C_40h_c1` | `thermal` | 80.0 | 40.0 | 1 | `healing_eff_strain_pct` | 55.12 % | main:Results - Self-healing performance |

### Sample `IP-DAP0-BA50-WPU`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `boronic_ester, hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `True` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 75.0 mmol | main:Table 1 (IP-DAP0-BA50-WPU) |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 2000) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | 24.0 mmol | main:Table 1 (IP-DAP0-BA50-WPU) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 26.0 mmol | main:Table 1 (IP-DAP0-BA50-WPU) |
| `catalyst` | `TEA_neutralizer` | TEA (triethylamine) | `CCN(CC)CC` | f=0.0 | 26.0 mmol | main:Table 1 (IP-DAP0-BA50-WPU) |
| `dynamic_linker` | `BoricAcid` | boric acid (BA) | `OB(O)O` | f=3.0 | 16.67 mmol | main:Table 1 (IP-DAP0-BA50-WPU) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
