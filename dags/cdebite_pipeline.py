from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow"
PYTHON = "/home/airflow/project_venv/bin/python"
DBT = "/home/airflow/project_venv/bin/dbt"

default_args = {
    "owner": "cdebite",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="cdebite_data_pipeline",
    description="CDEBite end-to-end data engineering pipeline",
    default_args=default_args,
    start_date=datetime(2026, 12, 27, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["cdebite", "data-engineering"],
) as dag:

    extract_postgres = BashOperator(
        task_id="extract_postgres",
        bash_command=f"{PYTHON} src/ingestion/extract_postgres.py",
        cwd=PROJECT_DIR,
    )

    extract_s3 = BashOperator(
        task_id="extract_s3",
        bash_command=f"{PYTHON} src/ingestion/extract_s3.py",
        cwd=PROJECT_DIR,
    )

    extract_google_sheets = BashOperator(
        task_id="extract_google_sheets",
        bash_command=f"{PYTHON} src/ingestion/extract_google_sheets.py",
        cwd=PROJECT_DIR,
    )

    upload_to_gcs = BashOperator(
        task_id="upload_to_gcs",
        bash_command=(
            "unset GOOGLE_APPLICATION_CREDENTIALS && "
            f"{PYTHON} src/ingestion/upload_to_gcs.py"
        ),
        cwd=PROJECT_DIR,
    )

    load_databricks = BashOperator(
        task_id="load_databricks",
        bash_command=f"{PYTHON} src/loading/load_databricks.py",
        cwd=PROJECT_DIR,
    )

    create_bronze_tables = BashOperator(
        task_id="create_bronze_tables",
        bash_command=f"{PYTHON} src/loading/create_bronze_tables.py",
        cwd=PROJECT_DIR,
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{DBT} build --profiles-dir .",
        cwd=f"{PROJECT_DIR}/dbt",
    )

    [
        extract_postgres,
        extract_s3,
        extract_google_sheets,
    ] >> upload_to_gcs

    upload_to_gcs >> load_databricks >> create_bronze_tables >> dbt_build