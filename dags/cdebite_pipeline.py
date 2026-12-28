from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow"
PYTHON = "/home/airflow/project_venv/bin/python"
DBT = "/home/airflow/project_venv/bin/dbt"

def slack_failure_alert(context):
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")

    if not webhook_url:
        logging.warning("Slack webhook is not configured.")
        return

    task = context["task_instance"]

    message = {
        "text": (
            ":rotating_light: *CDEBite Pipeline Failure*\n"
            f"*DAG:* {task.dag_id}\n"
            f"*Task:* {task.task_id}\n"
            f"*Run ID:* {task.run_id}\n"
            "*Status:* Failed\n"
            "Please check the Airflow task logs."
        )
    }

    try:
        request = Request(
            webhook_url,
            data=json.dumps(message).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(request, timeout=15) as response:
            logging.info(
                "Slack notification sent: %s",
                response.status
            )

    except Exception as exc:
        logging.error(
            "Slack notification failed: %s",
            type(exc).__name__
        )

default_args = default_args = {
    "owner": "cdebite",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "on_failure_callback": slack_failure_alert,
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

    import os
import json
import logging
from urllib.request import Request, urlopen