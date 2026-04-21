from __future__ import annotations

import numpy as np
import pandas as pd

from extraction.config import DATASET_COLUMNS, TIMELINE_END, TIMELINE_START
from extraction.loaders.csv_loader import load_csv
from extraction.models import DisasterEvent, Location, SourceType
from extraction.normalizers.base import BaseNormalizer

_C = DATASET_COLUMNS["earthquake"]

_DEPTH_FACTOR = [
    (30,  1.00),  # shallow  — maximum surface damage
    (70,  0.85),  # intermediate
    (300, 0.65),  # deep
    (float("inf"), 0.45),  # very deep — still trackable, reduced surface impact
]


def _depth_modifier(depth: float) -> float:
    for threshold, factor in _DEPTH_FACTOR:
        if depth <= threshold:
            return factor
    return 0.2


class EarthquakeNormalizer(BaseNormalizer):
    source_type = SourceType.EARTHQUAKE

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        df = df.copy()
        df["_ts"] = pd.to_datetime(
            df[_C["date"]].astype(str) + " " + df[_C["time"]].astype(str),
            errors="coerce",
            utc=True,
        )
        df["_mag"] = pd.to_numeric(df[_C["magnitude"]], errors="coerce")
        df["_depth"] = pd.to_numeric(df["Depth"], errors="coerce").fillna(70)
        df = df.dropna(subset=["_ts", _C["lat"], _C["lon"], "_mag"])
        df = df[(df["_ts"] >= TIMELINE_START) & (df["_ts"] <= TIMELINE_END)]

        # Piecewise scale anchored at M7.0 = 0.70 (major earthquake threshold).
        # Below M7.0: linear 0 → 0.70  (M5.5→0.0, M6.0→0.23, M6.5→0.47, M7.0→0.70)
        # Above M7.0: linear 0.70 → 1.0 (M8.0→0.84, M9.0→0.98, M9.1→1.0)
        mag_min = df["_mag"].min()   # 5.5 in USGS significant events
        mag_max = df["_mag"].max()   # 9.1
        ANCHOR_MAG, ANCHOR_SEV = 7.0, 0.70

        below = (df["_mag"] <= ANCHOR_MAG)
        df["_mag_norm"] = 0.0
        df.loc[below, "_mag_norm"] = (
            ANCHOR_SEV * (df.loc[below, "_mag"] - mag_min) / (ANCHOR_MAG - mag_min)
        )
        df.loc[~below, "_mag_norm"] = (
            ANCHOR_SEV + (1.0 - ANCHOR_SEV) * (df.loc[~below, "_mag"] - ANCHOR_MAG) / (mag_max - ANCHOR_MAG)
        )
        df["_mag_norm"] = df["_mag_norm"].clip(0.20, 1.0)

        events: list[DisasterEvent] = []
        for record in df.to_dict("records"):
            depth_mod = _depth_modifier(float(record["_depth"]))
            sev = round(float(record["_mag_norm"]) * depth_mod * 100, 2)
            sev = max(0, min(100, sev))
            mag = round(float(record["_mag"]), 1)
            events.append(
                DisasterEvent(
                    source_type=self.source_type,
                    location=Location(
                        lat=float(record[_C["lat"]]),
                        lon=float(record[_C["lon"]]),
                        name=str(record.get(_C["source"], "")),
                        country="",
                    ),
                    severity=sev,
                    timestamp=record["_ts"].to_pydatetime(),
                    description=f"M{mag} earthquake at {record['_depth']:.0f}km depth ({record.get(_C['source'], '')})",
                    action=self.generate_action(self.source_type, sev),
                )
            )
        return events


def load_and_normalize() -> list[DisasterEvent]:
    df = load_csv(_C["path"])
    return EarthquakeNormalizer().normalize(df)
