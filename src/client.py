import logging
import random
import time
from typing import Iterator, Dict, Any
import requests
from src.config import settings

log = logging.getLogger("pipeline.client")
RETRYABLE = {429, 500, 502, 503, 504}

def get_json_with_retry(params: Dict[str, Any]) -> Dict[str, Any]:
    for attempt in range(1, settings.max_retries + 1):
        try:
            resp = requests.get(settings.api_url, params=params, timeout=settings.timeout_sec)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code not in RETRYABLE:
                resp.raise_for_status()
            retry_after = resp.headers.get("Retry-After")
            if retry_after is not None:
                try:
                    wait = float(retry_after)
                except ValueError:
                    wait = 2 ** attempt
            else:
                wait = 2 ** attempt
            wait += random.uniform(0, 1)
            log.warning("status=%%s attempt=%%s wait=%%.2fs params=%%s", resp.status_code, attempt, wait, params)
            time.sleep(wait)
        except (requests.ConnectionError, requests.Timeout) as exc:
            wait = (2 ** attempt) + random.uniform(0, 1)
            log.warning("exc=%%s attempt=%%s wait=%%.2fs params=%%s", type(exc).__name__, attempt, wait, params)
            time.sleep(wait)
    raise RuntimeError(f"Failed after {settings.max_retries} retries: {params}")

def iter_pages(day: str) -> Iterator[tuple[int, Dict[str, Any]]]:
    page = 1
    while True:
        payload = get_json_with_retry({"date": day, "page": page, "per_page": settings.per_page})
        items = payload.get("items") or payload.get("data") or []
        if not items:
            break
        yield page, payload
        total_pages = payload.get("total_pages")
        if total_pages is not None and page >= int(total_pages):
            break
        page += 1
