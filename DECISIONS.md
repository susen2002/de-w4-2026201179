# Decisions (2026201179)
- Single script run_w4.py for Bronze, Silver Parquet, and Gold DuckDB.
- Retry with Retry-After for HTTP 429 and 503.
- Idempotent upsert on (sensor, day) with ON CONFLICT DO UPDATE; gold_total stayed 42.
- Airflow DAG dags/week4_2026201179.py scheduled daily with catchup=False.
