# Audit Sign-Off Sheet — `PMC8979244`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Transparent, self-recoverable, highly tough, puncture and tear resistant polyurethane supramolecular elastomer with fast self-healing capacity via 'hard-soft' hard domain design
- **DOI:** `10.1039/d1ra07083e` | **Journal:** RSC Advances (2022) | **License:** `CC BY 3.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **6** formulations · **7** treatment branches · **15** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Complete 6-sample Table 1 molar feed benchmark with two custom-synthesized monomers (HMIC and GL) verified via RDKit exact MW matching Experimental gravimetry. Surface-coated MWCNTs-UPy flexible sensor demo in Fig 5 is not a bulk composite formulation.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `PU-HM5-HP5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM5-HP5) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM5-HP5) |
| `dynamic_linker` | `custom:HMIC` | 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC) | `Cc1nc(N)[nH]c(=O)c1CCO` | f=2.0 | 10.0 mmol | main:Table 1 (PU-HM5-HP5) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 10.0 mmol | main:Table 1 (PU-HM5-HP5) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 2.67 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 27.237 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1831.124 % (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 211.935 MJ/m^3 (@100 mm/min) | main:Results and discussion (Fig 2) |
| `heal_80C_3h_c1` | `thermal` | 80.0 | 3.0 | 1 | `healing_eff_stress_pct` | 36.0 % | main:Results and discussion (Fig 4) |

### Sample `PU-HM4-HP6`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM4-HP6) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM4-HP6) |
| `dynamic_linker` | `custom:HMIC` | 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC) | `Cc1nc(N)[nH]c(=O)c1CCO` | f=2.0 | 8.0 mmol | main:Table 1 (PU-HM4-HP6) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 12.0 mmol | main:Table 1 (PU-HM4-HP6) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 1.896 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 20.531 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 2043.749 % (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 146.097 MJ/m^3 (@100 mm/min) | main:Results and discussion (Fig 2) |
| `heal_25C_6h_c1` | `room_temperature` | 25.0 | 6.0 | 1 | `tensile_strength_MPa` | 1.3 MPa (@100 mm/min) | main:Results and discussion (Fig 4) |
| `heal_80C_3h_c1` | `thermal` | 80.0 | 3.0 | 1 | `healing_eff_stress_pct` | 82.0 % | main:Results and discussion (Fig 4) |

### Sample `PU-HM3-HP7`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM3-HP7) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM3-HP7) |
| `dynamic_linker` | `custom:HMIC` | 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC) | `Cc1nc(N)[nH]c(=O)c1CCO` | f=2.0 | 6.0 mmol | main:Table 1 (PU-HM3-HP7) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 14.0 mmol | main:Table 1 (PU-HM3-HP7) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `PU-HM2-HP8`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM2-HP8) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM2-HP8) |
| `dynamic_linker` | `custom:HMIC` | 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC) | `Cc1nc(N)[nH]c(=O)c1CCO` | f=2.0 | 4.0 mmol | main:Table 1 (PU-HM2-HP8) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 16.0 mmol | main:Table 1 (PU-HM2-HP8) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `PU-HM1-HP9`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM1-HP9) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM1-HP9) |
| `dynamic_linker` | `custom:HMIC` | 5-(2-hydroxyethyl)-6-methyl-2-aminouracil (HMIC) | `Cc1nc(N)[nH]c(=O)c1CCO` | f=2.0 | 2.0 mmol | main:Table 1 (PU-HM1-HP9) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 18.0 mmol | main:Table 1 (PU-HM1-HP9) |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `PU-HM0-HP10`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `HMDI` | 4,4'-dicyclohexylmethane diisocyanate (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 40.0 mmol | main:Table 1 (PU-HM0-HP10) |
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = ~1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 20.0 mmol | main:Table 1 (PU-HM0-HP10) |
| `dynamic_linker` | `custom:GL` | 3-(2-((2,3-dihydroxypropyl)thio)ethoxy)propyl 3-(3-(tert-butyl)-4-hydroxy-5-methylphenyl)propanoate (GL) | `Cc1cc(CCC(=O)OCCCOCCSCC(O)CO)cc(C(C)(C)C)c1O` | f=2.0 | 20.0 mmol | main:Table 1 (PU-HM0-HP10) |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `youngs_modulus_MPa` | 0.283 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 1.383 MPa (@100 mm/min) | main:Results and discussion (Fig 2) |
| `pristine` | `none_pristine` | — | — | 0 | `elongation_at_break_pct` | 1536.246 % (@100 mm/min) | main:Results and discussion (Fig 2) |
| `heal_25C_6h_c1` | `room_temperature` | 25.0 | 6.0 | 1 | `healing_eff_stress_pct` | 100.0 % | main:Results and discussion (Fig 4) |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
