from datetime import datetime, timezone
from pathlib import Path

import os
from dotenv import load_dotenv

load_dotenv()

INGESTION_API_URL: str = os.getenv("INGESTION_API_URL", "http://localhost:8000")
DATA_DIR: Path = Path(os.getenv("DATA_DIR", "./data"))

TIMELINE_START = datetime(2000, 1, 1, tzinfo=timezone.utc)
TIMELINE_END = datetime(2020, 12, 31, 23, 59, 59, tzinfo=timezone.utc)

# CSV column aliases per dataset — maps our internal name → actual CSV column name
DATASET_COLUMNS = {
    "earthquake": {
        "path": DATA_DIR / "database.csv",
        "lat": "Latitude",
        "lon": "Longitude",
        "magnitude": "Magnitude",
        "source": "Source",   # no human-readable place column; use Source as fallback
        "date": "Date",
        "time": "Time",
    },
    "natural_disasters": {
        # Two CSVs from EM-DAT — both loaded and merged in the normalizer
        "path": DATA_DIR / "1900_2021_DISASTERS.xlsx - emdat data.csv",
        "path2": DATA_DIR / "1970-2021_DISASTERS.xlsx - emdat data.csv",
        "lat": "Latitude",
        "lon": "Longitude",
        "total_affected": "Total Affected",
        "total_damage": "Total Damages ('000 US$)",
        "disaster_type": "Disaster Type",
        "country": "Country",
        "location_name": "Location",
        "year": "Year",
        "month": "Start Month",
        "day": "Start Day",
    },
    "tsunami": {
        "path": DATA_DIR / "tsunamis-2023-09-11_22-13-51_ 0530 (2).csv",
        "lat": "Latitude",
        "lon": "Longitude",
        "wave_height": "MaximumNanWaterNanHeightNan(m)",
        "deaths": "Deaths",
        "country": "Country",
        "location_name": "LocationNanName",
        "year": "Year",
        "month": "Mo",
        "day": "Dy",
    },
    "news": {
        "path": DATA_DIR / "globalterrorismdb_0718dist.csv",
        "lat": "latitude",
        "lon": "longitude",
        "country": "country_txt",
        "city": "city",
        "description": "summary",
        "year": "iyear",
        "month": "imonth",
        "day": "iday",
    },
}
