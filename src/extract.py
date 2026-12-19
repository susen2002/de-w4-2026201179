"""Extract: bütün səhifələri generatorla oxuyub xam cavabı bronze qatına yazır."""
import json
import logging
from collections.abc import Iterator
from pathlib import Path

from src.config import settings
from src.retry import get_with_retry

log = logging.getLogger("w4.extract")


def fetch_pages(day: str) -> Iterator[tuple[int, dict]]:
    page = 1
    while True:
        payload = get_with_retry(
            settings.api_url, params={"date": day, "page": page, "per_page": settings.per_page}
        )
        items = payload.get("items", [])
        if not items:
            return
        yield page, payload
        if len(items) < settings.per_page:  # son (natamam) səhifə
            return
        page += 1


def extract(day: str) -> str:
    """bronze/<tarix>/page_<n>.json yazır, qovluq yolunu qaytarır (XCom üçün data yox, yol)."""
    out = settings.bronze_dir / day
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.glob("page_*.json"):  # təkrar işə salma: köhnə səhifələri təmizlə
        stale.unlink()
    n_pages = n_rows = 0
    log.info("EXTRACT start day=%s", day)
    for page, payload in fetch_pages(day):
        tmp = out / f"page_{page}.json.tmp"
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(out / f"page_{page}.json")  # atomik: yarımçıq fayl qalmır
        n_pages += 1
        n_rows += len(payload["items"])
    log.info("EXTRACT done day=%s pages=%d rows=%d", day, n_pages, n_rows)
    return str(out)
