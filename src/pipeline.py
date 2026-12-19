"""Pipeline: python -m src.pipeline 2026-11-01 [2026-11-07]  (backfill: bir gün və ya aralıq)."""
import logging
import sys
from datetime import date, timedelta

from src.extract import extract
from src.load import upsert_gold
from src.log_setup import setup_logging
from src.transform import to_gold, to_silver

log = logging.getLogger("w4.pipeline")


def run(day: str) -> int:
    bronze = extract(day)
    silver = to_silver(bronze, day)
    return upsert_gold(to_gold(silver), day)


def main(argv: list[str]) -> None:
    if not argv:
        sys.exit("istifadə: python -m src.pipeline YYYY-MM-DD [YYYY-MM-DD]")
    start = date.fromisoformat(argv[0])
    end = date.fromisoformat(argv[1]) if len(argv) > 1 else start
    setup_logging()
    log.info("RUN_START from=%s to=%s", start, end)
    day = start
    while day <= end:
        run(day.isoformat())
        day += timedelta(days=1)
    log.info("RUN_END from=%s to=%s", start, end)


if __name__ == "__main__":
    main(sys.argv[1:])
