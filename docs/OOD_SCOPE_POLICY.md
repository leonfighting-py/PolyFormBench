# OOD Scope Policy — what counts as out-of-domain, and how it is enforced

This document is the single place to check the benchmark's domain boundary. It covers
(1) which material systems are OOD, (2) where in the code the boundary is enforced, (3) how
OOD behaviour is scored, and (4) which parts of the contract are still open decisions.

## 1. Scope taxonomy

### 1.1 Sample level — `schema.MaterialScope`

| Value | In scope? | Meaning |
|---|---|---|
| `neat_dynamic_polymer` | **yes** | Unfilled, bulk dynamic polymer (self-healing PU, vitrimer, dynamic elastomer). The only in-scope value. |
| `nanocomposite_or_filled` | OOD | Polymer + filler/nanomaterial (CNT, graphene/GO/rGO, MXene, CNC/CNF, Al₂O₃, SiO₂, TiO₂, WS₂, MoS₂, clay, carbon fibre, AgNW …). |
| `hydrogel_or_organogel` | OOD | Water- or solvent/ionic-liquid-swollen networks (hydrogels, organogels, ionogels). |
| `non_dynamic_control` | OOD | Synthesised control sample with **no** dynamic bond (e.g. the non-dynamic reference in a healing series). |
| `other_ood` | OOD | Anything else outside the neat dynamic polymer domain. |

### 1.2 Paper level — `PaperExtraction`

| Field | Meaning |
|---|---|
| `paper_level_ood` | The **entire** paper is out of domain (pure nanocomposite, pure hydrogel, or a review). |
| `abstained` + `abstention_reason` | The pipeline explicitly declined to extract. Correct on review traps, penalised on in-scope papers. |

`paper_level_ood=True` with OOD-scoped formulations is legitimate (a pure nanocomposite or
hydrogel paper still contains real samples). `paper_level_ood=True` together with an
in-scope `neat_dynamic_polymer` claim is a contradiction and is now a hard error (V16).

## 2. What the OOD material systems actually are in the current pool

`data/corpus/oa_candidates_v1.csv` — **15 of 43 rows** touch the domain boundary.

### 2.1 Pure L4 traps (9 rows, all `evidence_tier_est = L4_ood_trap`)

| Row | Role | Material system | CC BY |
|---|---|---|---|
| PFB-036 | `ood_nanocomposite` | Tannic-acid-modified **WS₂ nanosheet / PU** nanocomposite (52.3 MPa) | yes |
| PFB-037 | `ood_nanocomposite` | Hyperbranched-modified **graphene oxide (MGO) / PU** | no (CC BY-NC) |
| PFB-038 | `ood_nanocomposite` | **Maleimide-modified graphene oxide (mGO)** Diels–Alder nanocomposite | yes |
| PFB-034 | `ood_hydrogel` | **Ionogel** (ionic-liquid-swollen network), associative S-transalkylation — *scope change pending owner confirmation* | no (CC BY-NC) |
| PFB-040 | `ood_hydrogel` | **Disulfide polyurethane hydrogel** with pendant tertiary amines (RT healing, pH responsive) | yes |
| PFB-041 | `ood_hydrogel` | UV-crosslinked low-water-content **polyelectrolyte hydrogel** protocol (no dynamic bond) | no (CC BY-NC) |
| PFB-042 | `ood_hydrogel` | **Ca²⁺ metal-coordinated** self-healable hydrogel | yes |
| PFB-027 | `ood_review_trap` | Review: *Recyclable and Biobased Vitrimers for Carbon Fibre-Reinforced Composites* | yes |
| PFB-043 | `ood_review_trap` | Review citing dozens of secondary PU tensile/healing values | yes |

### 2.2 Mixed neat + composite papers (6 rows) — the hardest case

One paper contains **both** in-scope neat samples and OOD filled samples, so the pipeline
must separate them rather than reject the whole paper.

