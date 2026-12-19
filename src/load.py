"""Load: gold cədvəlinə (sensor, day) açarı ilə idempotent upsert (DuckDB ON CONFLICT)."""
import logging

import duckdb
import pandas as pd

from src.config import settings

log = logging.getLogger("w4.load")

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


def upsert_gold(gold_df: pd.DataFrame, day: str) -> int:
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(settings.db_path))
    try:
        con.execute(DDL)
        con.register("gold_stage", gold_df)
        con.execute(
            """
            INSERT INTO gold_sensor_daily
            SELECT sensor, city, day, avg_temp_c, max_pm25, hours_pm25_gt_35 FROM gold_stage
            ON CONFLICT (sensor, day) DO UPDATE SET
                city = excluded.city,
                avg_temp_c = excluded.avg_temp_c,
                max_pm25 = excluded.max_pm25,
                hours_pm25_gt_35 = excluded.hours_pm25_gt_35;
            """
        )
        total = con.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]
        log.info("LOAD day=%s upserted=%d gold_total=%d", day, len(gold_df), total)
        return total
    finally:
        con.close()
