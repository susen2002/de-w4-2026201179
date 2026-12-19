"""Etibarlı HTTP sorğusu: timeout, status koduna görə qərar, eksponensial backoff + jitter."""
import logging
import random
import time

import requests

from src.config import settings

log = logging.getLogger("w4.retry")

RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retry(url: str, params: dict | None = None) -> dict:
    """JSON qaytarır. Təkrarı mənalı xətalarda (429/5xx/şəbəkə) təkrarlayır, 4xx-də dayanır.

    Hər cəhd loga `REQ ... status=... wait=...` kimi yazılır — REPORT.md bu sətirlərdən hesablanır.
    """
    tag = " ".join(f"{k}={v}" for k, v in (params or {}).items() if k in ("date", "page"))
    for attempt in range(1, settings.max_tries + 1):
        try:
            r = requests.get(url, params=params, timeout=settings.timeout_s)
        except (requests.ConnectionError, requests.Timeout) as exc:
            wait = _backoff(attempt) + random.uniform(0, 1)
            log.warning("REQ %s attempt=%d status=NETERR wait=%.2f err=%s", tag, attempt, wait, type(exc).__name__)
            time.sleep(wait)
            continue

        if r.status_code == 200:
            log.info("REQ %s attempt=%d status=200 wait=0.00", tag, attempt)
            return r.json()

        if r.status_code in RETRYABLE:
            # 429: serverin dediyi qədər gözlə (Retry-After); 5xx: eksponensial backoff
            base = float(r.headers["Retry-After"]) if "Retry-After" in r.headers else _backoff(attempt)
            wait = base + random.uniform(0, 1)  # jitter
            log.warning("REQ %s attempt=%d status=%d wait=%.2f", tag, attempt, r.status_code, wait)
            time.sleep(wait)
            continue

        # 400/401/403/404 — təkrar kömək etməz
        log.error("REQ %s attempt=%d status=%d fatal", tag, attempt, r.status_code)
        r.raise_for_status()

    raise RuntimeError(f"{settings.max_tries} cəhddən sonra uğursuz: {url} {tag}")


def _backoff(attempt: int) -> float:
    return min(settings.backoff_base_s ** attempt, settings.backoff_cap_s)
