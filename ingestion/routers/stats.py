from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ingestion.dependencies import get_db
from ingestion.models.orm import DisasterEventORM
from ingestion.models.schemas import HealthResponse, StatsResponse
from ingestion.services.event_service import get_stats

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=StatsResponse)
async def stats(
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await get_stats(db, date_from, date_to)


@router.get("/health", response_model=HealthResponse)
async def health(db: AsyncSession = Depends(get_db)):
    try:
        count = (await db.execute(select(func.count()).select_from(DisasterEventORM))).scalar_one()
        return HealthResponse(status="ok", db="connected", event_count=count)
    except Exception:
        return HealthResponse(status="ok", db="error", event_count=0)
