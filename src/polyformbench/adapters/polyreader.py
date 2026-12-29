"""Deterministic adapter for Chenghao-Wu/PolyReader ExtractionResult JSON outputs.

Maps PolyReader's published `PolymerSample` schema (`samples`, `monomers`, `blend_components`,
`properties`, `sample_type`) into `PaperExtraction` with ZERO hidden LLM fixing.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from ..registry import OOD_FILLER_KEYWORDS, PolymerRegistry
from ..schema import (
    ComponentFeed,
    ComponentRole,
    DynamicBondType,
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
from .base import BasePipelineAdapter, resolve_abstention_signal


def _parse_float(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    m = re.search(r"-?\d+(?:\.\d+)?", str(val).replace(",", ""))
    return float(m.group(0)) if m else None


def _map_measurement_kind(name: str, method: str = "", extra: str = "") -> Optional[MeasurementKind]:
    text = f"{name} {method} {extra}".lower()
    if any(k in text for k in ("healing efficiency", "self-healing efficiency", "repair efficiency", "recovery efficiency")):
        if any(k in text for k in ("elongation", "strain")):
            return MeasurementKind.HEALING_EFF_STRAIN_PCT
        if "toughness" in text:
            return MeasurementKind.HEALING_EFF_TOUGHNESS_PCT
        if any(k in text for k in ("stress", "strength", "tensile")):
            return MeasurementKind.HEALING_EFF_STRESS_PCT
        return MeasurementKind.HEALING_EFF_UNSPECIFIED_PCT
    if any(k in text for k in ("tensile strength", "fracture strength", "ultimate strength", "stress at break")):
        return MeasurementKind.TENSILE_STRENGTH_MPA
    if any(k in text for k in ("elongation", "strain at break", "breaking strain")):
        return MeasurementKind.ELONGATION_AT_BREAK_PCT
    if any(k in text for k in ("young's modulus", "youngs modulus", "elastic modulus", "tensile modulus")):
        return MeasurementKind.YOUNGS_MODULUS_MPA
    if "toughness" in text:
        return MeasurementKind.TOUGHNESS_MJ_M3
    if any(k in text for k in ("td5%", "td,5%", "t5%", "5% weight loss")):
        return MeasurementKind.TD_5PCT_C
    if re.search(r"\btg\b|glass transition", text):
        if "dma" in text or "tan" in text:
            return MeasurementKind.TG_DMA_C
        if "dsc" in text:
            return MeasurementKind.TG_DSC_C
        return MeasurementKind.TG_UNSPECIFIED_C
    if "activation energy" in text or re.search(r"\bea\b", text):
        return MeasurementKind.ACTIVATION_ENERGY_KJ_MOL
    if "gel content" in text:
        return MeasurementKind.GEL_CONTENT_PCT
    return None


#: Condition fragments that unambiguously denote an *untreated* reference state. Checked
#: before the treatment gate so that broadening the gate cannot reclassify them.
_PRISTINE_MARKERS = (
    "pristine",
    "as-synthesized",
    "as synthesized",
    "as-synthesised",
    "as prepared",
    "as-prepared",
    "original",
    "virgin",
    "untreated",
    "unhealed",
    "before heal",
    "before repair",
    "initial",
)

#: Keywords that denote a treatment branch (healing / reprocessing / thermal conditioning).
#:
#: Defect fixed here (M3/M4 review, issue G): the gate previously accepted only
#: heal / repair / reprocess / hot press / remold / cycle, so every other treatment wording
#: fell through to ``pristine``. Measured before the fix:
#:   "room temperature 24 h"          -> pristine   (should be room_temperature)
#:   "RT for 24h"                     -> pristine   (should be room_temperature)
#:   "annealed at 100 C for 2 h"      -> pristine   (should be thermal)
#:   "aged at 80 C 2h"                -> pristine   (should be thermal)
#:   "thermal treatment 100 C 2h"     -> pristine   (should be thermal)
#:   "rejoined at 70 C 4h"            -> pristine   (should be thermal)
#: The consequence was not merely a lost branch: a pristine measurement and a healing
#: measurement were merged into ONE branch carrying two same-kind values, which corrupts
#: the lineage axis — the main increment of this benchmark over PolyReader / KnowMat2.
#: Measured impact on a PolyReader-shaped payload: lineage_f1 0.1429, measurement_f1 0.0513.
_TREATMENT_KEYWORDS = (
    "heal",
    "repair",
    "reprocess",
    "hot press",
    "hot-press",
    "remold",
    "re-mold",
    "cycle",
    "rejoin",
    "re-join",
    "anneal",
    "aged",
    "aging",
    "ageing",
    "thermal treatment",
    "heat treatment",
    "conditioned",
    "recovered",
)

#: Keywords that denote a room-temperature treatment.
_RT_KEYWORDS = ("room temperature", "room-temperature", "ambient temperature")


def _parse_condition_to_branch_key(condition: str) -> Tuple[str, StimulusType, Optional[float], Optional[float], int]:
    """Deterministically parse free-text condition strings (e.g. 'healed at 70 C for 4 h').

    Returns ``(branch_id, stimulus, temperature_C, duration_h, cycle_index)``.

    A condition becomes a treatment branch only when it carries a treatment keyword, or an
    explicit room-temperature marker *together with a duration*. The duration requirement
    keeps a bare measurement condition such as "tensile test at room temperature" on the
    pristine branch instead of inventing a healing branch out of a test temperature.
    """
    low = (condition or "").lower().strip()
    if not low:
        return "pristine", StimulusType.NONE_PRISTINE, None, None, 0

    # An explicit untreated state always wins, whatever else the string mentions.
    if any(m in low for m in _PRISTINE_MARKERS):
        return "pristine", StimulusType.NONE_PRISTINE, None, None, 0

    has_treatment = any(k in low for k in _TREATMENT_KEYWORDS)
    has_rt_marker = any(k in low for k in _RT_KEYWORDS) or re.search(r"\brt\b", low) is not None

    dur_h: Optional[float] = None
    m_h = re.search(r"(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hour|hours)\b", low)
    m_min = re.search(r"(\d+(?:\.\d+)?)\s*(?:min|mins|minute|minutes)\b", low)
    if m_h:
        dur_h = float(m_h.group(1))
    elif m_min:
        dur_h = round(float(m_min.group(1)) / 60.0, 3)

    if not has_treatment and not (has_rt_marker and dur_h is not None):
        return "pristine", StimulusType.NONE_PRISTINE, None, None, 0

    stim = (
        StimulusType.HOT_PRESS_REPROCESS
        if any(k in low for k in ("reprocess", "hot press", "hot-press", "remold", "re-mold"))
        else StimulusType.THERMAL
    )
    temp_m = re.search(r"(-?\d+(?:\.\d+)?)\s*°?\s*c\b", low)
    temp_c = float(temp_m.group(1)) if temp_m else None

    if has_rt_marker:
        stim = StimulusType.ROOM_TEMPERATURE
        if temp_c is None:
            temp_c = 25.0
    elif stim == StimulusType.THERMAL and temp_c is not None and 18.0 <= temp_c <= 30.0:
        stim = StimulusType.ROOM_TEMPERATURE

    cyc_m = re.search(r"cycle\s*(\d+)|(\d+)(?:st|nd|rd|th)\s*cycle", low)
    cyc = int(cyc_m.group(1) or cyc_m.group(2)) if cyc_m else 1

    bid = f"{stim.value}_{temp_c}C_{dur_h}h_c{cyc}"
    return bid, stim, temp_c, dur_h, cyc


def _infer_role_and_bonds(name: str, reg: PolymerRegistry) -> Tuple[ComponentRole, List[DynamicBondType]]:
    entry = reg.resolve_monomer(name)
    if entry:
        role = ComponentRole(entry.role) if entry.role in ComponentRole._value2member_map_ else ComponentRole.OTHER_MONOMER
        bonds = [DynamicBondType(b) for b in entry.dynamic_bonds if b != "none" and b in DynamicBondType._value2member_map_]
        return role, bonds
    low = name.lower()
    if any(k in low for k in OOD_FILLER_KEYWORDS):
        return ComponentRole.FILLER_OR_NANOMATERIAL, []
    return ComponentRole.OTHER_MONOMER, []


class PolyReaderAdapter(BasePipelineAdapter):
    """Adapter for Chenghao-Wu/PolyReader ExtractionResult payloads."""

    pipeline_name = "polyreader"

    def __init__(self, registry: Optional[PolymerRegistry] = None) -> None:
        self.registry = registry or PolymerRegistry()

    def adapt_raw_output(self, raw_payload: Any, paper_meta: Dict[str, Any]) -> PaperExtraction:
        samples = raw_payload.get("samples", []) if isinstance(raw_payload, dict) else []
        formulations: List[FormulationRecord] = []

        for s in samples:
            sid = str(s.get("sample_id") or s.get("name") or s.get("polymer_name") or "UNKNOWN").strip()
            sample_type = str(s.get("sample_type", "")).lower()
            scope = MaterialScope.NEAT_DYNAMIC_POLYMER
            if "composite" in sample_type:
                scope = MaterialScope.NANOCOMPOSITE_OR_FILLED
            elif "hydrogel" in sid.lower():
                scope = MaterialScope.HYDROGEL_OR_ORGANOGEL

            components: List[ComponentFeed] = []
            bond_set: List[DynamicBondType] = []

            for m in s.get("monomers", []) or s.get("constituents", []) or []:
                raw_name = str(m.get("abbreviation") or m.get("name") or "").strip()
                if not raw_name:
                    continue
                smi = (m.get("smiles") or "").strip() or None
                amt: Optional[float] = None
                unit: Optional[FeedUnit] = None
                if m.get("mole_fraction") is not None:
                    amt = float(m["mole_fraction"]) * 100.0 if float(m["mole_fraction"]) <= 1.0 else float(m["mole_fraction"])
                    unit = FeedUnit.MOL_PERCENT
                elif m.get("weight_fraction") is not None:
                    amt = float(m["weight_fraction"]) * 100.0 if float(m["weight_fraction"]) <= 1.0 else float(m["weight_fraction"])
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
                    role, bonds = _infer_role_and_bonds(raw_name, self.registry)
                    for b in bonds:
                        if b not in bond_set:
                            bond_set.append(b)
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
                bname = str(bc.get("name") or "").strip()
                if bname and any(k in bname.lower() for k in OOD_FILLER_KEYWORDS):
                    components.append(
                        ComponentFeed(
                            role=ComponentRole.FILLER_OR_NANOMATERIAL,
                            filler_name=bname,
                            amount=_parse_float(bc.get("weight_fraction") or bc.get("fraction")),
                            unit=FeedUnit.WT_PERCENT if (bc.get("weight_fraction") or bc.get("fraction")) is not None else None,
                        )
                    )

            # Group flat PolyReader PropertyObjects into TreatmentBranches
            branches_map: Dict[str, TreatmentBranch] = {}
            for p in s.get("properties", []) or []:
                pname = str(p.get("name") or p.get("property_name") or "")
                pmethod = str(p.get("method") or p.get("measurement_method") or "")
                pcond = str(p.get("condition") or p.get("conditions") or "")
                kind = _map_measurement_kind(pname, pmethod, pcond)
                val = _parse_float(p.get("value"))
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
                if isinstance(prov_raw, dict) and (prov_raw.get("source_location") or prov_raw.get("page_numbers")):
                    stype = str(prov_raw.get("source_type", "text")).lower()
                    mod = EvidenceModality.MAIN_TABLE if "table" in stype else (
                        EvidenceModality.SI_TEXT if "supp" in stype else EvidenceModality.MAIN_TEXT
                    )
                    prov = Provenance(
                        document=str(prov_raw.get("source_document") or "main"),
                        modality=mod,
                        location=str(prov_raw.get("source_location") or f"p.{prov_raw.get('page_numbers')}"),
                    )

                branches_map[bid].measurements.append(
                    Measurement(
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
