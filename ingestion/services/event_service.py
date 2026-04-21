from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from extraction.models import BulkIngestRequest, BulkIngestResponse, DisasterEvent, SourceType
from ingestion.models.orm import DisasterEventORM
from ingestion.services.dedup import compute_dedup_hash


async def bulk_ingest(req: BulkIngestRequest, db: AsyncSession) -> BulkIngestResponse:
    # Compute hashes for all incoming events
    hashes = {compute_dedup_hash(e): e for e in req.events}

    # Single query to find which hashes already exist
    existing = set(
        (await db.execute(
            select(DisasterEventORM.dedup_hash).where(
                DisasterEventORM.dedup_hash.in_(list(hashes.keys()))
            )
        )).scalars().all()
    )

    duplicates = len(existing)
    new_events = [e for h, e in hashes.items() if h not in existing]
    errors = 0
    accepted_ids: list[str] = []

    if new_events:
        orm_objs = [
            DisasterEventORM(
                id=e.id,
                source_type=e.source_type.value,
                lat=e.location.lat,
                lon=e.location.lon,
                location_name=e.location.name,
                country=e.location.country,
                severity=e.severity,
                effective_severity=e.effective_severity,
                timestamp=e.timestamp,
                description=e.description,
                action=e.action,
                dedup_hash=compute_dedup_hash(e),
            )
            for e in new_events
        ]
        try:
            db.add_all(orm_objs)
            await db.commit()
            accepted_ids = [e.id for e in new_events]
        except Exception:
            await db.rollback()
            errors = len(new_events)

    return BulkIngestResponse(
        accepted=len(accepted_ids),
        duplicates=duplicates,
        errors=errors,
        event_ids=accepted_ids,
    )


async def query_events(
    db: AsyncSession,
    types: Optional[list[str]],
    date_from: Optional[datetime],
    date_to: Optional[datetime],
    severity_min: float,
    severity_max: float,
    effective_severity_min: float,
    effective_severity_max: float,
    country: Optional[str],
    limit: int,
    offset: int,
) -> tuple[int, list[DisasterEventORM]]:
    stmt = select(DisasterEventORM)

    if types:
        stmt = stmt.where(DisasterEventORM.source_type.in_(types))
    if date_from:
        stmt = stmt.where(DisasterEventORM.timestamp >= date_from)
    if date_to:
        stmt = stmt.where(DisasterEventORM.timestamp <= date_to)
    stmt = stmt.where(DisasterEventORM.severity >= severity_min)
    stmt = stmt.where(DisasterEventORM.severity <= severity_max)
    stmt = stmt.where(DisasterEventORM.effective_severity >= effective_severity_min)
    stmt = stmt.where(DisasterEventORM.effective_severity <= effective_severity_max)
    if country:
        stmt = stmt.where(DisasterEventORM.country.ilike(f"%{country}%"))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = stmt.order_by(DisasterEventORM.timestamp.desc()).limit(limit).offset(offset)
    rows = (await db.execute(stmt)).scalars().all()
    return total, list(rows)


async def get_stats(
    db: AsyncSession,
    date_from: Optional[datetime],
    date_to: Optional[datetime],
) -> dict:
    stmt = select(DisasterEventORM)
    if date_from:
        stmt = stmt.where(DisasterEventORM.timestamp >= date_from)
    if date_to:
        stmt = stmt.where(DisasterEventORM.timestamp <= date_to)

    rows = (await db.execute(stmt)).scalars().all()

    by_type: dict[str, dict] = {}
    low = medium = high = 0
    earliest = latest = None

    for row in rows:
        t = row.source_type
        if t not in by_type:
            by_type[t] = {
                "count": 0,
                "total_severity": 0.0,
                "max_severity": 0.0,
                "total_effective_severity": 0.0,
                "max_effective_severity": 0.0,
            }
        by_type[t]["count"] += 1
        by_type[t]["total_severity"] += row.severity
        by_type[t]["max_severity"] = max(by_type[t]["max_severity"], row.severity)
        by_type[t]["total_effective_severity"] += row.effective_severity
        by_type[t]["max_effective_severity"] = max(by_type[t]["max_effective_severity"], row.effective_severity)

        if row.effective_severity < 30:
            low += 1
        elif row.effective_severity < 70:
            medium += 1
        else:
            high += 1

        ts = row.timestamp
        if earliest is None or ts < earliest:
            earliest = ts
        if latest is None or ts > latest:
            latest = ts

    by_type_out = {
        t: {
            "count": v["count"],
            "avg_severity": round(v["total_severity"] / v["count"], 2) if v["count"] else 0.0,
            "max_severity": round(v["max_severity"], 2),
            "avg_effective_severity": round(v["total_effective_severity"] / v["count"], 2) if v["count"] else 0.0,
            "max_effective_severity": round(v["max_effective_severity"], 2),
        }
        for t, v in by_type.items()
    }

    return {
        "total_events": len(rows),
        "by_type": by_type_out,
        "severity_distribution": {
            "low_0_to_30": low,
            "medium_30_to_70": medium,
            "high_70_to_100": high,
        },
        "date_range": {"earliest": earliest, "latest": latest},
    }