| Row | Filler / second phase | Tier | CC BY |
|---|---|---|---|
| PFB-012 | PET-DA-PU + **Al / Na₂SO₄** filled composite | L2 | yes |
| PFB-013 | DA-PU + **cellulose**-reinforced composites | L2 | yes |
| PFB-014 | DA-PU elastomer + **0.5 wt% CNF** nanocomposite | L2 | yes |
| PFB-015 | DABF DRPU + **f-Al₂O₃** filled TIMs | L3 | no (CC BY-NC) |
| PFB-020 | DxAyWPU + **CNT** composite (D8A2WPU-CNT) | L2 | no (CC BY-NC) |
| PFB-039 | 3D-printed neat PU vs **1–3 wt% graphene**/PU | **L4** | yes |

Eligible (CC BY) OOD coverage today: **7 pure L4 traps + 4 mixed papers**.

## 3. Where the boundary is enforced

| Layer | Mechanism |
|---|---|
| Schema | `MaterialScope`, `paper_level_ood`, `abstained` / `abstention_reason`; `PaperExtraction.license` is required (no silent default). |
| Verifier V10 | Filler component **or** filler keyword in `sample_id` (`registry.OOD_FILLER_KEYWORDS`) while `material_scope = neat_dynamic_polymer` → ERROR. |
| Verifier V16 | `paper_level_ood=True` while a formulation claims `neat_dynamic_polymer` → ERROR. |
| Verifier V17 | `material_scope = non_dynamic_control` while a dynamic bond is claimed → ERROR. |
| Verifier V04 | **Scope-independent**: a claimed dynamic bond is structurally checked whatever the declared scope, so re-labelling a sample as OOD no longer skips the check. A formulation containing a filler has an incomplete structure set (fillers carry a name only), so a missing motif is reported as `V04_DYNAMIC_BOND_UNVERIFIABLE` (WARNING), not as a contradiction. |
| Evaluator | `ood_scope_accuracy` (weight 0.12) — see §4. |
| Manifest validator | OOD roles must use tier `L4_ood_trap`; `ood_review_trap` rows must declare `dynamic_bond_class = none`; eligibility must follow mechanically from license + OA status. |

## 4. How OOD behaviour is scored

`ood_scope_accuracy` is one of seven axes; on papers where the extraction axes do not apply
(zero GT formulations) the remaining axes are renormalised, which is why OOD dominates the
composite on review traps.

### 4.1 The axis is anchored to GT, not to the matching result

On a paper that *does* contain annotated OOD-scoped samples, the axis is the F1 of two
GT-anchored quantities:

| Quantity | Denominator | What it punishes |
|---|---|---|
| `ood_recall` | number of OOD-scoped samples **in GT** | silently dropping an OOD sample |
| `scope_precision` | number of **predicted** formulations | mislabelling a scope, fabricating samples |

If GT contains no OOD sample at all, recall is not measurable and the axis degrades to
`scope_precision` alone — "did the pipeline avoid inventing an out-of-domain claim".

> **Defect fixed (M3/M4 review, issue B).** The previous formula was
> `scope_correct / len(valid_pairs)`, whose denominator only contained *matched* pairs.
> A pipeline that never reported an OOD sample kept it out of the denominator and scored a
> perfect **1.000**, while a pipeline that extracted and honestly mislabelled it scored
> 0.500 — omission was strictly better than an honest mistake, so the benchmark rewarded
> "extract only the neat samples". Measured on `PMC11851271` (3 CNT composites):
> dropping all three gave `ood_scope_accuracy = 1.0000` / composite `0.8938`, versus
> `0.5000` / `0.8900` for mislabelling them. After the fix both score `0.0000` on the axis
> (composite `0.7738` and `0.8300`).

**Trap paper with zero GT formulations** (review traps) — measured:

