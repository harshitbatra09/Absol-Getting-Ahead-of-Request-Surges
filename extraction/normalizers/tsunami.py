from __future__ import annotations

import numpy as np
import pandas as pd

from extraction.config import DATASET_COLUMNS, TIMELINE_END, TIMELINE_START
from extraction.loaders.csv_loader import load_csv
from extraction.models import DisasterEvent, Location, SourceType
from extraction.normalizers.base import BaseNormalizer

_C = DATASET_COLUMNS["tsunami"]


class TsunamiNormalizer(BaseNormalizer):
    source_type = SourceType.TSUNAMI

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        df = df.copy()
        year = pd.to_numeric(df[_C["year"]], errors="coerce")
        month = pd.to_numeric(df[_C["month"]], errors="coerce").fillna(1).clip(1, 12)
        day = pd.to_numeric(df[_C["day"]], errors="coerce").fillna(1).clip(1, 28)
        df["_ts"] = pd.to_datetime(
            dict(year=year, month=month, day=day), errors="coerce", utc=True
        )
        df = df.dropna(subset=["_ts"])
        df = df[(df["_ts"] >= TIMELINE_START) & (df["_ts"] <= TIMELINE_END)]

        wave_h = pd.to_numeric(df[_C["wave_height"]], errors="coerce").fillna(0)
        deaths = pd.to_numeric(df[_C["deaths"]], errors="coerce").fillna(0)

        # log1p before min-max prevents extreme outliers (524m) from crushing
        # all other values to near-zero
        severity_raw = np.log1p(wave_h)
        fallback_mask = severity_raw == 0
        severity_raw[fallback_mask] = np.log1p(deaths[fallback_mask])
        df["_severity"] = self.minmax(severity_raw).values

        df["_lat"] = pd.to_numeric(df[_C["lat"]], errors="coerce")
        df["_lon"] = pd.to_numeric(df[_C["lon"]], errors="coerce")
        df = df.dropna(subset=["_lat", "_lon"])

        events: list[DisasterEvent] = []
        for record in df.to_dict("records"):
            sev = round(float(record["_severity"]) * 100, 2)
            wave = record.get(_C["wave_height"], "N/A")
            events.append(
                DisasterEvent(
                    source_type=self.source_type,
                    location=Location(
                        lat=record["_lat"],
                        lon=record["_lon"],
                        name=str(record.get(_C["location_name"], "")),
                        country=str(record.get(_C["country"], "")),
                    ),
                    severity=sev,
                    timestamp=record["_ts"].to_pydatetime(),
                    description=f"Tsunami in {record.get(_C['country'], '')} - max wave {wave}m",
                    action=self.generate_action(self.source_type, sev),
                )
            )
        return events


def load_and_normalize() -> list[DisasterEvent]:
    df = load_csv(_C["path"])
    return TsunamiNormalizer().normalize(df)
