"""Deterministic neuro-symbolic chemistry & physics verifier for PolyFormBench.

Checks extracted PaperExtraction / FormulationRecord objects against explicit
chemical, stoichiometric, thermodynamic, and scope-boundary invariants.

Rule inventory (every rule id below is asserted by at least one test in
``tests/test_core.py``):

======  ========  ==========================================================
Rule    Severity  Check
======  ========  ==========================================================
V00     ERROR     RDKit backend unavailable while structures are declared
V01     ERROR     SMILES not parseable by RDKit
V02     ERROR     Disconnected fragment / unpaired radical in SMILES
V03     ERROR     Oligomer misrepresented as small-molecule monomer
V03     WARNING   Name is ambiguous between monomer and oligomer
V04     ERROR     Claimed dynamic bond contradicted by supplied structures
V04     WARNING   Claimed dynamic bond could not be structurally verified
V05     ERROR     Mass / molar percent conservation violated
V06     ERROR     Isocyanate index implausible or inconsistent with reported r
V07     ERROR     Healed tensile strength exceeds pristine by >10%
V08     ERROR     Reported healing efficiency inconsistent with sh/s0 or eh/e0
V09     ERROR     Measurement outside physical bounds
V09     WARNING   Oligomer Mn outside typical range
V10     ERROR     Filler/nanomaterial present while scope claims neat polymer
V11     WARNING   Protocol-ambiguous measurement kind (Tg / healing basis)
V12     WARNING   Missing provenance anchor
V13     ERROR     Duplicate branch_id inside one formulation
V14     ERROR     Duplicate sample_id inside one paper
V15     WARNING   Paper marked abstained yet still reports formulations
V16     ERROR     Paper flagged paper_level_ood yet a sample claims neat scope
V17     ERROR     Sample scoped non_dynamic_control yet claims a dynamic bond
======  ========  ==========================================================

Scope note: V04 is **scope-independent** — a claimed dynamic bond is checked against the
supplied structures whatever ``material_scope`` says, so re-labelling a sample as OOD can
no longer be used to skip the structural check. Because fillers are captured as a free-text
name only, any formulation containing a filler component has an incomplete structure set,
and a missing motif is then reported as ``V04_DYNAMIC_BOND_UNVERIFIABLE`` (WARNING) rather
than as a contradiction.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

from .registry import (
    HAS_RDKIT,
    OOD_FILLER_KEYWORDS,
    UNVERIFIABLE_DYNAMIC_BONDS,
    PolymerRegistry,
    verify_dynamic_bond,
)
from .schema import (
    ComponentRole,
    DynamicBondType,
    FeedUnit,
    FormulationRecord,
    MaterialScope,
    MeasurementKind,
    PaperExtraction,
    StimulusType,
)

if HAS_RDKIT:
    from rdkit import Chem


class Severity(str, Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"


@dataclass(frozen=True)
class VerificationIssue:
    rule_id: str
    severity: Severity
    path: str
    message: str


@dataclass
class VerificationReport:
    paper_id: str
    issues: List[VerificationIssue] = field(default_factory=list)
    total_formulations: int = 0
    formulations_passing_hard_rules: int = 0

    @property
    def errors(self) -> List[VerificationIssue]:
        return [i for i in self.issues if i.severity == Severity.ERROR]

    @property
    def warnings(self) -> List[VerificationIssue]:
        return [i for i in self.issues if i.severity == Severity.WARNING]

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0

    @property
    def hard_pass_rate(self) -> float:
        if self.total_formulations == 0:
            return 1.0
        return self.formulations_passing_hard_rules / self.total_formulations


# Physical sanity intervals for core polymer measurements
PHYSICAL_BOUNDS: Dict[MeasurementKind, tuple[float, float]] = {
    MeasurementKind.TENSILE_STRENGTH_MPA: (0.001, 500.0),
    MeasurementKind.ELONGATION_AT_BREAK_PCT: (0.1, 10000.0),
    MeasurementKind.YOUNGS_MODULUS_MPA: (0.001, 20000.0),
    MeasurementKind.TOUGHNESS_MJ_M3: (0.001, 1000.0),
    MeasurementKind.TG_DSC_C: (-150.0, 300.0),
    MeasurementKind.TG_DMA_C: (-150.0, 300.0),
    MeasurementKind.TG_UNSPECIFIED_C: (-150.0, 300.0),
    MeasurementKind.TD_5PCT_C: (80.0, 700.0),
    MeasurementKind.HEALING_EFF_STRESS_PCT: (0.0, 120.0),
    MeasurementKind.HEALING_EFF_STRAIN_PCT: (0.0, 120.0),
    MeasurementKind.HEALING_EFF_TOUGHNESS_PCT: (0.0, 120.0),
    MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT: (0.0, 120.0),
    MeasurementKind.GEL_CONTENT_PCT: (0.0, 100.5),
    MeasurementKind.ACTIVATION_ENERGY_KJ_MOL: (5.0, 300.0),
}


def _has_filler_keyword(text: str) -> Optional[str]:
    low = text.lower()
    for kw in OOD_FILLER_KEYWORDS:
        if re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", low):
            return kw
    return None


#: Roles excluded from the stoichiometric / conservation arithmetic.
_AUX_ROLES = (ComponentRole.CATALYST, ComponentRole.SOLVENT, ComponentRole.FILLER_OR_NANOMATERIAL)

#: Units that allow an isocyanate index r = n(NCO)/n(OH+NH2) to be computed.
_MOLAR_UNITS = (FeedUnit.MMOL, FeedUnit.MOL_RATIO, FeedUnit.MOL_PERCENT)


def stoichiometry_coverage(form: FormulationRecord) -> Dict[str, object]:
    """Report whether V05 / V06 can actually run on this formulation, and why not.

    Added for M3/M4 review issue D. V05 (fraction conservation) and V06 (isocyanate index)
    only fire when every reactive component shares one comparable unit, so a formulation fed
    in ``mass_g`` — or with missing amounts — is silently skipped. A gold paper can therefore
    report "0 errors" while most of its formulations were never chemically checked, which
    reads as "passed the chemistry audit" when it means "not audited".

    Returns a dict with:

    * ``v05_checkable`` / ``v06_checkable`` — bool
    * ``reason`` — why the checks could not run (empty string when they can)
    * ``reactive_units`` — the distinct units actually present among reactive components
    """
    non_aux = [
        c for c in form.components
        if c.role not in _AUX_ROLES and c.amount is not None and c.unit is not None
    ]
    units = sorted({c.unit.value for c in non_aux if c.unit is not None})

    if not form.components:
        return {
            "v05_checkable": False,
            "v06_checkable": False,
            "reason": "no components recorded",
            "reactive_units": [],
        }
    if not non_aux:
        return {
            "v05_checkable": False,
            "v06_checkable": False,
            "reason": "no reactive component carries both an amount and a unit",
            "reactive_units": units,
        }

    pct_units = {FeedUnit.WT_PERCENT, FeedUnit.MOL_PERCENT}
    v05 = (
        len([c for c in non_aux if c.unit in pct_units]) >= 2
        and len([c for c in non_aux if c.unit in pct_units]) == len(non_aux)
    )
    molar_items = [c for c in non_aux if c.unit in _MOLAR_UNITS]
    v06 = bool(molar_items) and len(molar_items) == len(non_aux) and len({c.unit for c in molar_items}) == 1

    if v05 or v06:
        reason = ""
    elif len(units) > 1:
        reason = f"reactive components mix incompatible units ({', '.join(units)})"
    else:
        reason = (
            f"reactive components are fed in {units[0]}, which cannot yield an isocyanate "
            "index without Mn and purity data"
        )

    return {
        "v05_checkable": v05,
        "v06_checkable": v06,
        "reason": reason,
        "reactive_units": units,
    }


def verify_formulation(
    form: FormulationRecord,
    registry: Optional[PolymerRegistry] = None,
    prefix: str = "",
) -> List[VerificationIssue]:
    """Run all deterministic chemical, stoichiometric, physical, and scope checks on one formulation."""
    reg = registry or PolymerRegistry()
    issues: List[VerificationIssue] = []
    base = prefix or f"formulations[{form.sample_id}]"

    valid_smiles: List[str] = []
    has_filler_component = False
    # Number of components whose structure could not be established (neither declared nor
    # registry-resolvable). While > 0, a missing motif is not proof of contradiction.
    unknown_structure = 0

    # --- 0. Chemistry backend availability (V00) ---
    # Without RDKit every structural rule below would silently pass. Fail loudly instead.
    declares_structure = any(
        (c.monomer is not None and c.monomer.smiles)
        or (c.oligomer is not None and c.oligomer.repeat_unit_psmiles)
        for c in form.components
    )
    if declares_structure and not HAS_RDKIT:
        issues.append(
            VerificationIssue(
                rule_id="V00_RDKIT_UNAVAILABLE",
                severity=Severity.ERROR,
                path=base,
                message=(
                    "Formulation declares SMILES/PSMILES but RDKit is not installed, so V01/V02/V04 "
                    "cannot run. Install the chemistry backend (`pip install -e '.[chem]'`)."
                ),
            )
        )

    # --- 1. Component & Chemical Structure Checks (V01, V02, V03, V10) ---
    for idx, comp in enumerate(form.components):
        cpath = f"{base}.components[{idx}]"
        if comp.role == ComponentRole.FILLER_OR_NANOMATERIAL or comp.filler_name:
            has_filler_component = True
            # Fillers are captured as a free-text name only (no SMILES field), so their
            # structure is unknown. A motif that is absent from the *known* structures is
            # therefore not proof of contradiction — and for filled samples the filler is
            # frequently the very species carrying the dynamic group (e.g. maleimide-modified
            # graphene oxide in a Diels-Alder nanocomposite).
            unknown_structure += 1
            continue

        if comp.monomer is not None:
            mon = comp.monomer
            # V03: Check oligomer misclassified as small-molecule monomer
            names = (mon.raw_name_in_paper, mon.canonical_id)
            if any(reg.looks_like_oligomer_name(n) for n in names):
                if any(reg.is_ambiguous_name(n) for n in names):
                    # e.g. 'PBA' = phenylboronic acid (monomer) vs poly(butylene adipate) (oligomer)
                    issues.append(
                        VerificationIssue(
                            rule_id="V03_AMBIGUOUS_NAME",
                            severity=Severity.WARNING,
                            path=cpath,
                            message=(
                                f"Name '{mon.raw_name_in_paper}' resolves to both a monomer and an oligomer "
                                "in the registry. Disambiguate via canonical_id (e.g. 'PBA_acid' vs 'PBA') "
                                "or provide a SMILES / repeat-unit PSMILES."
                            ),
                        )
                    )
                # Avoid false alarm if canonical_id explicitly disambiguated (e.g., PBA_acid)
                elif reg.resolve_monomer(mon.canonical_id) is None:
                    issues.append(
                        VerificationIssue(
                            rule_id="V03_OLIGOMER_AS_MONOMER",
                            severity=Severity.ERROR,
                            path=cpath,
                            message=(
                                f"Component '{mon.raw_name_in_paper}' looks like an oligomeric soft segment "
                                "and should be represented as OligomerSpec (repeat unit + Mn), not MonomerSpec."
                            ),
                        )
                    )

            if mon.smiles:
                if HAS_RDKIT:
                    mol = Chem.MolFromSmiles(mon.smiles)
                    if mol is None:
                        issues.append(
                            VerificationIssue(
                                rule_id="V01_RDKIT_SMILES_INVALID",
                                severity=Severity.ERROR,
                                path=f"{cpath}.monomer.smiles",
                                message=f"Invalid SMILES for '{mon.raw_name_in_paper}': {mon.smiles}",
                            )
                        )
                        unknown_structure += 1
                    else:
                        valid_smiles.append(mon.smiles)
                        # V02: Disconnected fragment or unphysical radical check
                        if "." in mon.smiles:
                            issues.append(
                                VerificationIssue(
                                    rule_id="V02_SMILES_DISCONNECTED_FRAGMENT",
                                    severity=Severity.ERROR,
                                    path=f"{cpath}.monomer.smiles",
                                    message=(
                                        f"Disconnected SMILES fragment detected for '{mon.raw_name_in_paper}': "
                                        f"{mon.smiles} (common OCR/manual corruption)."
                                    ),
                                )
                            )
                        rad_atoms = [a.GetSymbol() for a in mol.GetAtoms() if a.GetNumRadicalElectrons() > 0]
                        if rad_atoms:
                            issues.append(
                                VerificationIssue(
                                    rule_id="V02_SMILES_RADICAL",
                                    severity=Severity.ERROR,
                                    path=f"{cpath}.monomer.smiles",
                                    message=(
                                        f"Unpaired radical atoms {rad_atoms} detected in SMILES for "
                                        f"'{mon.raw_name_in_paper}': {mon.smiles}"
                                    ),
                                )
                            )
            else:
                # No SMILES supplied: fall back to the audited registry structure when the name
                # resolves, otherwise the structure of this component is unknown.
                reg_m = reg.resolve_monomer(mon.canonical_id) or reg.resolve_monomer(mon.raw_name_in_paper)
                if reg_m is not None:
                    valid_smiles.append(reg_m.smiles)
                else:
                    unknown_structure += 1

            if mon.is_custom_synthesized and mon.provenance is None:
                issues.append(
                    VerificationIssue(
                        rule_id="V12_MISSING_PROVENANCE",
                        severity=Severity.WARNING,
                        path=cpath,
                        message=f"Custom-synthesized monomer '{mon.raw_name_in_paper}' lacks provenance anchor.",
                    )
                )

        if comp.oligomer is not None:
            oli = comp.oligomer
            reg_oli = reg.resolve_oligomer(oli.canonical_id) or reg.resolve_oligomer(oli.raw_name_in_paper)
            # Oligomer repeat units participate in V04 structural checks (e.g. PDMS -> siloxane,
            # PEG/PTMG -> ether). Fall back to the audited registry repeat unit when the pipeline
            # only reports a name.
            psmiles = oli.repeat_unit_psmiles or (reg_oli.repeat_unit_psmiles if reg_oli else None)
            if psmiles:
                valid_smiles.append(psmiles)
            else:
                unknown_structure += 1
            if oli.mn_g_mol is not None and reg_oli is not None:
                if not (reg_oli.typical_mn_min * 0.2 <= oli.mn_g_mol <= reg_oli.typical_mn_max * 5.0):
                    issues.append(
                        VerificationIssue(
                            rule_id="V09_OLIGOMER_MN_OUT_OF_RANGE",
                            severity=Severity.WARNING,
                            path=f"{cpath}.oligomer.mn_g_mol",
                            message=(
                                f"Unusual Mn={oli.mn_g_mol} g/mol for oligomer '{oli.canonical_id}' "
                                f"(typical {reg_oli.typical_mn_min}-{reg_oli.typical_mn_max})."
                            ),
                        )
                    )

    # --- 2. Scope vs Filler Consistency Check (V10) ---
    id_filler_hit = _has_filler_keyword(form.sample_id)
    if (has_filler_component or id_filler_hit) and form.material_scope == MaterialScope.NEAT_DYNAMIC_POLYMER:
        reason = "contains a filler/nanomaterial component" if has_filler_component else f"sample_id mentions '{id_filler_hit}'"
        issues.append(
            VerificationIssue(
                rule_id="V10_SCOPE_FILLER_CONFLICT",
                severity=Severity.ERROR,
                path=f"{base}.material_scope",
                message=(
                    f"Sample '{form.sample_id}' {reason}, but material_scope is marked "
                    f"'{form.material_scope.value}' instead of nanocomposite/hydrogel OOD."
                ),
            )
        )

    # --- 3. Dynamic Bond Structural Verification (V04) ---
    # ERROR when the supplied structures contradict the claim; WARNING when the claim
    # cannot be tested (no structures, or a mechanism without a reliable structural test).
    # Deliberately scope-independent: a structural claim is checkable whatever the declared
    # material_scope, so re-labelling a sample as OOD must not switch the check off.
    if HAS_RDKIT:
        for dbond in form.dynamic_bonds:
            if dbond == DynamicBondType.NONE:
                continue
            verdict = verify_dynamic_bond(dbond, valid_smiles)
            if verdict is False and unknown_structure > 0:
                # Absence of the motif is only a contradiction when every component structure
                # is known; otherwise downgrade to an explicit "unverified" warning.
                issues.append(
                    VerificationIssue(
                        rule_id="V04_DYNAMIC_BOND_UNVERIFIABLE",
                        severity=Severity.WARNING,
                        path=f"{base}.dynamic_bonds",
                        message=(
                            f"Dynamic bond '{dbond.value}' could not be structurally verified: no supporting "
                            f"motif found, but {unknown_structure} component(s) have no known structure, so "
                            "this is not treated as a contradiction."
                        ),
                    )
                )
            elif verdict is False:
                issues.append(
                    VerificationIssue(
                        rule_id="V04_DYNAMIC_BOND_SMARTS_MISMATCH",
                        severity=Severity.ERROR,
                        path=f"{base}.dynamic_bonds",
                        message=(
                            f"Formulation claims dynamic bond '{dbond.value}', but none of the "
                            f"{len(valid_smiles)} supplied monomer SMILES / oligomer repeat units "
                            "match the expected structural motif."
                        ),
                    )
                )
            elif verdict is None:
                if dbond in UNVERIFIABLE_DYNAMIC_BONDS:
                    reason = "no reliable structural test exists for this mechanism"
                elif not valid_smiles:
                    reason = "no parseable monomer SMILES / oligomer repeat unit was supplied"
                else:
                    reason = "no SMARTS policy is defined for this mechanism"
                issues.append(
                    VerificationIssue(
                        rule_id="V04_DYNAMIC_BOND_UNVERIFIABLE",
                        severity=Severity.WARNING,
                        path=f"{base}.dynamic_bonds",
                        message=(
                            f"Dynamic bond '{dbond.value}' could not be structurally verified: {reason}. "
                            "Treat this claim as unverified rather than as correct."
                        ),
                    )
                )

    # --- 3b. Scope vs Claimed Chemistry (V17) ---
    # A non-dynamic control is, by definition, free of dynamic bonds. Claiming one is a
    # self-contradiction that must not be hideable behind the scope label.
    if form.material_scope == MaterialScope.NON_DYNAMIC_CONTROL:
        claimed = [b for b in form.dynamic_bonds if b != DynamicBondType.NONE]
        if claimed:
            issues.append(
                VerificationIssue(
                    rule_id="V17_NON_DYNAMIC_CONTROL_CLAIMS_BOND",
                    severity=Severity.ERROR,
                    path=f"{base}.dynamic_bonds",
                    message=(
                        f"Sample '{form.sample_id}' is scoped 'non_dynamic_control' but claims "
                        f"dynamic bond(s) {[b.value for b in claimed]}. Use "
                        "'neat_dynamic_polymer' (or an OOD scope) if the sample really is dynamic."
                    ),
                )
            )

    # --- 4. Mass / Molar Percent Conservation (V05) ---
    non_aux = [
        c for c in form.components
        if c.role not in (ComponentRole.CATALYST, ComponentRole.SOLVENT, ComponentRole.FILLER_OR_NANOMATERIAL)
        and c.amount is not None and c.unit is not None
    ]
    for pct_unit in (FeedUnit.WT_PERCENT, FeedUnit.MOL_PERCENT):
        pct_items = [c for c in non_aux if c.unit == pct_unit]
        if len(pct_items) >= 2 and len(pct_items) == len(non_aux):
            total = sum(c.amount for c in pct_items if c.amount is not None)
            if not (97.5 <= total <= 102.5):
                issues.append(
                    VerificationIssue(
                        rule_id="V05_FRACTION_CONSERVATION",
                        severity=Severity.ERROR,
                        path=f"{base}.components",
                        message=(
                            f"Component {pct_unit.value} sum is {total:.2f}% (expected 100% +/- 2.5%)."
                        ),
                    )
                )

    # --- 5. Stoichiometric Isocyanate Index r = n(NCO)/n(OH+NH2) Check (V06) ---
    molar_units = {FeedUnit.MMOL, FeedUnit.MOL_RATIO, FeedUnit.MOL_PERCENT}
    molar_items = [c for c in non_aux if c.unit in molar_units]
    if molar_items and len(molar_items) == len(non_aux):
        # All reactive components share the same molar unit
        unit_set = {c.unit for c in molar_items}
        if len(unit_set) == 1:
            nco_eq = 0.0
            oh_eq = 0.0
            for c in molar_items:
                amt = c.amount or 0.0
                if c.monomer is not None:
                    fn = c.monomer.functionality
                    if fn is None:
                        reg_m = reg.resolve_monomer(c.monomer.canonical_id)
                        fn = reg_m.functionality if reg_m else None
                elif c.oligomer is not None:
                    fn = c.oligomer.functionality
                else:
                    fn = None

                if fn is None:
                    continue
                if c.role == ComponentRole.ISOCYANATE:
                    nco_eq += amt * fn
                elif c.role in (
                    ComponentRole.OLIGOMER_SOFT_SEGMENT,
                    ComponentRole.CHAIN_EXTENDER,
                    ComponentRole.DYNAMIC_LINKER,
                    ComponentRole.CROSSLINKER,
                    ComponentRole.HYDROPHILIC_MONOMER,
                ):
                    oh_eq += amt * fn

            if nco_eq > 0 and oh_eq > 0:
                r_calc = nco_eq / oh_eq
                if not (0.3 <= r_calc <= 4.0):
                    issues.append(
                        VerificationIssue(
                            rule_id="V06_STOICHIOMETRY_IMPLAUSIBLE",
                            severity=Severity.ERROR,
                            path=f"{base}.components",
                            message=f"Calculated r(NCO/OH)={r_calc:.3f} is outside plausible range [0.3, 4.0].",
                        )
                    )
                if form.reported_r_nco_oh is not None:
                    rel_diff = abs(r_calc - form.reported_r_nco_oh) / max(form.reported_r_nco_oh, 1e-6)
                    if rel_diff > 0.15:
                        issues.append(
                            VerificationIssue(
                                rule_id="V06_STOICHIOMETRY_R_MISMATCH",
                                severity=Severity.ERROR,
                                path=f"{base}.reported_r_nco_oh",
                                message=(
                                    f"Calculated r(NCO/OH)={r_calc:.3f} conflicts with reported "
                                    f"r={form.reported_r_nco_oh:.3f} (diff={rel_diff*100:.1f}% > 15%)."
                                ),
                            )
                        )

    # --- 6. Branch & Measurement Physical Invariants (V07, V08, V09, V11, V12) ---
    pristine = form.get_pristine_branch()
    pristine_vals: Dict[MeasurementKind, float] = {}
    if pristine:
        for m in pristine.measurements:
            pristine_vals[m.kind] = m.value

    seen_branch_ids = set()
    for b_idx, branch in enumerate(form.branches):
        bpath = f"{base}.branches[{branch.branch_id}]"
        if branch.branch_id in seen_branch_ids:
            issues.append(
                VerificationIssue(
                    rule_id="V13_DUPLICATE_BRANCH_ID",
                    severity=Severity.ERROR,
                    path=bpath,
                    message=f"Duplicate branch_id '{branch.branch_id}' within formulation '{form.sample_id}'.",
                )
            )
        seen_branch_ids.add(branch.branch_id)

        branch_vals: Dict[MeasurementKind, float] = {}
        for m_idx, m in enumerate(branch.measurements):
            mpath = f"{bpath}.measurements[{m_idx}:{m.kind.value}]"
            branch_vals[m.kind] = m.value

            # V09: Physical bounds
            if m.kind in PHYSICAL_BOUNDS:
                lo, hi = PHYSICAL_BOUNDS[m.kind]
                if not (lo <= m.value <= hi):
                    issues.append(
                        VerificationIssue(
                            rule_id="V09_PHYSICAL_RANGE_VIOLATION",
                            severity=Severity.ERROR,
                            path=mpath,
                            message=(
                                f"Measurement {m.kind.value}={m.value} {m.unit} outside valid physical "
                                f"bounds [{lo}, {hi}]."
                            ),
                        )
                    )

            # V11: Protocol disambiguation warnings
            if m.kind in (MeasurementKind.TG_UNSPECIFIED_C, MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT):
                issues.append(
                    VerificationIssue(
                        rule_id="V11_PROTOCOL_AMBIGUOUS",
                        severity=Severity.WARNING,
                        path=mpath,
                        message=(
                            f"Measurement uses unspecified protocol '{m.kind.value}'. "
                            "Disambiguate DSC/DMA or stress/strain/toughness basis if stated in paper."
                        ),
                    )
                )

            # V12: Provenance warning
            if m.provenance is None:
                issues.append(
                    VerificationIssue(
                        rule_id="V12_MISSING_PROVENANCE",
                        severity=Severity.WARNING,
                        path=mpath,
                        message=f"Measurement '{m.kind.value}' lacks provenance locator.",
                    )
                )

        # V07 & V08: Paired pristine vs healed invariants
        is_healed_branch = (branch.stimulus != StimulusType.NONE_PRISTINE) or (branch.cycle_index > 0)
        if is_healed_branch and pristine is not None:
            # Stress upper bound
            if (
                MeasurementKind.TENSILE_STRENGTH_MPA in pristine_vals
                and MeasurementKind.TENSILE_STRENGTH_MPA in branch_vals
            ):
                s0 = pristine_vals[MeasurementKind.TENSILE_STRENGTH_MPA]
                sh = branch_vals[MeasurementKind.TENSILE_STRENGTH_MPA]
                if s0 > 0 and sh > 1.10 * s0:
                    is_reprocess = branch.stimulus == StimulusType.HOT_PRESS_REPROCESS
                    sev = Severity.WARNING if (is_reprocess and sh <= 1.50 * s0) else Severity.ERROR
                    rid = "V07_REPROCESSED_EXCEEDS_PRISTINE" if is_reprocess else "V07_HEALED_EXCEEDS_PRISTINE"
                    issues.append(
                        VerificationIssue(
                            rule_id=rid,
                            severity=sev,
                            path=bpath,
                            message=(
                                f"Post-treatment tensile strength ({sh:.2f} MPa) exceeds pristine "
                                f"({s0:.2f} MPa) by >10% (ratio={sh/s0*100:.1f}%, stimulus={branch.stimulus.value})."
                            ),
                        )
                    )
                if MeasurementKind.HEALING_EFF_STRESS_PCT in branch_vals and s0 > 0:
                    eta_rep = branch_vals[MeasurementKind.HEALING_EFF_STRESS_PCT]
                    eta_calc = (sh / s0) * 100.0
                    if abs(eta_rep - eta_calc) > 5.0:
                        issues.append(
                            VerificationIssue(
                                rule_id="V08_HEALING_EFF_MISMATCH",
                                severity=Severity.ERROR,
                                path=bpath,
                                message=(
                                    f"Reported stress healing efficiency ({eta_rep:.1f}%) mismatches "
                                    f"sh/s0 ({eta_calc:.1f}%, diff={abs(eta_rep - eta_calc):.1f} pp)."
                                ),
                            )
                        )

            # Strain healing efficiency consistency
            if (
                MeasurementKind.ELONGATION_AT_BREAK_PCT in pristine_vals
                and MeasurementKind.ELONGATION_AT_BREAK_PCT in branch_vals
                and MeasurementKind.HEALING_EFF_STRAIN_PCT in branch_vals
            ):
                e0 = pristine_vals[MeasurementKind.ELONGATION_AT_BREAK_PCT]
                eh = branch_vals[MeasurementKind.ELONGATION_AT_BREAK_PCT]
                if e0 > 0:
                    eta_rep = branch_vals[MeasurementKind.HEALING_EFF_STRAIN_PCT]
                    eta_calc = (eh / e0) * 100.0
                    if abs(eta_rep - eta_calc) > 5.0:
                        issues.append(
                            VerificationIssue(
                                rule_id="V08_HEALING_EFF_MISMATCH",
                                severity=Severity.ERROR,
                                path=bpath,
                                message=(
                                    f"Reported strain healing efficiency ({eta_rep:.1f}%) mismatches "
                                    f"eh/e0 ({eta_calc:.1f}%, diff={abs(eta_rep - eta_calc):.1f} pp)."
                                ),
                            )
                        )

    return issues


def verify_paper(
    paper: PaperExtraction,
    registry: Optional[PolymerRegistry] = None,
) -> VerificationReport:
    """Verify all formulations in a PaperExtraction and aggregate report statistics."""
    reg = registry or PolymerRegistry()
    report = VerificationReport(
        paper_id=paper.paper_id,
        total_formulations=len(paper.formulations),
    )

    if paper.abstained and paper.formulations:
        report.issues.append(
            VerificationIssue(
                rule_id="V15_ABSTENTION_WITH_CLAIMS",
                severity=Severity.WARNING,
                path=f"paper[{paper.paper_id}]",
                message=(
                    f"Paper is flagged abstained=True but still reports {len(paper.formulations)} "
                    "formulation(s). Abstention and extraction are mutually exclusive."
                ),
            )
        )

    # V16: paper_level_ood means the *entire* paper is out of domain, so an in-scope claim
    # inside it is a contradiction. OOD-scoped formulations remain legitimate (a pure
    # nanocomposite or hydrogel trap still has real, extractable samples).
    if paper.paper_level_ood:
        neat_claims = [
            f.sample_id
            for f in paper.formulations
            if f.material_scope == MaterialScope.NEAT_DYNAMIC_POLYMER
        ]
        if neat_claims:
            report.issues.append(
                VerificationIssue(
                    rule_id="V16_PAPER_OOD_SCOPE_CONFLICT",
                    severity=Severity.ERROR,
                    path=f"paper[{paper.paper_id}]",
                    message=(
                        f"Paper is flagged paper_level_ood=True but {len(neat_claims)} formulation(s) "
                        f"claim in-scope 'neat_dynamic_polymer': {neat_claims}. Either the paper is not "
                        "paper-level OOD, or these samples must be scoped as OOD."
                    ),
                )
            )

    seen_sample_ids = set()
    for form in paper.formulations:
        if form.sample_id in seen_sample_ids:
            report.issues.append(
                VerificationIssue(
                    rule_id="V14_DUPLICATE_SAMPLE_ID",
                    severity=Severity.ERROR,
                    path=f"formulations[{form.sample_id}]",
                    message=(
                        f"Duplicate sample_id '{form.sample_id}' in paper '{paper.paper_id}'. "
                        "Multi-condition measurements must be nested as TreatmentBranch objects."
                    ),
                )
            )
        seen_sample_ids.add(form.sample_id)

        f_issues = verify_formulation(form, registry=reg)
        report.issues.extend(f_issues)
        if not any(i.severity == Severity.ERROR for i in f_issues):
            report.formulations_passing_hard_rules += 1

    return report
