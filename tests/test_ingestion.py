"""
Integration tests for the ingestion API.
Run with: pytest tests/
"""
import pytest
from datetime import datetime, timezone
from httpx import AsyncClient, ASGITransport

from ingestion.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


def _make_event(i: int, source_type: str = "earthquake") -> dict:
    return {
        "source_type": source_type,
        "location": {"lat": 35.0 + i * 0.01, "lon": 139.0 + i * 0.01, "name": f"Place {i}", "country": "Japan"},
        "severity": round(30 + i * 5, 2),
        "effective_severity": round(20 + i * 4, 2),
        "timestamp": f"2010-0{(i % 9) + 1}-15T12:00:00Z",
        "description": f"Test event {i}",
        "action": "Monitor situation",
    }


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_bulk_ingest_and_dedup(client):
    events = [_make_event(i) for i in range(10)]
    # 3 duplicates: repeat events 0, 1, 2
    duplicates = [_make_event(i) for i in range(3)]
    all_events = events + duplicates

    resp = await client.post("/events/bulk", json={"events": all_events, "source_label": "test"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["accepted"] == 10
    assert body["duplicates"] == 3
    assert body["errors"] == 0


@pytest.mark.asyncio
async def test_list_events(client):
    resp = await client.get("/events")
    assert resp.status_code == 200
    body = resp.json()
    assert "total" in body
    assert "events" in body
    assert body["total"] >= 10


@pytest.mark.asyncio
async def test_stats(client):
    resp = await client.get("/stats")
    assert resp.status_code == 200
    body = resp.json()
    assert "total_events" in body
    assert "by_type" in body
    assert "earthquake" in body["by_type"]
