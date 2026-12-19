import json
import logging
import random
import time
from datetime import date, timedelta
from pathlib import Path
import duckdb
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
API_URL = "http://localhost:8000/v1/readings"
BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"
DB_PATH = BASE_DIR / "warehouse_w4.duckdb"
LOG_PATH = BASE_DIR / "logs" / "pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("w4")

DDL = """
CREATE TABLE IF NOT EXISTS gold_sensor_daily (
    sensor VARCHAR NOT NULL,
    city VARCHAR NOT NULL,
    day VARCHAR NOT NULL,
    avg_temp_c DOUBLE NOT NULL,
    max_pm25 DOUBLE NOT NULL,
    hours_pm25_gt_35 INTEGER NOT NULL,
    PRIMARY KEY (sensor, day)
);
"""

def fetch_page(day: str, page: int, stats: dict) -> dict:
    for attempt in range(1, 7):
        stats["req"] += 1
        try:
            r = requests.get(API_URL, params={"date": day, "page": page, "per_page": 20}, timeout=15)
        except Exception:
            stats["retries"] += 1
            time.sleep(min(2 ** attempt, 8) + random.uniform(0, 0.3))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code in {429, 500, 502, 503, 504}:
            stats["retries"] += 1
            if r.status_code == 429:
                stats["s429"] += 1
            if r.status_code == 503:
                stats["s503"] += 1
            wait = float(r.headers.get("Retry-After") or min(2 ** attempt, 8)) + random.uniform(0, 0.3)
            time.sleep(wait)
            continue
        r.raise_for_status()
    raise RuntimeError(f"Failed {day} page {page}")

def run_day(day: str, stats: dict) -> None:
    bdir = BRONZE_DIR / day
    bdir.mkdir(parents=True, exist_ok=True)
    rows, page = [], 1
    while True:
        payload = fetch_page(day, page, stats)
        items = payload.get("items", [])
        if not items:
            break
        (bdir / f"page_{page}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        rows.extend(items)
        if len(items) < 20:
            break
        page += 1

    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df["ts"])
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d")
    df["temp_c"] = df["temp_c"].astype(float)
    df["pm25"] = df["pm25"].astype(float)
    df = df.drop_duplicates(subset=["sensor", "ts"]).sort_values(["sensor", "ts"])

    sdir = SILVER_DIR / f"date={day}"
    sdir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(sdir / "readings.parquet", index=False)

    gold = df.groupby(["sensor", "city", "day"], as_index=False).agg(
        avg_temp_c=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        hours_pm25_gt_35=("pm25", lambda s: int((s > 35).sum())),
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)

    con = duckdb.connect(str(DB_PATH))
    try:
        con.execute(DDL)
        con.register("stage", gold)
        con.execute("""
            INSERT INTO gold_sensor_daily
            SELECT sensor, city, day, avg_temp_c, max_pm25, hours_pm25_gt_35 FROM stage
            ON CONFLICT (sensor, day) DO UPDATE SET
                city = excluded.city,
                avg_temp_c = excluded.avg_temp_c,
                max_pm25 = excluded.max_pm25,
                hours_pm25_gt_35 = excluded.hours_pm25_gt_35;
        """)
        cnt = con.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]
        log.info("DONE day=%s gold_total=%d", day, cnt)
    finally:
        con.close()

if __name__ == "__main__":
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    stats = {"req": 0, "retries": 0, "s429": 0, "s503": 0}
    cur, end = date(2026, 11, 1), date(2026, 11, 7)
    while cur <= end:
        run_day(cur.isoformat(), stats)
        cur += timedelta(days=1)
    log.info("SUMMARY %s", stats)