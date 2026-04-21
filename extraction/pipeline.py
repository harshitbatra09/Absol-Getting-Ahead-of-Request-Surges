from __future__ import annotations

import httpx

from extraction.config import INGESTION_API_URL
from extraction.models import BulkIngestRequest, BulkIngestResponse, DisasterEvent, SourceType
from extraction.normalizers import earthquake, flood, fire, tsunami, news
from extraction.user_impact import apply_user_impact

_LOADERS = {
    SourceType.EARTHQUAKE: earthquake.load_and_normalize,
    SourceType.FLOOD: flood.load_and_normalize,
    SourceType.FIRE: fire.load_and_normalize,
    SourceType.TSUNAMI: tsunami.load_and_normalize,
    SourceType.NEWS: news.load_and_normalize,
}

BATCH_SIZE = 500


def run_pipeline(
    source_types: list[SourceType],
    dry_run: bool = False,
) -> dict[str, BulkIngestResponse | list[DisasterEvent]]:
    results = {}

    for source_type in source_types:
        loader = _LOADERS.get(source_type)
        if loader is None:
            print(f"[{source_type}] No loader found, skipping")
            continue

        print(f"[{source_type}] Loading and normalizing...")
        events = loader()
        print(f"[{source_type}] {len(events)} events after normalization")
        events = apply_user_impact(events)
        print(f"[{source_type}] user impact applied")

        if dry_run:
            results[source_type.value] = events
            for e in events[:3]:
                print(f"  Sample: {e.model_dump_json(indent=2)}")
            continue

        total_accepted = total_duplicates = total_errors = 0
        all_ids: list[str] = []

        for i in range(0, len(events), BATCH_SIZE):
            batch = events[i : i + BATCH_SIZE]
            req = BulkIngestRequest(events=batch, source_label=f"{source_type.value}_batch_{i}")
            resp = _post_batch(req)
            total_accepted += resp.accepted
            total_duplicates += resp.duplicates
            total_errors += resp.errors
            all_ids.extend(resp.event_ids)
            print(
                f"  Batch {i // BATCH_SIZE + 1}: accepted={resp.accepted} "
                f"duplicates={resp.duplicates} errors={resp.errors}"
            )

        results[source_type.value] = BulkIngestResponse(
            accepted=total_accepted,
            duplicates=total_duplicates,
            errors=total_errors,
            event_ids=all_ids,
        )
        print(
            f"[{source_type}] Done — accepted={total_accepted} "
            f"duplicates={total_duplicates} errors={total_errors}"
        )

    return results


def _post_batch(req: BulkIngestRequest) -> BulkIngestResponse:
    url = f"{INGESTION_API_URL}/events/bulk"
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url, content=req.model_dump_json(), headers={"Content-Type": "application/json"})
        resp.raise_for_status()
        return BulkIngestResponse(**resp.json())
