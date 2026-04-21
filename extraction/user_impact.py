"""
Computes user impact score for each disaster event based on proximity to
synthetic policyholder locations.

Distance-weighted exposure:
  exposure = Σ(policy_count × e^(-dist / radius))

Normalized against the max exposure any single event could theoretically achieve
(computed once at load time by checking the best possible event location).

Final effective severity (0-100 scale):
  effective_severity = severity × (floor + weight × user_impact)
  Per-type floor/weight: earthquake 0.35/0.65, others 0.20/0.80.
  Zero policyholders → floor% of physical severity.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import pandas as pd

from extraction.models import DisasterEvent
from extraction.normalizers.base import BaseNormalizer

_POLICYHOLDERS_PATH = Path(__file__).parent.parent / "data" / "policyholders.csv"

# Impact radius (km) — how far the disaster type reaches policyholders
_RADIUS_KM = {
    "earthquake": 550,
    "tsunami":    300,
    "flood":      150,
    "fire":       100,
    "news":       300,
}


@lru_cache(maxsize=1)
def _load_policyholders() -> list[dict]:
    df = pd.read_csv(_POLICYHOLDERS_PATH)
    return df.to_dict("records")


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return r * 2 * math.asin(math.sqrt(a))


def _weighted_exposure(lat: float, lon: float, radius: float, policyholders: list[dict]) -> float:
    """Gaussian-decay weighted sum of policies within radius."""
    sigma = radius / 2  # 1 sigma = half the radius
    total = 0.0
    for p in policyholders:
        dist = _haversine_km(lat, lon, p["lat"], p["lon"])
        if dist <= radius:
            total += p["policy_count"] * math.exp(-(dist ** 2) / (2 * sigma ** 2))
    return total


@lru_cache(maxsize=5)
def _max_exposure(radius: float) -> float:
    """Max possible exposure: best-case event sitting exactly on the largest policy city."""
    policyholders = _load_policyholders()
    max_exp = max(
        _weighted_exposure(p["lat"], p["lon"], radius, policyholders)
        for p in policyholders
    )
    return max_exp if max_exp > 0 else 1.0


def compute_user_impact(event: DisasterEvent) -> float:
    """
    Returns 0.0–1.0.
    1.0 means the event is sitting right on top of the densest policy cluster.
    0.0 means no policyholders within the impact radius.
    """
    policyholders = _load_policyholders()
    radius = _RADIUS_KM.get(event.source_type.value, 200)
    exposure = _weighted_exposure(event.location.lat, event.location.lon, radius, policyholders)
    return round(min(1.0, exposure / _max_exposure(radius)), 4)


# Per-type floor and weight for effective_severity formula:
#   effective_severity = severity × (floor + weight × user_impact)
# Earthquakes have a higher floor because seismic waves cause widespread
# economic disruption (supply chain, infrastructure) beyond direct policyholder proximity.
_IMPACT_WEIGHTS = {
    "earthquake": (0.40, 0.60),
    "tsunami":    (0.20, 0.80),
    "flood":      (0.20, 0.80),
    "fire":       (0.20, 0.80),
    "news":       (0.20, 0.80),
}


def apply_user_impact(events: list[DisasterEvent]) -> list[DisasterEvent]:
    """
    Computes effective_severity from physical severity and policyholder exposure.

    effective_severity = severity × (floor + weight × user_impact)
      - Per-type floor/weight (earthquake: 0.35/0.65, others: 0.20/0.80)
      - Zero policyholders: floor% of physical severity
      - Full exposure: 100% of physical severity

    Priority labels (based on effective_severity, 0-100 scale):
      CRITICAL  >= 60
      HIGH      >= 40
      MEDIUM    >= 20
      LOW        < 20

    Actions are regenerated based on effective_severity.
    """
    updated = []
    for event in events:
        user_impact = compute_user_impact(event)
        floor, weight = _IMPACT_WEIGHTS.get(event.source_type.value, (0.20, 0.80))
        eff_sev = round(event.severity * (floor + weight * user_impact), 2)
        eff_sev = max(0, min(100, eff_sev))
        if eff_sev >= 60:
            priority = "CRITICAL"
        elif eff_sev >= 40:
            priority = "HIGH"
        elif eff_sev >= 20:
            priority = "MEDIUM"
        else:
            priority = "LOW"
        impact_pct = f"{user_impact:.0%}"
        action = BaseNormalizer.generate_action(event.source_type, eff_sev)
        updated.append(
            event.model_copy(update={
                "effective_severity": eff_sev,
                "action": action,
                "description": event.description + f" | Policy exposure: {impact_pct} | Priority: {priority}",
            })
        )
    return updated
