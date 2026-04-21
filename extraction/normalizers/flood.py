from __future__ import annotations

import numpy as np
import pandas as pd

from extraction.config import DATASET_COLUMNS, TIMELINE_END, TIMELINE_START
from extraction.loaders.csv_loader import load_csv
from extraction.models import DisasterEvent, Location, SourceType
from extraction.normalizers.base import BaseNormalizer

_C = DATASET_COLUMNS["natural_disasters"]


class FloodNormalizer(BaseNormalizer):
    source_type = SourceType.FLOOD

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        df = df[df[_C["disaster_type"]].str.lower().str.contains("flood", na=False)].copy()
        df = _build_timestamp(df)
        df = df[(df["_ts"] >= TIMELINE_START) & (df["_ts"] <= TIMELINE_END)]

        affected = pd.to_numeric(df[_C["total_affected"]], errors="coerce").fillna(0)
        damage = pd.to_numeric(df[_C["total_damage"]], errors="coerce").fillna(0)
        severity_raw = np.log1p(affected)
        fallback_mask = severity_raw == 0
        severity_raw[fallback_mask] = np.log1p(damage[fallback_mask])
        df["_severity"] = self.minmax(severity_raw).values

        return _rows_to_events(df, self.source_type, self.generate_action)


def load_and_normalize() -> list[DisasterEvent]:
    df = _load_merged()
    return FloodNormalizer().normalize(df)


def _load_merged() -> pd.DataFrame:
    df1 = load_csv(_C["path"])
    df2 = load_csv(_C["path2"])
    combined = pd.concat([df1, df2], ignore_index=True)
    # Dedup on key fields so overlapping rows between the two files don't double-count
    dedup_cols = [_C["year"], _C["disaster_type"], _C["country"], _C["location_name"]]
    existing = [c for c in dedup_cols if c in combined.columns]
    return combined.drop_duplicates(subset=existing).reset_index(drop=True)


def _build_timestamp(df: pd.DataFrame) -> pd.DataFrame:
    year = pd.to_numeric(df[_C["year"]], errors="coerce")
    month = pd.to_numeric(df[_C["month"]], errors="coerce").fillna(1).clip(1, 12)
    day = pd.to_numeric(df[_C["day"]], errors="coerce").fillna(1).clip(1, 28)
    df = df.copy()
    df["_ts"] = pd.to_datetime(
        dict(year=year, month=month, day=day), errors="coerce", utc=True
    )
    return df.dropna(subset=["_ts"])


def _rows_to_events(df: pd.DataFrame, source_type: SourceType, action_fn) -> list[DisasterEvent]:
    df = df.copy()
    df["_lat"] = pd.to_numeric(df[_C["lat"]], errors="coerce")
    df["_lon"] = pd.to_numeric(df[_C["lon"]], errors="coerce")
    df = df.dropna(subset=["_lat", "_lon"])

    events: list[DisasterEvent] = []
    for record in df.to_dict("records"):
        sev = round(float(record["_severity"]) * 100, 2)
        country = str(record.get(_C["country"], ""))
        events.append(
            DisasterEvent(
                source_type=source_type,
                location=Location(
                    lat=record["_lat"],
                    lon=record["_lon"],
                    name=str(record.get(_C["location_name"], "")),
                    country=country,
                ),
                severity=sev,
                timestamp=record["_ts"].to_pydatetime(),
                description=f"{source_type.value.capitalize()} event in {country}",
                action=action_fn(source_type, sev),
            )
        )
    return events
