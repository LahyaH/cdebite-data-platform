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

# Define schema and tables
schema = "cde_capstone_project"

tables = [
    "users",
    "restaurants",
    "orders",
    "order_items",
    "payments",
    "couriers"
]

# Define output folder
output_folder = Path("data/raw/postgres")
output_folder.mkdir(parents=True, exist_ok=True)

ingestion_time = datetime.now(timezone.utc)

# Extract each table
try:
    with engine.connect() as connection:
        for table in tables:
            print(f"\nExtracting: {table}")

            query = text(f"SELECT * FROM {schema}.{table}")

            df = pd.read_sql(query, connection)

            # Convert UUID values to strings
            for column in df.columns:
                df[column] = df[column].map(
                    lambda value: str(value)
                    if isinstance(value, uuid.UUID)
                    else value
                )

            # Standardise ID columns as strings
            for column in df.columns:
                if column.endswith("_id"):
                    df[column] = df[column].astype("string")

            # Add ingestion metadata
            df["_ingested_at"] = ingestion_time
            df["_source"] = "postgres"

            # Save as Parquet
            output_file = output_folder / f"{table}.parquet"

            df.to_parquet(output_file, index=False)

            print(f"Saved: {output_file}")
            print(f"Total rows: {len(df)}")

finally:
    engine.dispose()

print("\nPostgreSQL extraction completed successfully!")