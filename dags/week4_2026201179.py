from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "2026201179",
    "retries": 2,
    "retry_delay": timedelta(seconds=30),
}

with DAG(
    dag_id="week4_2026201179",
    default_args=default_args,
    start_date=datetime(2026, 11, 1),
    schedule="@daily",
    catchup=False,
    tags=["de-w4", "qabala", "duckdb"],
) as dag:
    run_etl = BashOperator(
        task_id="run_w4_pipeline",
        bash_command="cd /d C:\\Users\\Susan\\de-w4-2026201179 && py -3 run_w4.py",
    )