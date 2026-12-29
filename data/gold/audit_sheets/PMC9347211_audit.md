# Audit Sign-Off Sheet — `PMC9347211`

## 1. Bibliographic & Benchmark Scope Metadata
- **Title:** A stretchable and healable elastomer with shape memory capability based on multiple hydrogen bonds
- **DOI:** `10.1039/d2ra03250c` | **Journal:** RSC Advances (2022) | **License:** `CC BY 3.0`
- **Evidence Tier:** `L2_cross_si` | **Has SI:** `True` | **Paper-Level OOD Trap:** `False`
- **Annotation Density:** **3** formulations · **2** treatment branches · **6** protocol-disambiguated measurements
- **Deterministic Verifier Status:** PASS (0 hard errors) · 0 warning(s) · Hard Pass Rate = `100.0%`

### Annotator Notes
> 3-sample silk-inspired multi-H-bond HM-PU series. Exact mmol feed verified for HM-PU1 (2.0 : 6.7 : 4.7, r=1.000); SI PDF (RA-012-D2RA03250C-s001.pdf, Tables S1 & S3) holds remaining molar ratios and mechanical metrics.

## 2. Deterministic Verifier Findings
- None (0 errors, 0 warnings).

## 3. Extracted Formulations & Provenance
### Sample `HM-PU1`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `1.0` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | 2.0 mmol | main:Experimental - Synthesis of HM-PUs |
| `isocyanate` | `HMDI` | 4,4'-methylenebis(cyclohexyl isocyanate) (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | 6.7 mmol | main:Experimental - Synthesis of HM-PUs |
| `chain_extender` | `IPDA` | isophorone diamine (IPDA) | `CC1(C)CC(N)CC(C)(CN)C1` | f=2.0 | 4.7 mmol | main:Experimental - Synthesis of HM-PUs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `pristine` | `none_pristine` | — | — | 0 | `tensile_strength_MPa` | 39.7 MPa (@100 mm/min) | main:Results - Self-healing and mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `toughness_MJ_m3` | 111.65 MJ/m^3 (@100 mm/min) | main:Results - Self-healing and mechanical properties |
| `pristine` | `none_pristine` | — | — | 0 | `Tg_DSC_C` | -56.4 C | main:Results - Molecular design and general characterization |
| `pristine` | `none_pristine` | — | — | 0 | `Td_5pct_C` | 273.0 C | main:Results - Molecular design and general characterization |

### Sample `HM-PU2`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Experimental - Synthesis of HM-PUs |
| `isocyanate` | `HMDI` | 4,4'-methylenebis(cyclohexyl isocyanate) (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Experimental - Synthesis of HM-PUs |
| `chain_extender` | `IPDA` | isophorone diamine (IPDA) | `CC1(C)CC(N)CC(C)(CN)C1` | f=2.0 | — | main:Experimental - Synthesis of HM-PUs |

**Branches & Measurements:**
- *No mechanical/thermal branches recorded for this sample.*

### Sample `HM-PU3`
- **Scope:** `neat_dynamic_polymer` | **Dynamic Bonds:** `hydrogen_bond` | **Reported r(NCO/OH):** `None` | **Waterborne:** `False` | **Crosslinked:** `False`

**Components:**
| Role | Canonical ID | Raw Name | Structure (SMILES / PSMILES) | Mn / fn | Feed | Provenance |
|---|---|---|---|---|---|---|
| `oligomer_soft_segment` | `PTMG` | PTMEG (Mn = 1000 g mol-1) | `[*]CCCCO[*]` | Mn=1000.0, f=2.0 | — | main:Experimental - Synthesis of HM-PUs |
| `isocyanate` | `HMDI` | 4,4'-methylenebis(cyclohexyl isocyanate) (HMDI) | `O=C=NC1CCC(CC2CCC(N=C=O)CC2)CC1` | f=2.0 | — | main:Experimental - Synthesis of HM-PUs |
| `chain_extender` | `IPDA` | isophorone diamine (IPDA) | `CC1(C)CC(N)CC(C)(CN)C1` | f=2.0 | — | main:Experimental - Synthesis of HM-PUs |

**Branches & Measurements:**
| Branch | Stimulus | T (°C) | t (h) | Cycle | Measurement | Value | Provenance |
|---|---|---|---|---|---|---|---|
| `heal_50C_10h_c1` | `thermal` | 50.0 | 10.0 | 1 | `healing_eff_stress_pct` | 80.0 % | main:Results - Self-healing and mechanical properties |
| `heal_50C_10h_c1` | `thermal` | 50.0 | 10.0 | 1 | `healing_eff_strain_pct` | 90.0 % | main:Results - Self-healing and mechanical properties |

## 4. Human Domain-Expert Sign-Off Checklist
- [ ] Verified all synthesized formulations in main text & tables are exhaustively captured.
- [ ] Verified custom monomer SMILES & oligomer Mn against primary Schemes/Experimental.
- [ ] Verified SI tables/figures (if `has_si=True`) are reconciled or explicitly noted.
- [ ] Verified OOD filled composites / controls / review traps carry accurate `material_scope`.
- [ ] **Audit Status:** `PILOT_DRAFT_VERIFIED_BY_AGENT` -> update to `HUMAN_SIGNED_OFF` after review.
