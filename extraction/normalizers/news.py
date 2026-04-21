from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from extraction.config import DATASET_COLUMNS, TIMELINE_END, TIMELINE_START
from extraction.loaders.csv_loader import load_csv
from extraction.models import DisasterEvent, Location, SourceType
from extraction.normalizers.base import BaseNormalizer

_C = DATASET_COLUMNS["news"]
_KEYWORDS_PATH = Path(__file__).parent.parent / "config" / "news_keywords.yaml"
_SEVERITY_MAP = {3: 90, 2: 60, 1: 30, 0: 10}


def _load_keywords() -> dict[str, list[str]]:
    with open(_KEYWORDS_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _tier(text: str, high: list, medium: list, low: list) -> int:
    t = text.lower()
    if any(kw in t for kw in high):
        return 3
    if any(kw in t for kw in medium):
        return 2
    if any(kw in t for kw in low):
        return 1
    return 0


class NewsNormalizer(BaseNormalizer):
    source_type = SourceType.NEWS

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        kw = _load_keywords()
        high, medium, low = kw.get("high", []), kw.get("medium", []), kw.get("low", [])

        df = df.copy()

        # Build timestamps vectorised
        year = pd.to_numeric(df[_C["year"]], errors="coerce")
        month = pd.to_numeric(df[_C["month"]], errors="coerce").fillna(1).clip(1, 12)
        day = pd.to_numeric(df[_C["day"]], errors="coerce").fillna(1).clip(1, 28)
        df["_ts"] = pd.to_datetime(dict(year=year, month=month, day=day), errors="coerce", utc=True)

        # Drop rows without a valid timestamp or coordinates
        df["_lat"] = pd.to_numeric(df[_C["lat"]], errors="coerce")
        df["_lon"] = pd.to_numeric(df[_C["lon"]], errors="coerce")
        df = df.dropna(subset=["_ts", "_lat", "_lon"])

        # Apply timeline filter
        df = df[(df["_ts"] >= TIMELINE_START) & (df["_ts"] <= TIMELINE_END)]

        # Vectorised severity: apply keyword tier on description column
        desc_col = _C.get("description", "")
        df["_desc"] = df[desc_col].fillna("").astype(str) if desc_col in df.columns else ""
        df["_severity"] = (
            df["_desc"]
            .apply(lambda t: _tier(t, high, medium, low))
            .map(_SEVERITY_MAP)
        )

        events: list[DisasterEvent] = []
        for record in df.to_dict("records"):
            sev = float(record["_severity"])
            events.append(
                DisasterEvent(
                    source_type=self.source_type,
                    location=Location(
                        lat=record["_lat"],
                        lon=record["_lon"],
                        name=str(record.get(_C["city"], "")),
                        country=str(record.get(_C["country"], "")),
                    ),
                    severity=sev,
                    timestamp=record["_ts"].to_pydatetime(),
                    description=str(record["_desc"])[:500],
                    action=self.generate_action(self.source_type, sev),
                )
            )
        return events


def load_and_normalize() -> list[DisasterEvent]:
    df = load_csv(_C["path"])
    return NewsNormalizer().normalize(df)
