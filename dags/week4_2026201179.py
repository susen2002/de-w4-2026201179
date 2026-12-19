"""Həftə 4 — week4_2026201179: etibarsız API-dən idempotent pipeline (extract → transform → load)."""
import sys
from datetime import datetime, timedelta
from pathlib import Path

# dags/ qovluğundan layihə kökünü (src/) görmək üçün
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:  # Airflow 3.x
    from airflow.sdk import dag, task
except ImportError:  # Airflow 2.x
    from airflow.decorators import dag, task


@dag(
    dag_id="week4_2026201179",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    max_active_runs=1,  # DuckDB tək yazıcıdır — paralel run-lar fayl kilidinə düşməsin
    default_args={"retries": 3, "retry_delay": timedelta(seconds=30)},
    tags=["week4", "2026201179", "qabala"],
)
def week4_2026201179():
    @task
    def extract(ds=None) -> str:
        from src.extract import extract as _extract
        from src.log_setup import setup_logging

        setup_logging()
        return _extract(ds)  # bronze qovluğunun yolu (XCom-da data yox, yol)

    @task
    def transform(bronze_path: str, ds=None) -> str:
        from src.log_setup import setup_logging
        from src.transform import to_silver

        setup_logging()
        return to_silver(bronze_path, ds)

    @task
    def load(silver_path: str, ds=None) -> int:
        from src.load import upsert_gold
        from src.log_setup import setup_logging
        from src.transform import to_gold

        setup_logging()
        return upsert_gold(to_gold(silver_path), ds)

    load(transform(extract()))


week4_2026201179()
