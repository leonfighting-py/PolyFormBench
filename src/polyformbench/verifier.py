"""Deterministic neuro-symbolic chemistry & physics verifier for PolyFormBench.

Checks extracted PaperExtraction / FormulationRecord objects against explicit
chemical, stoichiometric, thermodynamic, and scope-boundary invariants.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

from .units import canonical_value
from .registry import (
    DYNAMIC_BOND_SMARTS,
    HAS_RDKIT,
    OOD_FILLER_KEYWORDS,
    PolymerRegistry,
)
from .schema import (
    ComponentRole,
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
    rule_coverage: Dict[str, int] = field(default_factory=dict)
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
            return 0.0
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


def _match_smarts(smiles_list: List[str], smarts_patterns: List[str]) -> bool:
    if not HAS_RDKIT or not smiles_list:
        return True  # Cannot reject without RDKit or SMILES
    compiled = [Chem.MolFromSmarts(p) for p in smarts_patterns]
    compiled = [p for p in compiled if p is not None]
    for smi in smiles_list:
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            continue
        for pat in compiled:
            if mol.HasSubstructMatch(pat):
                return True
    return False


def _has_filler_keyword(text: str) -> Optional[str]:
    low = text.lower()
    for kw in OOD_FILLER_KEYWORDS:
        if re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", low):
            return kw
    return None


def verify_formulation(
    form: FormulationRecord,
    registry: Optional[PolymerRegistry] = None,
    prefix: str = "",
    checked: Optional[set[str]] = None,
) -> List[VerificationIssue]:
    """Run all deterministic chemical, stoichiometric, physical, and scope checks on one formulation."""
    if not HAS_RDKIT:
        raise RuntimeError("RDKit is required for verification. Install .[chem].")
    checked = set() if checked is None else checked
    checked.add("V10")
    reg = registry or PolymerRegistry()
    issues: List[VerificationIssue] = []
    base = prefix or f"formulations[{form.sample_id}]"

    valid_smiles: List[str] = []
    has_filler_component = False

    # --- 1. Component & Chemical Structure Checks (V01, V02, V03, V10) ---
    for idx, comp in enumerate(form.components):
        cpath = f"{base}.components[{idx}]"
        if comp.role == ComponentRole.FILLER_OR_NANOMATERIAL or comp.filler_name:
            has_filler_component = True
            continue

        if comp.monomer is not None:
            checked.add("V03")
            mon = comp.monomer
            # V03: Check oligomer misclassified as small-molecule monomer
            if reg.looks_like_oligomer_name(mon.raw_name_in_paper) or reg.looks_like_oligomer_name(mon.canonical_id):
                # Avoid false alarm if canonical_id explicitly disambiguated (e.g., PBA_acid)
                if reg.resolve_monomer(mon.canonical_id) is None:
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
                    checked.add("V01")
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
                    else:
                        valid_smiles.append(mon.smiles)
                        # V02: Disconnected fragment or unphysical radical check
                        checked.add("V02")
                        fragments = Chem.GetMolFrags(mol, asMols=True)
                        ion_pair = (
                            comp.role in (ComponentRole.CATALYST, ComponentRole.SOLVENT)
                            and len(fragments) > 1 and Chem.GetFormalCharge(mol) == 0
                            and all(Chem.GetFormalCharge(f) != 0 for f in fragments)
                        )
                        if len(fragments) > 1 and not ion_pair:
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

            if mon.is_custom_synthesized:
                checked.add("V12")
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
            if oli.mn_g_mol is not None and reg_oli is not None:
                checked.add("V09")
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

    # --- 3. Dynamic Bond SMARTS Verification (V04) ---
    if valid_smiles and form.material_scope == MaterialScope.NEAT_DYNAMIC_POLYMER:
        for dbond in form.dynamic_bonds:
            if dbond in DYNAMIC_BOND_SMARTS:
                checked.add("V04")
                if not _match_smarts(valid_smiles, DYNAMIC_BOND_SMARTS[dbond]):
                    issues.append(
                        VerificationIssue(
                            rule_id="V04_DYNAMIC_BOND_SMARTS_MISMATCH",
                            severity=Severity.ERROR,
                            path=f"{base}.dynamic_bonds",
                            message=(
                                f"Formulation claims dynamic bond '{dbond.value}', but none of the "
                                f"{len(valid_smiles)} parsed monomer SMILES match expected SMARTS."
                            ),
                        )
                    )

    # --- 4. Mass / Molar Percent Conservation (V05) ---
    non_aux = [
        c for c in form.components
        if c.role not in (ComponentRole.CATALYST, ComponentRole.SOLVENT, ComponentRole.FILLER_OR_NANOMATERIAL)

    ]
    for pct_unit in (FeedUnit.WT_PERCENT, FeedUnit.MOL_PERCENT):
        pct_items = [c for c in non_aux if c.unit == pct_unit and c.amount is not None]
        if len(pct_items) >= 2 and len(pct_items) == len(non_aux):
            checked.add("V05")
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
    molar_items = [c for c in non_aux if c.unit in molar_units and c.amount is not None]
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
                    nco_eq = 0.0
                    break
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
                checked.add("V06")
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
            value = canonical_value(m)
            if value is not None:
                pristine_vals[m.kind] = value

    seen_branch_ids = set()
    for b_idx, branch in enumerate(form.branches):
        checked.add("V13")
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
            checked.update(("V09", "V11", "V12"))
            value = canonical_value(m)
            if value is None:
                issues.append(VerificationIssue("V09_INVALID_UNIT_OR_VALUE", Severity.ERROR,
                    mpath, f"Cannot normalize {m.value} {m.unit} for {m.kind.value}"))
                continue
            branch_vals[m.kind] = value

            # V09: Physical bounds
            if m.kind in PHYSICAL_BOUNDS:
                lo, hi = PHYSICAL_BOUNDS[m.kind]
                if not (lo <= value <= hi):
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
                checked.add("V07")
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
                    checked.add("V08")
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
                    checked.add("V08")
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
    if not HAS_RDKIT:
        raise RuntimeError("RDKit is required for verification. Install .[chem].")
    reg = registry or PolymerRegistry()
    report = VerificationReport(
        paper_id=paper.paper_id,
        total_formulations=len(paper.formulations),
    )

    seen_sample_ids = set()
    for form in paper.formulations:
        sid = form.sample_id.strip().casefold()
        duplicate = sid in seen_sample_ids
        if duplicate:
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
        seen_sample_ids.add(sid)

        checked = {"V14"}
        f_issues = verify_formulation(form, registry=reg, checked=checked)
        for rule in sorted(checked):
            report.rule_coverage[rule] = report.rule_coverage.get(rule, 0) + 1
        report.issues.extend(f_issues)
        if not duplicate and not any(i.severity == Severity.ERROR for i in f_issues):
            report.formulations_passing_hard_rules += 1

    return report
