"""
CLI entry point for the extraction pipeline.

Usage:
    python -m extraction.run_extraction --types earthquake flood fire tsunami news
    python -m extraction.run_extraction --types earthquake --dry-run
"""
import argparse
import sys

from extraction.models import SourceType
from extraction.pipeline import run_pipeline

_ALL_TYPES = [t.value for t in SourceType]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run disaster event extraction pipeline")
    parser.add_argument(
        "--types",
        nargs="+",
        choices=_ALL_TYPES,
        default=_ALL_TYPES,
        help="Disaster types to extract (default: all)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Normalize and print samples without posting to ingestion API",
    )
    args = parser.parse_args()

    source_types = [SourceType(t) for t in args.types]
    print(f"Running extraction for: {[t.value for t in source_types]}")
    if args.dry_run:
        print("DRY RUN — no data will be sent to ingestion API\n")

    run_pipeline(source_types, dry_run=args.dry_run)
    print("\nExtraction complete.")


if __name__ == "__main__":
    main()
