"""Deterministic adapter for LeMaterial/lematerial-llm-synthesis (LeMat-Synth) JSON outputs.

Maps LeMat-Synth's per-material `{material, synthesis: {starting_materials, steps}, performance}`
bundle into `PaperExtraction` with ZERO hidden LLM post-processing.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..registry import PolymerRegistry
from ..verifier import _has_filler_keyword
from ..schema import (
    ComponentFeed,
    ComponentRole,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    TreatmentBranch,
)
from .base import BasePipelineAdapter
from .polyreader import (
    _infer_role,
    _map_feed_unit,
    _condition_text,
    _map_measurement_kind,
    _parse_condition_to_branch_key,
    _parse_float,
)


class LeMatSynthAdapter(BasePipelineAdapter):
    """Adapter for LeMat-Synth per-material synthesis & performance JSON bundles."""

    pipeline_name = "lematsynth"

    def __init__(self, registry: Optional[PolymerRegistry] = None) -> None:
        self.registry = registry or PolymerRegistry()

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        if not isinstance(raw_payload, list) and not (
            isinstance(raw_payload, dict)
            and ("materials" in raw_payload or raw_payload.get("material") or raw_payload.get("target_compound"))
        ):
            raise ValueError("Expected LeMat-Synth material(s)")
        if isinstance(raw_payload, dict) and "materials" in raw_payload:
            items = raw_payload["materials"]
        elif isinstance(raw_payload, list):
            items = raw_payload
        else:
            items = (
                [raw_payload]
                if isinstance(raw_payload, dict)
                and (raw_payload.get("material") or raw_payload.get("target_compound"))
                else []
            )

        formulations: List[FormulationRecord] = []
        for item in items:
            syn = item.get("synthesis") if isinstance(item.get("synthesis"), dict) else item
            sid = str(item.get("material") or syn.get("target_compound") or "UNKNOWN").strip()

            scope = MaterialScope.NEAT_DYNAMIC_POLYMER
            low_sid = sid.lower()
            comp_type = str(syn.get("target_compound_type") or "").strip().lower()
            if _has_filler_keyword(low_sid):
                scope = (
                    MaterialScope.HYDROGEL_OR_ORGANOGEL
                    if "hydrogel" in low_sid
                    else MaterialScope.NANOCOMPOSITE_OR_FILLED
                )
            elif comp_type == "composites":
                scope = MaterialScope.NANOCOMPOSITE_OR_FILLED

            components: List[ComponentFeed] = []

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

                role = _infer_role(raw_name, self.registry)
                if low_n in {
                    "water",
                    "deionized water",
                    "thf",
                    "tetrahydrofuran",
                    "dmf",
                    "dmac",
                    "acetone",
                    "ethanol",
                }:
                    role = ComponentRole.SOLVENT
                elif low_n == "dbtdl":
                    role = ComponentRole.CATALYST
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
            performance = item.get("performance") or item.get("properties") or []
            if isinstance(performance, dict):
                # Raw curves are not scalar endpoints. Keep them in the archived
                # payload and count them separately in the conversion diagnostics.
                performance = (
                    performance.get("properties")
                    or performance.get("measurements")
                    or ([performance] if "value" in performance else [])
                )
            for perf in performance:
                pname = str(perf.get("name") or perf.get("property") or perf.get("property_name") or "")
                pcond = _condition_text(perf.get("condition") or perf.get("conditions"))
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
                    components=components,
                    branches=list(branches_map.values()),
                )
            )

        return PaperExtraction(
            paper_id=str(paper_meta["paper_id"]),
            doi=str(paper_meta.get("doi", "")),
            title=str(paper_meta.get("title", "")),
            year=int(paper_meta.get("year", 0)),
            journal=str(paper_meta.get("journal", "")),
            license=str(paper_meta.get("license", "CC-BY")),
            paper_level_ood=(
                len(formulations) == 0
                and bool(isinstance(raw_payload, dict) and raw_payload.get("paper_level_ood"))
            ),
            formulations=formulations,
        )
