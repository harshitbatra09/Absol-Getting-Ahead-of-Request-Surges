from __future__ import annotations

import numpy as np
import pandas as pd

from extraction.config import DATASET_COLUMNS, TIMELINE_END, TIMELINE_START
from extraction.models import DisasterEvent, Location, SourceType
from extraction.normalizers.base import BaseNormalizer
from extraction.normalizers.flood import _build_timestamp, _load_merged

_C = DATASET_COLUMNS["natural_disasters"]

# Country centroids for fire events that lack lat/lon (all EM-DAT wildfire rows)
_COUNTRY_CENTROIDS: dict[str, tuple[float, float]] = {
    "Australia": (-25.27, 133.78),
    "Canada": (56.13, -106.35),
    "United States of America": (37.09, -95.71),
    "USA": (37.09, -95.71),
    "France": (46.23, 2.21),
    "Portugal": (39.40, -8.22),
    "Spain": (40.46, -3.75),
    "Greece": (39.07, 21.82),
    "Russia": (61.52, 105.32),
    "Brazil": (-14.24, -51.93),
    "Indonesia": (-0.79, 113.92),
    "China": (35.86, 104.20),
    "South Africa": (-30.56, 22.94),
    "Algeria": (28.03, 1.66),
    "Chile": (-35.68, -71.54),
    "Bolivia (Plurinational State of)": (-16.29, -63.59),
    "Italy": (41.87, 12.57),
    "Sweden": (60.13, 18.64),
    "Turkey": (38.96, 35.24),
    "Mexico": (23.63, -102.55),
}


class FireNormalizer(BaseNormalizer):
    source_type = SourceType.FIRE

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        df = df[df[_C["disaster_type"]].str.lower().str.contains("wildfire", na=False)].copy()
        df = _build_timestamp(df)
        df = df[(df["_ts"] >= TIMELINE_START) & (df["_ts"] <= TIMELINE_END)]

        affected = pd.to_numeric(df[_C["total_affected"]], errors="coerce").fillna(0)
        damage = pd.to_numeric(df[_C["total_damage"]], errors="coerce").fillna(0)
        severity_raw = np.log1p(affected)
        fallback_mask = severity_raw == 0
        severity_raw[fallback_mask] = np.log1p(damage[fallback_mask])
        df["_severity"] = self.minmax(severity_raw).values

        events: list[DisasterEvent] = []
        for record in df.to_dict("records"):
            lat = record.get(_C["lat"])
            lon = record.get(_C["lon"])
            country = str(record.get(_C["country"], ""))

            try:
                lat = float(lat)
                lon = float(lon)
                if pd.isna(lat) or pd.isna(lon):
                    raise ValueError
            except (TypeError, ValueError):
                coords = _COUNTRY_CENTROIDS.get(country)
                if coords is None:
                    continue
                lat, lon = coords

            sev = round(float(record["_severity"]) * 100, 2)
            events.append(
                DisasterEvent(
                    source_type=self.source_type,
                    location=Location(
                        lat=lat,
                        lon=lon,
                        name=str(record.get(_C["location_name"], "")),
                        country=country,
                    ),
                    severity=sev,
                    timestamp=record["_ts"].to_pydatetime(),
                    description=f"Wildfire in {country}",
                    action=self.generate_action(self.source_type, sev),
                )
            )
        return events


def load_and_normalize() -> list[DisasterEvent]:
    df = _load_merged()
    return FireNormalizer().normalize(df)
