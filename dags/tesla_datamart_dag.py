"""Airflow DAG: refresh the DataMart daily and fail loudly if it stops reconciling to source.
Shows how the project would run in production; locally, `python3 run.py all` does the same steps."""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/airflow/tesla-datamart"

with DAG(
    dag_id="tesla_supply_datamart",
    start_date=datetime(2026, 12, 1),
    schedule="0 6 * * *",
    catchup=False,
    tags=["datamart", "dbt"],
) as dag:
    refresh_source = BashOperator(task_id="refresh_source", bash_command=f"cd {PROJECT} && python scripts/refresh_source.py")
    dbt_build = BashOperator(task_id="dbt_build", bash_command=f"cd {PROJECT} && dbt build --profiles-dir .")
    reconcile = BashOperator(
        task_id="reconciliation_gate",
        bash_command=f"cd {PROJECT} && python scripts/check_reconciliation.py",
    )
    refresh_source >> dbt_build >> reconcile
