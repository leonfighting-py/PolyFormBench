"""Trusted numeric policy. Prediction provenance never selects a wider tolerance."""

from math import isclose, isfinite

from .schema import EvidenceModality

CURRENT_SCORER = "0.4.2"
LEGACY_SCORERS = ("0.4.0", "0.4.1")

# Explicitly approximate temperature statements, in canonical degrees Celsius.
# Values are provisional development bounds. Do not parse "~" from a shared quote.
APPROXIMATE = {
    ("PMC11851271", sid, "pristine", "Tg_DSC_C"): 2.5 for sid in ("D10A0WPU", "D8A2WPU", "D6A4WPU")
}
APPROXIMATE.update(
    {
        ("PMC11280686", "EPU-DA", "pristine", "Tg_DSC_C"): 2.5,
        ("PMC9347211", "HM-PU1", "pristine", "Td_5pct_C"): 2.5,
        ("PMC7604760", "PUE-4", "pristine", "Td_5pct_C"): 2.5,
        ("PMC11701728", "PICB1.0PU", "pristine", "Tg_DSC_C"): 2.5,
        ("PMC11701728", "PICB1.0PU", "pristine", "Td_5pct_C"): 2.5,
    }
)
# A digitized reference must have its own uncertainty from calibration in canonical units.
# No digitized chart targets in the v0.4.1 input set.
CHART_BOUNDS = {}


def absolute_bound(pid, form, branch, reference):
    key = (pid, form.sample_id, branch.branch_id, reference.kind.value)
    modality = reference.provenance.modality if reference.provenance else None
    if modality in (EvidenceModality.MAIN_CHART_FIGURE, EvidenceModality.SI_FIGURE):
        bound = CHART_BOUNDS.get(key)
        if bound is None or not isfinite(bound) or bound <= 0:
            raise ValueError(f"Uncalibrated chart reference {key}")
        return bound
    return APPROXIMATE.get(key, 0.0) if modality == EvidenceModality.MAIN_TEXT else 0.0


def equivalent(a, b, bound=0.0):
    """Only accommodate floating point noise after normalization, unless curated."""
    if a is None or b is None:
        return a is b
    if not isfinite(a) or not isfinite(b):
        return False
    return isclose(a, b, rel_tol=1e-12, abs_tol=max(bound, 1e-12))


def duration_equal(predicted, reported):
    # Explicit hour encodings of 5, 8, 10, 20, and 1460 minute treatments.
    # Do not grant a duration tolerance that grows with the experiment.
    minutes = {0.0833: 5, 0.1333: 8, 0.1667: 10, 0.333: 20, 0.3333: 20, 24.33: 1460}

    def hours(value):
        return minutes[value] / 60 if value in minutes else value

    return equivalent(hours(predicted), hours(reported))
