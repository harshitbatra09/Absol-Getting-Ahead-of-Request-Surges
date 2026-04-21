from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from extraction.models import BulkIngestRequest, BulkIngestResponse, DisasterEvent, Location, SourceType

__all__ = [
    "DisasterEvent",
    "Location",
    "SourceType",
    "BulkIngestRequest",
    "BulkIngestResponse",
    "EventResponse",
    "EventListResponse",
    "TypeStats",
    "SeverityDistribution",
    "DateRange",
    "StatsResponse",
    "HealthResponse",
]


class EventResponse(BaseModel):
    id: str
    source_type: SourceType
    location: Location
    severity: float
    effective_severity: float
    timestamp: datetime
    description: str
    action: str
    ingested_at: Optional[datetime] = None


class EventListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    events: list[EventResponse]


class TypeStats(BaseModel):
    count: int
    avg_severity: float
    max_severity: float
    avg_effective_severity: float
    max_effective_severity: float


class SeverityDistribution(BaseModel):
    low_0_to_30: int
    medium_30_to_70: int
    high_70_to_100: int


class DateRange(BaseModel):
    earliest: Optional[datetime]
    latest: Optional[datetime]


class StatsResponse(BaseModel):
    total_events: int
    by_type: dict[str, TypeStats]
    severity_distribution: SeverityDistribution
    date_range: DateRange


class HealthResponse(BaseModel):
    status: str
    db: str
    event_count: int
