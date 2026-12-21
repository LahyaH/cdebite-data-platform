
from pathlib import Path

import pandas as pd

# Define tables and their primary keys
tables = {
    "users": "user_id",
    "restaurants": "restaurant_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
    "couriers": "courier_id"
}

folder = Path("data/raw/postgres")

total_rows = 0

for table, primary_key in tables.items():

    file = folder / f"{table}.parquet"

    # Check that the file exists
    assert file.exists(), f"Missing file: {file}"

    df = pd.read_parquet(file)

    # Check that the dataset is not empty
    assert not df.empty, f"{table} is empty"

    # Validate ingestion metadata
    assert "_ingested_at" in df.columns
    assert "_source" in df.columns
    assert df["_ingested_at"].notna().all()
    assert df["_source"].eq("postgres").all()

    # Validate primary keys
    assert primary_key in df.columns
    assert df[primary_key].notna().all()
    assert df[primary_key].is_unique

    total_rows += len(df)

    print(f"\nTable: {table}")
    print(f"Total rows: {len(df)}")
    print("Validation: PASSED")

print(f"\nTotal PostgreSQL rows: {total_rows}")
print("All PostgreSQL tables passed validation!")
