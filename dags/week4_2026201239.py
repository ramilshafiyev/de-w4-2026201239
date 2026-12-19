import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.extract import extract_day
from src.transform import transform_day
from src.load import load_day

default_args = {
    "owner": "ramil_2026201239",
    "retries": 2,
    "retry_delay": timedelta(seconds=10),
}

with DAG(
    dag_id="week4_2026201239",
    default_args=default_args,
    description="Həftə 4: Etibarsız API-dən idempotent Bronze-Silver-Gold pipeline",
    start_date=datetime(2026, 11, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["week4", "2026201239"],
) as dag:
    t_extract = PythonOperator(
        task_id="extract",
        python_callable=extract_day,
        op_kwargs={"day": "{{ ds }}"},
    )

    t_transform = PythonOperator(
        task_id="transform",
        python_callable=transform_day,
        op_kwargs={"day": "{{ ds }}"},
    )

    t_load = PythonOperator(
        task_id="load",
        python_callable=load_day,
        op_kwargs={"day": "{{ ds }}"},
    )

    t_extract >> t_transform >> t_load
