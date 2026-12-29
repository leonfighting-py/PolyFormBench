"""Deterministic adapter for LeMaterial/lematerial-llm-synthesis (LeMat-Synth) JSON outputs.

Maps LeMat-Synth's per-material `{material, synthesis: {starting_materials, steps}, performance}`
bundle into `PaperExtraction` with ZERO hidden LLM post-processing.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..registry import OOD_FILLER_KEYWORDS, PolymerRegistry
from ..schema import (
    ComponentFeed,
    ComponentRole,
    DynamicBondType,
    FeedUnit,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    TreatmentBranch,
)
from .base import BasePipelineAdapter, resolve_abstention_signal
from .polyreader import _infer_role_and_bonds, _map_measurement_kind, _parse_condition_to_branch_key, _parse_float


def _map_feed_unit(unit_str: Optional[str]) -> Optional[FeedUnit]:
    if not unit_str:
        return None
    u = unit_str.strip().lower()
    if u in ("g", "gram", "grams"):
        return FeedUnit.MASS_G
    if u in ("mmol", "millimole", "millimoles"):
        return FeedUnit.MMOL
    if u in ("wt%", "wt %", "wt_pct", "weight %", "%"):
        return FeedUnit.WT_PERCENT
    if u in ("mol%", "mol %", "mol_pct"):
        return FeedUnit.MOL_PERCENT
    if "ratio" in u or u in ("equiv", "eq", "mol"):
        return FeedUnit.MOL_RATIO
    if u == "phr":
        return FeedUnit.PHR
    return None


class LeMatSynthAdapter(BasePipelineAdapter):
    """Adapter for LeMat-Synth per-material synthesis & performance JSON bundles."""

    pipeline_name = "lematsynth"

    def __init__(self, registry: Optional[PolymerRegistry] = None) -> None:
        self.registry = registry or PolymerRegistry()

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        if isinstance(raw_payload, dict) and "materials" in raw_payload:
            items = raw_payload["materials"]
        elif isinstance(raw_payload, list):
            items = raw_payload
        else:
            items = [raw_payload] if isinstance(raw_payload, dict) and raw_payload.get("material") else []

        formulations: List[FormulationRecord] = []
        for item in items:
            syn = item.get("synthesis") or {}
            sid = str(item.get("material") or syn.get("target_compound") or "UNKNOWN").strip()

            scope = MaterialScope.NEAT_DYNAMIC_POLYMER
            low_sid = sid.lower()
            if any(k in low_sid for k in OOD_FILLER_KEYWORDS):
                scope = MaterialScope.HYDROGEL_OR_ORGANOGEL if "hydrogel" in low_sid else MaterialScope.NANOCOMPOSITE_OR_FILLED

            components: List[ComponentFeed] = []
            bond_set: List[DynamicBondType] = []

            for sm in syn.get("starting_materials", []) or []:
                raw_name = str(sm.get("name") or "").strip()
                if not raw_name:
                    continue
                low_n = raw_name.lower()
                amt = _parse_float(sm.get("amount"))
                unit = _map_feed_unit(sm.get("unit"))

                reg_o = self.registry.resolve_oligomer(raw_name)
                if reg_o is not None:
                    mn_m = re.search(r"(\d{3,5})", raw_name)
                    components.append(
                        ComponentFeed(
                            role=ComponentRole.OLIGOMER_SOFT_SEGMENT,
                            oligomer=OligomerSpec(
                                canonical_id=reg_o.canonical_id,
                                raw_name_in_paper=raw_name,
                                repeat_unit_psmiles=reg_o.repeat_unit_psmiles,
                                mn_g_mol=float(mn_m.group(1)) if mn_m else None,
                            ),
                            amount=amt,
                            unit=unit,
                        )
                    )
                    continue

                # Skip auxiliary solvents/trace catalysts using strict word boundaries
                # (prevents 'thf' from matching 'PTHF-1000' or 'ethanol' matching 'triethanolamine')
                if any(
                    re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9])", low_n)
                    for s in ("water", "deionized water", "thf", "tetrahydrofuran", "dmf", "dmac", "acetone", "ethanol", "dbtdl")
                ):
                    continue
                else:
                    role, bonds = _infer_role_and_bonds(raw_name, self.registry)
                    for b in bonds:
                        if b not in bond_set:
                            bond_set.append(b)
                    if role == ComponentRole.FILLER_OR_NANOMATERIAL:
                        components.append(ComponentFeed(role=role, filler_name=raw_name, amount=amt, unit=unit))
                    else:
                        reg_m = self.registry.resolve_monomer(raw_name)
                        # LeMat-Synth does not output SMILES; registry lookup only provides canonical ID if exact known monomer
                        components.append(
                            ComponentFeed(
                                role=role,
                                monomer=MonomerSpec(
                                    canonical_id=reg_m.canonical_id if reg_m else raw_name,
                                    raw_name_in_paper=raw_name,
                                    smiles=None,  # Faithfully preserve that LeMat-Synth does not emit SMILES
                                ),
                                amount=amt,
                                unit=unit,
                            )
                        )

            branches_map: Dict[str, TreatmentBranch] = {}
            for perf in item.get("performance", []) or item.get("properties", []) or []:
                pname = str(perf.get("name") or perf.get("property") or "")
                pcond = str(perf.get("condition") or perf.get("conditions") or "")
                kind = _map_measurement_kind(pname, "", pcond)
                val = _parse_float(perf.get("value"))
                if kind is None or val is None:
                    continue
                bid, stim, tc, dh, cyc = _parse_condition_to_branch_key(pcond)
                if bid not in branches_map:
                    branches_map[bid] = TreatmentBranch(
                        branch_id=bid,
                        stimulus=stim,
                        temperature_C=tc,
                        duration_h=dh,
                        cycle_index=cyc,
                    )
                branches_map[bid].measurements.append(
                    Measurement(kind=kind, value=val, unit=str(perf.get("unit") or ""))
                )

            formulations.append(
                FormulationRecord(
                    sample_id=sid,
                    material_scope=scope,
                    dynamic_bonds=bond_set,
                    components=components,
                    branches=list(branches_map.values()),
                )
            )

        paper_ood, abstained, abstention_reason = resolve_abstention_signal(
            raw_payload, len(formulations)
        )

        return PaperExtraction(
            paper_id=str(paper_meta["paper_id"]),
            doi=str(paper_meta.get("doi", "")),
            title=str(paper_meta.get("title", "")),
            year=int(paper_meta.get("year", 0)),
            journal=str(paper_meta.get("journal", "")),
            license=str(paper_meta.get("license", "CC-BY")),
            paper_level_ood=paper_ood,
            abstained=abstained,
            abstention_reason=abstention_reason,
            formulations=formulations,
        )
