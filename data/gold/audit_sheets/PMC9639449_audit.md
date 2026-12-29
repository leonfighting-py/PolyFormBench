# Audit Sign-Off Sheet — `PMC9639449`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Adhesive and Self-Healing Polyurethanes with Tunable Multifunctionality
- **DOI:** `10.34133/2022/9795682` | **Journal:** Research (2022) | **License:** `CC BY 4.0`
- **Evidence Tier:** `L2_cross_si` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **3** formulations · **6** treatment branches · **10** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> PTMEG Mn series (650 / 1000 / 2000 g/mol) testing oligomer Mn disambiguation and acronym disambiguation ('DA' = dopamine, not Diels-Alder). Exact monomer feed table resides in SI Table S1; tensile values for 0.65 K and 2 K appear in Fig 2d curves.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `C-PU-PTMEG (0.65 K)`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `MDI` | diphenyl-methane-diisocyanate (MDI) | `O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1` | f=2.0 | — | main:Section 4.2 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 650 g/mol) | `[*]CCCCO[*]` | Mn=650.0, f=2.0 | — | main:Section 4.2 |
| `hydrophilic_monomer` | `DMPA` | 2,2-bis(hydroxymethyl)propionic acid (DMPA) | `CC(CO)(CO)C(=O)O` | f=2.0 | — | main:Section 4.2 |
| `dynamic_linker` | `Dopamine` | dopamine (DA) | `NCCc1ccc(O)c(O)c1` | f=1.0 | — | main:Section 4.2 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | 18.6 C | main:Section 2.1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | 16.5 C | main:Section 2.1 |
| `heal_37C_12h_PBS_c1` | `water_or_moisture` | 37.0 | 12.0 | 1 | `healing_eff_stress_pct` | 38.4 % | main:Section 2.3 |

### Sample `C-PU-PTMEG (1 K)`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `MDI` | diphenyl-methane-diisocyanate (MDI) | `O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1` | f=2.0 | — | main:Section 4.2 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g/mol) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Section 4.2 |
| `hydrophilic_monomer` | `DMPA` | 2,2-bis(hydroxymethyl)propionic acid (DMPA) | `CC(CO)(CO)C(=O)O` | f=2.0 | — | main:Section 4.2 |
| `dynamic_linker` | `Dopamine` | dopamine (DA) | `NCCc1ccc(O)c(O)c1` | f=1.0 | — | main:Section 4.2 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 5.7 MPa (@200 mm/min) | main:Section 2.1 |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1138.7 % (@200 mm/min) | main:Section 2.1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | 7.2 C | main:Section 2.1 |
| `heal_37C_12h_PBS_c1` | `water_or_moisture` | 37.0 | 12.0 | 1 | `healing_eff_stress_pct` | 92.8 % | main:Section 2.3 |

### Sample `C-PU-PTMEG (2 K)`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `MDI` | diphenyl-methane-diisocyanate (MDI) | `O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1` | f=2.0 | — | main:Section 4.2 |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 2000 g/mol) | `[*]CCCCO[*]` | Mn=2000.0, f=2.0 | — | main:Section 4.2 |
| `hydrophilic_monomer` | `DMPA` | 2,2-bis(hydroxymethyl)propionic acid (DMPA) | `CC(CO)(CO)C(=O)O` | f=2.0 | — | main:Section 4.2 |
| `dynamic_linker` | `Dopamine` | dopamine (DA) | `NCCc1ccc(O)c(O)c1` | f=1.0 | — | main:Section 4.2 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -23.8 C | main:Section 2.1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -28.4 C | main:Section 2.1 |
| `heal_37C_2h_PBS_c1` | `water_or_moisture` | 37.0 | 2.0 | 1 | `healing_eff_stress_pct` | 96.7 % | main:Section 2.3 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
