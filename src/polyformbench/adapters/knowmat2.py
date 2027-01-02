"""Deterministic adapter for hasan-sayeed/KnowMat2 CompositionList JSON outputs.

Maps KnowMat2's published `CompositionList` (`compositions: [{composition, properties}]`)
schema into `PaperExtraction` with ZERO hidden LLM post-processing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..registry import PolymerRegistry
from ..verifier import _has_filler_keyword
from ..schema import (
    FormulationRecord,
    MaterialScope,
    Measurement,
    PaperExtraction,
    TreatmentBranch,
)
from .base import BasePipelineAdapter
from .polyreader import _map_measurement_kind, _parse_condition_to_branch_key, _parse_float


class KnowMat2Adapter(BasePipelineAdapter):
    """Adapter for hasan-sayeed/KnowMat2 CompositionList payloads."""

    pipeline_name = "knowmat2"

    def __init__(self, registry: Optional[PolymerRegistry] = None) -> None:
        self.registry = registry or PolymerRegistry()

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        payload = raw_payload
        if isinstance(payload, dict) and isinstance(payload.get("final_extracted_data"), dict):
            payload = payload["final_extracted_data"]
        if not isinstance(payload, list) and not (
            isinstance(payload, dict)
            and isinstance(payload.get("compositions", payload.get("materials")), list)
        ):
            raise ValueError("Expected KnowMat compositions")
        if isinstance(payload, dict):
            comps = payload.get("compositions") or payload.get("materials") or []
        elif isinstance(payload, list):
            comps = payload

        formulations: List[FormulationRecord] = []
        for entry in comps:
            sid = str(entry.get("composition") or entry.get("material_name") or "UNKNOWN").strip()
            low_sid = sid.lower()
            scope = MaterialScope.NEAT_DYNAMIC_POLYMER
            if _has_filler_keyword(low_sid):
                scope = (
                    MaterialScope.HYDROGEL_OR_ORGANOGEL
                    if "hydrogel" in low_sid
                    else MaterialScope.NANOCOMPOSITE_OR_FILLED
                )

            branches_map: Dict[str, TreatmentBranch] = {}
            for p in entry.get("properties_of_composition") or entry.get("properties") or []:
                vtype = str(p.get("value_type") or "").strip().lower()
                if vtype in {"missing", "qualitative"} and p.get("value_numeric") is None:
                    continue
                pname = str(p.get("property_name") or p.get("standard_property_name") or "")
                psym = str(p.get("property_symbol") or "")
                pcond = str(p.get("measurement_condition") or "")
                pinfo = str(p.get("additional_information") or "")
                kind = _map_measurement_kind(f"{pname} {psym}", pinfo, pcond)

                val = p.get("value_numeric")
                if val is None:
                    val = _parse_float(p.get("value"))
                if kind is None or val is None:
                    continue

                bid, stim, tc, dh, cyc = _parse_condition_to_branch_key(f"{pcond} {pinfo}")
                if bid not in branches_map:
                    branches_map[bid] = TreatmentBranch(
                        branch_id=bid,
                        stimulus=stim,
                        temperature_C=tc,
                        duration_h=dh,
                        cycle_index=cyc,
                    )
                branches_map[bid].measurements.append(
                    Measurement(
                        kind=kind,
                        value=float(val),
                        unit=str(p.get("unit") or ""),
                    )
                )

            # KnowMat2 is composition-string-centric and does not emit monomer SMILES or oligomer Mn
            formulations.append(
                FormulationRecord(
                    sample_id=sid,
                    material_scope=scope,
                    components=[],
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
