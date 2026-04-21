from __future__ import annotations

import pandas as pd

from extraction.models import DisasterEvent, SourceType


class BaseNormalizer:
    source_type: SourceType

    def normalize(self, df: pd.DataFrame) -> list[DisasterEvent]:
        raise NotImplementedError

    @staticmethod
    def minmax(series: pd.Series) -> pd.Series:
        lo, hi = series.min(), series.max()
        if hi == lo:
            return pd.Series([0.5] * len(series), index=series.index, dtype=float)
        return ((series - lo) / (hi - lo)).clip(0.0, 1.0)

    @staticmethod
    def generate_action(source_type: SourceType, severity: float) -> str:
        s = severity
        if source_type == SourceType.EARTHQUAKE:
            if s >= 70:
                return "Issue tsunami watch; activate emergency services"
            if s >= 40:
                return "Structural inspection recommended; prepare aftershock response"
            return "Monitor aftershocks; no immediate action required"
        if source_type == SourceType.FLOOD:
            if s >= 70:
                return "Immediate evacuation of flood plains; emergency dam inspection"
            if s >= 40:
                return "Issue flood warning; pre-position rescue boats"
            return "Monitor river levels; review drainage infrastructure"
        if source_type == SourceType.FIRE:
            if s >= 70:
                return "Mandatory evacuation within 50km radius"
            if s >= 40:
                return "Monitor air quality; prepare evacuation routes"
            return "Monitor fire perimeter updates"
        if source_type == SourceType.TSUNAMI:
            if s >= 70:
                return "Activate coastal evacuation immediately; sound tsunami sirens"
            if s >= 40:
                return "Issue tsunami advisory; move inland 2km"
            return "Monitor wave heights; no coastal action needed"
        if source_type == SourceType.NEWS:
            if s >= 70:
                return "Advise against all travel; activate consular emergency lines"
            if s >= 40:
                return "Issue travel advisory; monitor official statements"
            return "Monitor situation; standard travel precautions apply"
        return "Monitor situation"
