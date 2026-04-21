from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from extraction.models import BulkIngestRequest, BulkIngestResponse
from ingestion.dependencies import get_db
from ingestion.models.schemas import EventListResponse, EventResponse, Location, SourceType
from ingestion.services.event_service import query_events, bulk_ingest

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/bulk", response_model=BulkIngestResponse)
async def ingest_bulk(req: BulkIngestRequest, db: AsyncSession = Depends(get_db)):
    return await bulk_ingest(req, db)


@router.get("", response_model=EventListResponse)
async def list_events(
    type: Optional[list[str]] = Query(default=None),
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    severity_min: float = Query(default=0, ge=0, le=100),
    severity_max: float = Query(default=100, ge=0, le=100),
    effective_severity_min: float = Query(default=0, ge=0, le=100),
    effective_severity_max: float = Query(default=100, ge=0, le=100),
    country: Optional[str] = Query(default=None),
    limit: int = Query(default=500, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    total, rows = await query_events(
        db, type, date_from, date_to, severity_min, severity_max,
        effective_severity_min, effective_severity_max, country, limit, offset
    )
    events = [
        EventResponse(
            id=r.id,
            source_type=SourceType(r.source_type),
            location=Location(lat=r.lat, lon=r.lon, name=r.location_name, country=r.country),
            severity=r.severity,
            effective_severity=r.effective_severity,
            timestamp=r.timestamp,
            description=r.description,
            action=r.action,
            ingested_at=r.ingested_at,
        )
        for r in rows
    ]
    return EventListResponse(total=total, limit=limit, offset=offset, events=events)
