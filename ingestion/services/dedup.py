import hashlib

from extraction.models import DisasterEvent


def compute_dedup_hash(event: DisasterEvent) -> str:
    lat = round(event.location.lat, 3)
    lon = round(event.location.lon, 3)
    ts_bucket = event.timestamp.strftime("%Y%m%d%H")
    raw = f"{event.source_type}{lat}{lon}{ts_bucket}"
    return hashlib.sha256(raw.encode()).hexdigest()
