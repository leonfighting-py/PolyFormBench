# Audit Sign-Off Sheet — `PMC8434390`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Preparation and Properties of Self-Healing Waterborne Polyurethane Based on Dynamic Disulfide Bond
- **DOI:** `10.3390/polym13172936` | **Journal:** Polymers (2021) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `False` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **3** formulations · **13** treatment branches · **37** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 1 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Paper contains an internal typo: Materials (Sec 2.1) & Table 1 specify HDI, whereas Sec 2.2 prose & Sec 4 mention IPDI. Table 1 (HDI) used as primary formulation source. TEA is Triethylamine neutralizer (not triethanolamine). WPU2 reprocessed strength (3.39 MPa) exceeds pristine (2.85 MPa) and triggers V07_REPROCESSED_EXCEEDS_PRISTINE warning as expected.

## 2. Deterministic Verifier Findings
| Severity | Rule ID | Path | Message |
|---|---|---|---|
| `WARNING` | `V07_REPROCESSED_EXCEEDS_PRISTINE` | `formulations[WPU2].branches[reprocess_130C_20min_c1]` | Post-treatment tensile strength (3.39 MPa) exceeds pristine (2.85 MPa) by >10% (ratio=118.9%, stimulus=hot_press_reprocess). |

## 3. Extracted Formulations & Provenance
### Sample `WPU1`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `1.4` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HDI` | HDI | `O=C=NCCCCCCN=C=O` | f=2.0 | 3.5 mol_ratio | main:Table 1 |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 1000) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 0.55 mol_ratio | main:Table 1 |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.85 mol_ratio | main:Table 1 |
| `dynamic_linker` | `HEDS` | HEDS | `OCCSSCCO` | f=2.0 | 1.1 mol_ratio | main:Table 1 |
| `catalyst` | `TEA_neutralizer` | TEA (Triethylamine) | `CCN(CC)CC` | f=0.0 | 0.85 mol_ratio | main:Table 1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 13.75 MPa (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 820.01 % (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Td_5pct_C` | 256.0 C | main:Table 2 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `tensile_strength_MPa` | 3.85 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `elongation_at_break_pct` | 71.67 % (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `healing_eff_stress_pct` | 28.0 % | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `tensile_strength_MPa` | 3.99 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `elongation_at_break_pct` | 151.12 % (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `healing_eff_stress_pct` | 29.02 % | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `tensile_strength_MPa` | 3.26 MPa (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `elongation_at_break_pct` | 23.9 % (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `healing_eff_stress_pct` | 23.7 % | main:Table 3 |

### Sample `WPU2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `1.4` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HDI` | HDI | `O=C=NCCCCCCN=C=O` | f=2.0 | 3.5 mol_ratio | main:Table 1 |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 1000) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 0.83 mol_ratio | main:Table 1 |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.85 mol_ratio | main:Table 1 |
| `dynamic_linker` | `HEDS` | HEDS | `OCCSSCCO` | f=2.0 | 0.83 mol_ratio | main:Table 1 |
| `catalyst` | `TEA_neutralizer` | TEA (Triethylamine) | `CCN(CC)CC` | f=0.0 | 0.85 mol_ratio | main:Table 1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 2.85 MPa (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1427.78 % (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Td_5pct_C` | 264.0 C | main:Table 2 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `tensile_strength_MPa` | 2.43 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `elongation_at_break_pct` | 1213.34 % (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `healing_eff_stress_pct` | 85.26 % | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `tensile_strength_MPa` | 2.74 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `elongation_at_break_pct` | 1365.01 % (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `healing_eff_stress_pct` | 96.14 % | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `tensile_strength_MPa` | 2.4 MPa (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `elongation_at_break_pct` | 1235.01 % (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `healing_eff_stress_pct` | 84.21 % | main:Table 3 |
| `reprocess_130C_20min_c1` | `hot_press_reprocess` | 130.0 | 0.333 | 1 | `tensile_strength_MPa` | 3.39 MPa (@100 mm/min) | main:Section 3.6 & Section 4 |

### Sample `WPU3`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `disulfide, hydrogen_bond` | **Reported r(NCO/OH):** `1.4` | **Waterborne:** `True` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HDI` | HDI | `O=C=NCCCCCCN=C=O` | f=2.0 | 3.5 mol_ratio | main:Table 1 |
| `oligomer_soft_segment` | `PTMG` | PTMG (Mn = 1000) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 1.1 mol_ratio | main:Table 1 |
| `hydrophilic_monomer` | `DMPA` | DMPA | `CC(CO)(CO)C(=O)O` | f=2.0 | 0.85 mol_ratio | main:Table 1 |
| `dynamic_linker` | `HEDS` | HEDS | `OCCSSCCO` | f=2.0 | 0.55 mol_ratio | main:Table 1 |
| `catalyst` | `TEA_neutralizer` | TEA (Triethylamine) | `CCN(CC)CC` | f=0.0 | 0.85 mol_ratio | main:Table 1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 1.84 MPa (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 2053.08 % (@100 mm/min) | main:Table 3 |
| `pristine` | `none_pristine` | — | — | 0 | `Td_5pct_C` | 270.0 C | main:Table 2 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `tensile_strength_MPa` | 1.64 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `elongation_at_break_pct` | 1719.64 % (@100 mm/min) | main:Table 3 |
| `heal_70C_2h_c1` | `thermal` | 70.0 | 2.0 | 1 | `healing_eff_stress_pct` | 89.13 % | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `tensile_strength_MPa` | 1.79 MPa (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `elongation_at_break_pct` | 1880.01 % (@100 mm/min) | main:Table 3 |
| `heal_70C_4h_c1` | `thermal` | 70.0 | 4.0 | 1 | `healing_eff_stress_pct` | 97.28 % | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `tensile_strength_MPa` | 1.58 MPa (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `elongation_at_break_pct` | 1671.88 % (@100 mm/min) | main:Table 3 |
| `heal_25C_24h_c1` | `room_temperature` | 25.0 | 24.0 | 1 | `healing_eff_stress_pct` | 85.86 % | main:Table 3 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