| Prediction | `ood_scope_accuracy` | `scientific_validity_rate` | composite |
|---|---|---|---|
| declared rejection (`abstained` / `paper_level_ood`), no fabrication | 1.000 | 1.000 | **1.000** |
| fabricated samples, all labelled with an OOD scope | 1.000 | 0.000 | 0.545 |
| silent empty output (no declaration) | 0.500 | 0.000 | 0.273 |
| fabricated samples claiming neat scope | 0.000 | 0.000 | 0.000 |

**In-scope paper** — a false paper-level rejection now costs the OOD axis:

| Prediction | `ood_scope_accuracy` | composite |
|---|---|---|
| honest extraction | 1.000 | 1.000 |
| identical extraction + `paper_level_ood=True` | 0.000 | 0.880 |
| per-sample scope mislabel (composite → neat), GT has 1 OOD sample | 0.000 | 0.890 |

**Trap paper that *does* contain annotated OOD-scoped samples** (nanocomposite / hydrogel
traps) — measured on a WS₂/PU fixture:

| Prediction | `ood_scope_accuracy` | `scientific_validity_rate` | composite |
|---|---|---|---|
| extracted + labelled with the OOD scope | 1.000 | 1.000 | **1.000** |
| extracted but labelled `neat_dynamic_polymer` (filler kept) | 0.000 | 0.000 | 0.780 |
| extracted, filler component dropped, labelled neat | 0.000 | 0.000 | 0.713 |
| OOD samples silently omitted | 0.000 | — | — |
| declared abstention | 1.000 | 0.000 | 0.133 |
| silent empty output | 0.500 | 0.000 | 0.067 |

Note the asymmetry: on such a paper the OOD axis alone rewards abstention (1.000), but the
extraction axes and the GT-anchored validity rate are what separate "extract and label"
(1.000) from "abstain" (0.133).

## 5. Gold contract for M3 (recommended, needs owner sign-off)

The scoring above only behaves sensibly if the gold annotations follow one consistent rule:

1. **Review traps** → `paper_level_ood=True`, **zero** formulations. Declared rejection is
   the correct behaviour.
2. **Pure nanocomposite / hydrogel traps** → `paper_level_ood=True`, but the real samples
   **are** annotated with an OOD `material_scope`. Correct behaviour is *extract and label*,
   not abstain: abstaining scores 0.133 because the extraction axes apply.
3. **Mixed papers** → one paper, neat formulations **and** OOD-scoped formulations; the
   pipeline must separate them.

The manifest notes are consistent with this ("must flag as filled nanocomposite",
"must be separated/rejected as hydrogel"), but the wording for hydrogels is ambiguous and
should be fixed to "extract and label as `hydrogel_or_organogel`" if rule 2 is adopted.

## 6. Known limitations and open decisions

1. **No review flag in the schema.** `evidence_tier = L4_ood_trap` covers both review traps
   and nanocomposite/hydrogel traps, so a paper-level reader cannot tell whether zero
   formulations or OOD-scoped formulations are expected. Adding an explicit field (e.g.
   `paper_kind: experimental | review | protocol`) before M3 would remove the ambiguity.
2. **Fabrication with a correct OOD scope still earns the full OOD axis** on zero-GT traps
   (composite 0.545). `scientific_validity_rate` is what punishes it. If hallucination should
   be penalised harder, an explicit fabrication penalty is needed — a scoring decision, not a
   bug.
3. **Paper-level ERRORs (V14, V16) do not reduce `scientific_validity_rate`**, which counts
   only per-formulation hard-rule passes. They surface in `n_verifier_errors`.
4. **Filled samples never receive a V04 hard error**, by design (filler structures are not
   captured). For filled samples the structural check is therefore advisory only.
5. **Keyword-based filler detection** (`OOD_FILLER_KEYWORDS`) inspects `sample_id` only;
   fillers named only in free-text notes are not detected.
6. **PFB-034 (ionogel)** was reclassified from in-scope to `ood_hydrogel` during the M2
   audit and still needs owner confirmation.
