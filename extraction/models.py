from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class SourceType(str, Enum):
    EARTHQUAKE = "earthquake"
    FLOOD = "flood"
    FIRE = "fire"
    TSUNAMI = "tsunami"
    NEWS = "news"


class Location(BaseModel):
    lat: float
    lon: float
    name: str = ""
    country: str = ""


class DisasterEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_type: SourceType
    location: Location
    severity: float = Field(..., ge=0, le=100)
    effective_severity: float = Field(default=0, ge=0, le=100)
    timestamp: datetime
    description: str = ""
    action: str = ""

    @field_validator("severity", "effective_severity")
    @classmethod
    def clamp_severity(cls, v: float) -> float:
        return max(0, min(100, round(v, 2)))


class BulkIngestRequest(BaseModel):
    events: list[DisasterEvent]
    source_label: Optional[str] = None


class BulkIngestResponse(BaseModel):
    accepted: int
    duplicates: int
    errors: int
    event_ids: list[str]
