# Audit Sign-Off Sheet — `PMC9042070`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** Preparation and characterization of self-healing furan-terminated polybutadiene (FTPB) based on Diels-Alder reaction
- **DOI:** `10.1039/d1ra04732a` | **Journal:** RSC Advances (2021) | **License:** `CC BY-NC 3.0`
- **Evidence Tier:** `L1_text_table` | **Has SI:** `False` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **4** formulations · **8** treatment branches · **16** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> Table 1 reports R=1.5 original=9 MPa, healed=7.8 MPa, eta=86.78% (exact 7.8/9=86.67%, within rounding). Elongation at break appears only as stress-strain curves in Fig 4-5 without tabulated numbers, so intentionally omitted rather than digitized.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `FTPB-DA1.5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `diels_alder` | **Reported r(NCO/OH):** `1.5` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | — | main:Section 2.1 |
| `oligomer_soft_segment` | `HTPB` | HTPB (50.8 mg KOH/g, fn ~ 2.3) | `[*]CC=CC[*]` | Mn=2540.0, f=2.3 | — | main:Section 2.1 |
| `dynamic_linker` | `FAm` | furfuryl amine (FAm) | `NCc1ccco1` | f=1.0 | — | main:Section 2.1 |
| `dynamic_linker` | `BMI` | 1,1'-(methylenedi-1,4-phenylene) bismaleimide (BMI) | `O=C1C=CC(=O)N1c1ccc(Cc2ccc(N3C(=O)C=CC3=O)cc2)cc1` | f=2.0 | — | main:Section 2.1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 9.0 MPa (@100 mm/min) | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -65.5 C | main:Table 2 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `tensile_strength_MPa` | 7.8 MPa (@100 mm/min) | main:Table 1 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `healing_eff_stress_pct` | 86.78 % | main:Table 1 |

### Sample `FTPB-DA2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `diels_alder` | **Reported r(NCO/OH):** `2.0` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | 2.0 g | main:Section 2.2-2.3 |
| `oligomer_soft_segment` | `HTPB` | HTPB (50.8 mg KOH/g, fn ~ 2.3) | `[*]CC=CC[*]` | Mn=2540.0, f=2.3 | 12.0 g | main:Section 2.2-2.3 |
| `dynamic_linker` | `FAm` | furfuryl amine (FAm) | `NCc1ccco1` | f=1.0 | 0.874 g | main:Section 2.2-2.3 |
| `dynamic_linker` | `BMI` | 1,1'-(methylenedi-1,4-phenylene) bismaleimide (BMI) | `O=C1C=CC(=O)N1c1ccc(Cc2ccc(N3C(=O)C=CC3=O)cc2)cc1` | f=2.0 | 1.612 g | main:Section 2.2-2.3 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 14.35 MPa (@100 mm/min) | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -61.8 C | main:Table 2 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `tensile_strength_MPa` | 13.25 MPa (@100 mm/min) | main:Table 1 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `healing_eff_stress_pct` | 92.33 % | main:Table 1 |

### Sample `FTPB-DA2.5`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `diels_alder` | **Reported r(NCO/OH):** `2.5` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | — | main:Section 2.1 |
| `oligomer_soft_segment` | `HTPB` | HTPB (50.8 mg KOH/g, fn ~ 2.3) | `[*]CC=CC[*]` | Mn=2540.0, f=2.3 | — | main:Section 2.1 |
| `dynamic_linker` | `FAm` | furfuryl amine (FAm) | `NCc1ccco1` | f=1.0 | — | main:Section 2.1 |
| `dynamic_linker` | `BMI` | 1,1'-(methylenedi-1,4-phenylene) bismaleimide (BMI) | `O=C1C=CC(=O)N1c1ccc(Cc2ccc(N3C(=O)C=CC3=O)cc2)cc1` | f=2.0 | — | main:Section 2.1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 13.82 MPa (@100 mm/min) | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -56.3 C | main:Table 2 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `tensile_strength_MPa` | 11.97 MPa (@100 mm/min) | main:Table 1 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `healing_eff_stress_pct` | 86.61 % | main:Table 1 |

### Sample `FTPB-DA3`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `diels_alder` | **Reported r(NCO/OH):** `3.0` | **Waterborne:** `False` | **Crosslinked:** `True`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `isocyanate` | `IPDI` | IPDI | `CC1(C)CC(N=C=O)CC(C)(CN=C=O)C1` | f=2.0 | — | main:Section 2.1 |
| `oligomer_soft_segment` | `HTPB` | HTPB (50.8 mg KOH/g, fn ~ 2.3) | `[*]CC=CC[*]` | Mn=2540.0, f=2.3 | — | main:Section 2.1 |
| `dynamic_linker` | `FAm` | furfuryl amine (FAm) | `NCc1ccco1` | f=1.0 | — | main:Section 2.1 |
| `dynamic_linker` | `BMI` | 1,1'-(methylenedi-1,4-phenylene) bismaleimide (BMI) | `O=C1C=CC(=O)N1c1ccc(Cc2ccc(N3C(=O)C=CC3=O)cc2)cc1` | f=2.0 | — | main:Section 2.1 |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 13.51 MPa (@100 mm/min) | main:Table 1 |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DMA_C` | -56.3 C | main:Table 2 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `tensile_strength_MPa` | 8.59 MPa (@100 mm/min) | main:Table 1 |
| `heal_120C_20min_then_60C_24h_c1` | `thermal` | 120.0 | 24.33 | 1 | `healing_eff_stress_pct` | 63.58 % | main:Table 1 |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
