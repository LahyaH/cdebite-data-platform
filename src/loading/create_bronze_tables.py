import os
import time

from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient

load_dotenv()

workspace = WorkspaceClient(
    host=os.environ["DATABRICKS_HOST"],
    token=os.environ["DATABRICKS_PAT_TOKEN"]
)

warehouse_id = os.environ["DATABRICKS_HTTP_PATH"].split("/")[-1]
volume_path = os.environ["DATABRICKS_VOLUME"]

tables = {
    "users": "postgres/users.parquet",
    "restaurants": "postgres/restaurants.parquet",
    "orders": "postgres/orders.parquet",
    "order_items": "postgres/order_items.parquet",
    "payments": "postgres/payments.parquet",
    "couriers": "postgres/couriers.parquet",

    "courier_shifts_incentives":
        "google_sheets/courier_shifts_incentives.parquet",
    "restaurant_commission_contracts":
        "google_sheets/restaurant_commission_contracts.parquet",
    "marketing_campaigns_promos":
        "google_sheets/marketing_campaigns_promos.parquet",
    "support_refunds_disputes":
        "google_sheets/support_refunds_disputes.parquet",

    "app_events": "s3/app_events/",
    "driver_gps_pings": "s3/driver_gps_pings/"
}

for table, path in tables.items():

    query = f"""
        CREATE OR REPLACE TABLE
        workspace.cdebite_bronze.{table}
        USING DELTA
        AS SELECT *
        FROM parquet.`{volume_path}/{path}`
    """

    response = workspace.statement_execution.execute_statement(
        warehouse_id=warehouse_id,
        statement=query,
        wait_timeout="50s"
    )

    while response.status.state.value in ["PENDING", "RUNNING"]:
        time.sleep(5)

        response = workspace.statement_execution.get_statement(
            response.statement_id
        )

    if response.status.state.value != "SUCCEEDED":
        raise RuntimeError(
            f"Failed to load {table}: {response.status.error}"
        )

    print(f"Successfully loaded: {table}")

print("All 12 Bronze tables loaded successfully!")