"""Deterministic adapter for Chenghao-Wu/PolyReader ExtractionResult JSON outputs.

Maps PolyReader's published `PolymerSample` schema (`samples`, `constituents`, `blend_components`,
`properties`, `sample_type`) into `PaperExtraction` with ZERO hidden LLM fixing.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from ..registry import PolymerRegistry
from ..verifier import _has_filler_keyword
from ..schema import (
    ComponentFeed,
    ComponentRole,
    EvidenceModality,
    FeedUnit,
    FormulationRecord,
    MaterialScope,
    Measurement,
    MeasurementKind,
    MonomerSpec,
    OligomerSpec,
    PaperExtraction,
    Provenance,
    StimulusType,
    TreatmentBranch,
)
from .base import BasePipelineAdapter


def _map_feed_unit(unit_str: Optional[str]) -> Optional[FeedUnit]:
    if not unit_str:
        return None
    u = unit_str.strip().lower()
    if u in ("g", "gram", "grams"):
        return FeedUnit.MASS_G
    if u in ("mmol", "millimole", "millimoles"):
        return FeedUnit.MMOL
    if u in ("wt%", "wt %", "wt_pct", "weight %"):
        return FeedUnit.WT_PERCENT
    if u in ("mol%", "mol %", "mol_pct"):
        return FeedUnit.MOL_PERCENT
    if "ratio" in u or u in ("equiv", "eq"):
        return FeedUnit.MOL_RATIO
    if u == "phr":
        return FeedUnit.PHR
    return None


def _parse_float(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    m = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", str(val).replace(",", ""))
    return float(m.group(0)) if m else None


def _map_measurement_kind(name: str, method: str = "", extra: str = "") -> Optional[MeasurementKind]:
    if name in MeasurementKind._value2member_map_:
        return MeasurementKind(name)
    text = f"{name} {method} {extra}".lower().replace("_", " ")
    if "lap shear" in text:
        return MeasurementKind.LAP_SHEAR_STRENGTH_MPA
    if "crosslink density" in text:
        return MeasurementKind.CROSSLINK_DENSITY_MOL_CM3
    if any(
        k in text
        for k in ("healing efficiency", "self-healing efficiency", "repair efficiency", "recovery efficiency")
    ):
        if any(k in text for k in ("elongation", "strain")):
            return MeasurementKind.HEALING_EFF_STRAIN_PCT
        if "toughness" in text:
            return MeasurementKind.HEALING_EFF_TOUGHNESS_PCT
        if any(k in text for k in ("stress", "strength", "tensile")):
            return MeasurementKind.HEALING_EFF_STRESS_PCT
        return MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT
    if any(
        k in text for k in ("tensile strength", "fracture strength", "ultimate strength", "stress at break")
    ):
        return MeasurementKind.TENSILE_STRENGTH_MPA
    if any(k in text for k in ("elongation", "strain at break", "breaking strain")):
        return MeasurementKind.ELONGATION_AT_BREAK_PCT
    if any(k in text for k in ("young's modulus", "youngs modulus", "elastic modulus", "tensile modulus")):
        return MeasurementKind.YOUNGS_MODULUS_MPA
    if "toughness" in text:
        return MeasurementKind.TOUGHNESS_MJ_M3
    if any(k in text for k in ("td5%", "td,5%", "t5%", "5% weight loss")):
        return MeasurementKind.TD_5PCT_C
    if re.search(r"\btg[12]?\b|glass transition", text):
        if "dma" in text or "tan" in text:
            return MeasurementKind.TG_DMA_C
        if "dsc" in text:
            return MeasurementKind.TG_DSC_C
        return MeasurementKind.TG_UNSPECIFIED_C
    if "activation energy" in text or re.search(r"\bea\b", text):
        return MeasurementKind.ACTIVATION_ENERGY_KJ_MOL
    if "gel content" in text or "gel fraction" in text:
        return MeasurementKind.GEL_CONTENT_PCT
    return None


def _condition_text(raw):
    """Expose treatment fields with units without mistaking testing speed for healing."""
    if not isinstance(raw, dict):
        return str(raw or "")
    chunks = []
    for key, value in raw.items():
        key = key.lower().replace("_", " ")
        if value is None:
            continue
        if key in {"cycle", "cycle index", "healing cycle"}:
            chunks.append(f"cycle {value}")
        elif key.endswith(("temperature c", "temp c", "duration h", "time h", "time min", "duration min")):
            prefix, unit = key.rsplit(" ", 1)
            chunks.append(f"{prefix} {value} {unit}")
        else:
            chunks.append(f"{key} {value}")
    return " ".join(chunks)


def _parse_condition_to_branch_key(
    condition: str,
) -> Tuple[str, StimulusType, Optional[float], Optional[float], int]:
    """Deterministically parse free-text condition strings (e.g. 'healed at 70 C for 4 h')."""
    low = (condition or "").lower()
    if not any(
        k in low
        for k in (
            "heal",
            "repair",
            "reprocess",
            "hot press",
            "remold",
            "cycle",
            "ultraso",
            "solvent assisted",
        )
    ):
        return "pristine", StimulusType.NONE_PRISTINE, None, None, 0

    stim = (
        StimulusType.HOT_PRESS_REPROCESS
        if any(k in low for k in ("reprocess", "hot press", "remold"))
        else StimulusType.THERMAL
    )
    if "ultraso" in low:
        stim = StimulusType.ULTRASOUND
    elif "solvent" in low:
        stim = StimulusType.SOLVENT_ASSISTED
    elif "water" in low or "moisture" in low:
        stim = StimulusType.WATER_OR_MOISTURE
    elif re.search(r"\b(uv|nir|light)\b", low):
        stim = StimulusType.LIGHT_UV_NIR
    temp_m = re.search(r"(-?\d+(?:\.\d+)?)\s*°?\s*c\b", low)
    temp_c = float(temp_m.group(1)) if temp_m else None
    if temp_c is not None and 18.0 <= temp_c <= 30.0 and stim == StimulusType.THERMAL:
        stim = StimulusType.ROOM_TEMPERATURE
    elif stim == StimulusType.THERMAL and ("room temperature" in low or re.search(r"\brt\b", low)):
        stim = StimulusType.ROOM_TEMPERATURE

    dur_h: Optional[float] = None
    m_h = re.search(r"(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hour|hours)\b", low)
    m_min = re.search(r"(\d+(?:\.\d+)?)\s*(?:min|mins|minute|minutes)\b", low)
    if m_h:
        dur_h = float(m_h.group(1))
    elif m_min:
        dur_h = round(float(m_min.group(1)) / 60.0, 3)

    cyc_m = re.search(r"cycle\s*(\d+)|(\d+)(?:st|nd|rd|th)\s*cycle", low)
    cyc = int(cyc_m.group(1) or cyc_m.group(2)) if cyc_m else 1

    bid = f"{stim.value}_{temp_c}C_{dur_h}h_c{cyc}"
    return bid, stim, temp_c, dur_h, cyc


def _infer_role(name: str, reg: PolymerRegistry) -> ComponentRole:
    entry = reg.resolve_monomer(name)
    if entry:
        role = (
            ComponentRole(entry.role)
            if entry.role in ComponentRole._value2member_map_
            else ComponentRole.OTHER_MONOMER
        )
        return role
    low = name.lower()
    if _has_filler_keyword(low):
        return ComponentRole.FILLER_OR_NANOMATERIAL
    return ComponentRole.OTHER_MONOMER


class PolyReaderAdapter(BasePipelineAdapter):
    """Adapter for Chenghao-Wu/PolyReader ExtractionResult payloads."""

    pipeline_name = "polyreader"

    def __init__(self, registry: Optional[PolymerRegistry] = None) -> None:
        self.registry = registry or PolymerRegistry()

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        if isinstance(raw_payload, dict) and "sample_id" in raw_payload:
            raw_payload = {"samples": [raw_payload]}
        elif isinstance(raw_payload, list):
            raw_payload = {"samples": raw_payload}
        if not isinstance(raw_payload, dict) or not isinstance(raw_payload.get("samples"), list):
            raise ValueError("Expected PolyReader samples or a sample object")
        samples = raw_payload["samples"]
        formulations: List[FormulationRecord] = []

        for s in samples:
            sid = str(s.get("sample_id") or s.get("name") or s.get("polymer_name") or "UNKNOWN").strip()
            sample_type = str(s.get("sample_type", "")).lower()
            scope = MaterialScope.NEAT_DYNAMIC_POLYMER
            if sample_type == "control":
                scope = MaterialScope.NON_DYNAMIC_CONTROL
            elif "composite" in sample_type:
                scope = MaterialScope.NANOCOMPOSITE_OR_FILLED
            elif "hydrogel" in sid.lower():
                scope = MaterialScope.HYDROGEL_OR_ORGANOGEL

            components: List[ComponentFeed] = []

            for m in s.get("monomers", []) or s.get("constituents", []) or []:
                raw_name = str(m.get("abbreviation") or m.get("name") or "").strip()
                if not raw_name:
                    continue
                smi = (m.get("smiles") or "").strip() or None
                amt: Optional[float] = None
                unit: Optional[FeedUnit] = None
                if m.get("amount") is not None:
                    amt = _parse_float(m["amount"])
                    unit = _map_feed_unit(m.get("unit"))
                elif m.get("mole_fraction") is not None:
                    amt = (
                        float(m["mole_fraction"]) * 100.0
                        if float(m["mole_fraction"]) <= 1.0
                        else float(m["mole_fraction"])
                    )
                    unit = FeedUnit.MOL_PERCENT
                elif m.get("weight_fraction") is not None:
                    amt = (
                        float(m["weight_fraction"]) * 100.0
                        if float(m["weight_fraction"]) <= 1.0
                        else float(m["weight_fraction"])
                    )
                    unit = FeedUnit.WT_PERCENT

                # Faithfully preserve whether PolyReader classified an oligomer with Mn or emitted it as a monomer
                reg_o = self.registry.resolve_oligomer(raw_name)
                mn_m = re.search(r"(\d{3,5})", raw_name)
                if reg_o is not None and smi is None:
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
                else:
                    role = _infer_role(raw_name, self.registry)
                    reg_m = self.registry.resolve_monomer(raw_name)
                    if role == ComponentRole.FILLER_OR_NANOMATERIAL:
                        components.append(
                            ComponentFeed(role=role, filler_name=raw_name, amount=amt, unit=unit)
                        )
                    else:
                        components.append(
                            ComponentFeed(
                                role=role,
                                monomer=MonomerSpec(
                                    canonical_id=reg_m.canonical_id if reg_m else raw_name,
                                    raw_name_in_paper=raw_name,
                                    smiles=smi,
                                    functionality=reg_m.functionality if reg_m else None,
                                ),
                                amount=amt,
                                unit=unit,
                            )
                        )

            for bc in s.get("blend_components", []) or []:
                bname = str(bc.get("name") or bc.get("polymer_ref") or "").strip()
                if bname and _has_filler_keyword(bname):
                    frac = _parse_float(bc.get("weight_fraction", bc.get("fraction")))
                    components.append(
                        ComponentFeed(
                            role=ComponentRole.FILLER_OR_NANOMATERIAL,
                            filler_name=bname,
                            amount=frac * 100 if frac is not None and frac <= 1 else frac,
                            unit=FeedUnit.WT_PERCENT if frac is not None else None,
                        )
                    )

            # Group flat PolyReader PropertyObjects into TreatmentBranches
            branches_map: Dict[str, TreatmentBranch] = {}
            for p in s.get("properties", []) or []:
                pname = str(p.get("name") or p.get("property_name") or "")
                pmethod = str(p.get("method") or p.get("measurement_method") or "")
                pcond = _condition_text(p.get("condition") or p.get("conditions"))
                kind = _map_measurement_kind(pname, pmethod, pcond) or _map_measurement_kind(
                    p.get("property_display_name") or "", pmethod, pcond
                )
                val = _parse_float(p.get("value") if p.get("value") is not None else p.get("value_str"))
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

                prov_raw = p.get("provenance") or {}
                prov = None
                if isinstance(prov_raw, dict) and (
                    prov_raw.get("source_location") or prov_raw.get("page_numbers")
                ):
                    stype = str(prov_raw.get("source_type", "text")).lower()
                    mod = (
                        EvidenceModality.MAIN_TABLE
                        if "table" in stype
                        else (EvidenceModality.SI_TEXT if "supp" in stype else EvidenceModality.MAIN_TEXT)
                    )
                    prov = Provenance(
                        document=str(prov_raw.get("source_document") or "main"),
                        modality=mod,
                        location=str(prov_raw.get("source_location") or f"p.{prov_raw.get('page_numbers')}"),
                    )

                branches_map[bid].measurements.append(
                    Measurement(
                        strain_rate_mm_min=_parse_float(
                            p.get("strain_rate_mm_min")
                            or (
                                p["conditions"].get("strain_rate_mm_min")
                                if isinstance(p.get("conditions"), dict)
                                else None
                            )
                        ),
                        kind=kind,
                        value=val,
                        unit=str(p.get("unit") or ""),
                        provenance=prov,
                    )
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
            paper_level_ood=(len(formulations) == 0 and bool(raw_payload.get("paper_level_ood", False))),
            formulations=formulations,
        )
