"""Conservative conversion to the canonical dimension encoded by MeasurementKind."""

from math import isfinite
from .schema import Measurement, FeedUnit

# Keep SI prefix case. A millipascal is not a megapascal.
SCALES = {
    "MPa": {"MPa": 1, "GPa": 1000, "kPa": 0.001, "Pa": 1e-6, "N/mm2": 1},
    "pct": {"%": 1, "percent": 1, "pct": 1, "fraction": 100},
    "MJ_m3": {"MJ/m3": 1, "MJm-3": 1, "kJ/m3": 0.001, "J/m3": 1e-6, "J/cm3": 1},
    "kJ_mol": {"kJ/mol": 1, "kJmol-1": 1, "J/mol": 0.001, "Jmol-1": 0.001},
    "mol_cm3": {"mol/cm3": 1, "molcm-3": 1, "mol/m3": 1e-6, "mol/L": 0.001},
}


def canonical_value(m: Measurement) -> float | None:
    if not isfinite(m.value):
        return None
    u = m.unit.strip().translate(str.maketrans("²³⁻¹−", "23-1-"))
    u = "".join(u.split()).replace("^", "").replace("·", "")
    if m.kind.value.endswith("_C"):
        if u == "K":
            return m.value - 273.15
        return m.value if u in {"C", "°C", "℃", "degC"} else None
    for suffix, scales in SCALES.items():
        if m.kind.value.endswith("_" + suffix):
            if u not in scales:
                return None
            value = m.value * scales[u]
            return value if isfinite(value) else None
    return None


# Small absolute floors for rounded amounts, in each reported unit.
FEED_ATOL = {
    FeedUnit.MOL_RATIO: 0.0005,
    FeedUnit.MMOL: 0.005,
    FeedUnit.MASS_G: 0.0005,
    FeedUnit.WT_PERCENT: 0.05,
    FeedUnit.MOL_PERCENT: 0.05,
    FeedUnit.PHR: 0.01,
}
