import uuid
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import boto3
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

# Retrieve credentials from AWS Parameter Store
ssm = boto3.client(
    "ssm",
    region_name=os.environ["AWS_REGION"]
)

response = ssm.get_parameter(
    Name=os.environ["POSTGRES_SSM_PARAMETER"],
    WithDecryption=True
)

credentials = json.loads(response["Parameter"]["Value"])

# Connect to PostgreSQL
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=credentials["username"],
    password=credentials["password"],
    host=credentials["host"],
    port=5432,
    database=credentials["database_name"],
    query={"sslmode": "require"}
)

engine = create_engine(connection_url)

schema = "cde_capstone_project"

# Primary keys and watermark columns
tables = {
    "users": ("user_id", "updated_at"),
    "restaurants": ("restaurant_id", "updated_at"),
    "orders": ("order_id", "updated_at"),
    "order_items": ("order_item_id", "created_at"),
    "payments": ("payment_id", "updated_at"),
    "couriers": ("courier_id", "created_at")
}

output_folder = Path("data/raw/postgres")
output_folder.mkdir(parents=True, exist_ok=True)

ingestion_time = datetime.now(timezone.utc)

try:
    with engine.connect() as connection:
        for table, (primary_key, watermark_column) in tables.items():

            print(f"\nExtracting: {table}")

            output_file = output_folder / f"{table}.parquet"
            existing_df = None
            watermark = None

            # Read previously extracted records
            if output_file.exists():
                existing_df = pd.read_parquet(output_file)

                watermark = pd.to_datetime(
                    existing_df[watermark_column]
                ).max()

            # Extract new or updated records
            if watermark is not None and pd.notna(watermark):
                print(f"Watermark: {watermark}")

                query = text(
                    f"SELECT * FROM {schema}.{table} "
                    f"WHERE {watermark_column} >= :watermark "
                    f"OR {watermark_column} IS NULL"
                )

                df = pd.read_sql(
                    query,
                    connection,
                    params={
                        "watermark": watermark.to_pydatetime()
                    }
                )

            else:
                print("Performing full extraction")

                query = text(
                    f"SELECT * FROM {schema}.{table}"
                )

                df = pd.read_sql(query, connection)

            extracted_count = len(df)

            if df.empty and existing_df is not None:
                print("No new or updated records")
                print(f"Total stored rows: {len(existing_df)}")
                continue

            # Convert UUID values to strings
            for column in df.columns:
                df[column] = df[column].map(
                    lambda value: str(value)
                    if isinstance(value, uuid.UUID)
                    else value
                )

            # Standardise ID columns
            for column in df.columns:
                if column.endswith("_id"):
                    df[column] = df[column].astype("string")

            # Add ingestion metadata
            df["_ingested_at"] = ingestion_time
            df["_source"] = "postgres"

            # Merge existing and newly extracted records
            if existing_df is not None:
                df = pd.concat(
                    [existing_df, df],
                    ignore_index=True
                )

            # Keep the latest extracted version of each record
            df = df.drop_duplicates(
                subset=[primary_key],
                keep="last"
            )

            # Save the updated Parquet file safely
            temp_file = output_file.with_suffix(".tmp")

            df.to_parquet(temp_file, index=False)
            temp_file.replace(output_file)

            print(f"Extracted rows: {extracted_count}")
            print(f"Total stored rows: {len(df)}")
            print(f"Saved: {output_file}")

finally:
    engine.dispose()

print("\nPostgreSQL incremental extraction completed successfully!")