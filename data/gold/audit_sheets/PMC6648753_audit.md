# Audit Sign-Off Sheet — `PMC6648753`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Self-Healing Mechanism of Microcracks on Waterborne Polyurethane with Tunable Disulfide Bond Contents
- **DOI:** `10.1021/acsomega.8b02923` | **Journal:** ACS Omega (2019) | **License:** `ACS AuthorChoice OA`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `False` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **8** formulations · **27** treatment branches · **55** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Complete 8-formulation Table 1 molar table + Table 5 DMA Tg + Table 6 multi-temperature (70/75/80 C) dual stress/strain healing matrix + Table 7 cohesive Ea. Disulfide exchange Ea from mixed WPU-10/WPU-L GPC kinetics = 20.42 kJ/mol.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `WPU-5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-5) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-5) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-5) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-5) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-5) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.1 mol_ratio | main:Table 1 (WPU-5) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.1 mol_ratio | main:Table 1 (WPU-5) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -20.9 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 193.8 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 47.14 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 42.3 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 30.9 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 11.96 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 27.96 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 7.69 % | main:Table 6 |

### Sample `WPU-6`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-6) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-6) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-6) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-6) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-6) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.08 mol_ratio | main:Table 1 (WPU-6) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.12 mol_ratio | main:Table 1 (WPU-6) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -20.87 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 152.8 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 72.84 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 74.61 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 67.31 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 71.18 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 64.79 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 71.21 % | main:Table 6 |

### Sample `WPU-7`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-7) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-7) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-7) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-7) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-7) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.06 mol_ratio | main:Table 1 (WPU-7) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.14 mol_ratio | main:Table 1 (WPU-7) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -18.77 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 134.78 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 93.41 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 90.6 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 89.82 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 82.25 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 88.75 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 83.32 % | main:Table 6 |

### Sample `WPU-8`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-8) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-8) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-8) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-8) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-8) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.04 mol_ratio | main:Table 1 (WPU-8) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.16 mol_ratio | main:Table 1 (WPU-8) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -18.18 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -33.0 C | main:Results - Glass-Transition Temperatures |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 122.67 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 100.0 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 100.0 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 100.0 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 103.94 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 94.56 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 97.14 % | main:Table 6 |

### Sample `WPU-9`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-9) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-9) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-9) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-9) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-9) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.02 mol_ratio | main:Table 1 (WPU-9) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.18 mol_ratio | main:Table 1 (WPU-9) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -22.02 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 144.54 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 89.61 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 96.98 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 97.92 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 101.04 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 57.61 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 57.93 % | main:Table 6 |

### Sample `WPU-10`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-10) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-10) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-10) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-10) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-10) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.2 mol_ratio | main:Table 1 (WPU-10) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -22.14 C | main:Table 5 |
| `pristine` | `none_pristine` | — | — | 0 | `Ea_kJ_mol` | 156.47 kJ/mol | main:Table 7 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 98.95 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 94.45 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 91.76 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 92.56 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 88.27 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 87.44 % | main:Table 6 |

### Sample `WPU-L`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 2000) | `[*]CC(C)O[*]` | Mn=2000.0, f=2.0 | 0.6 mol_ratio | main:Table 1 (WPU-L) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-L) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-L) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-L) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-L) |
| `dynamic_linker` | `HEDS` | 2-hydroxyethyl disulfide (HEDS) | `OCCSSCCO` | f=2.0 | 0.2 mol_ratio | main:Table 1 (WPU-L) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `WPU-C`
- **Scope:** `non_dynamic_control` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PPG` | PPG (Mn = 1000) | `[*]CC(C)O[*]` | Mn=1000.0, f=2.0 | 0.3 mol_ratio | main:Table 1 (WPU-C) |
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 0.9 mol_ratio | main:Table 1 (WPU-C) |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.224 mol_ratio | main:Table 1 (WPU-C) |
| `catalyst` | `TEA_neutralizer` | triethylamine (TEA) | `CCN(CC)CC` | f=0.0 | 0.224 mol_ratio | main:Table 1 (WPU-C) |
| `chain_extender` | `EDA` | ethylenediamine (EDA) | `NCCN` | f=2.0 | 0.166 mol_ratio | main:Table 1 (WPU-C) |
| `chain_extender` | `BDO` | 1,4-butylene glycol (BDO) | `OCCCCO` | f=2.0 | 0.2 mol_ratio | main:Table 1 (WPU-C) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 84.36 % | main:Table 6 |
| `heal_70C_20min_c1` | `thermal` | 70.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 71.14 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 66.65 % | main:Table 6 |
| `heal_75C_20min_c1` | `thermal` | 75.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 64.67 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_stress_pct` | 69.9 % | main:Table 6 |
| `heal_80C_20min_c1` | `thermal` | 80.0 | 0.3333 | 1 | `healing_eff_strain_pct` | 63.66 % | main:Table 6 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
