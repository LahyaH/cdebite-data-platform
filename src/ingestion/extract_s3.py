
import io
import os
from datetime import datetime, timezone
from pathlib import Path

import boto3
import pyarrow.parquet as pq
import pyarrow as pa
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to AWS S3
s3 = boto3.client(
    "s3",
    region_name=os.environ["AWS_REGION"]
)

bucket = os.environ["SOURCE_S3_BUCKET"]

# Define our source datasets
datasets = [
    "app_events",
    "driver_gps_pings",
]

# Define the local output folder
output_folder = Path("data/raw/s3")

# Record ingestion time
ingestion_time = datetime.now(timezone.utc)

# Extract each dataset
for dataset in datasets:
    prefix = f"cdebite/{dataset}/"

    print(f"\nExtracting: {dataset}")

    paginator = s3.get_paginator("list_objects_v2")

    file_count = 0
    row_count = 0

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix=prefix
    ):
        for obj in page.get("Contents", []):
            key = obj["Key"]

            if not key.endswith(".parquet"):
                continue

            # Preserve the original partition structure
            relative_path = key.removeprefix("cdebite/")
            local_path = output_folder / relative_path

            local_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Read Parquet data from S3
            response = s3.get_object(
                Bucket=bucket,
                Key=key
            )

            data = response["Body"].read()
            table = pq.read_table(io.BytesIO(data))

            # Add ingestion metadata
            table = table.append_column(
                "_ingested_at",
                pa.array([ingestion_time] * table.num_rows)
            )

            table = table.append_column(
                "_source",
                pa.array(["aws_s3"] * table.num_rows)
            )

            # Save the Parquet file locally
            pq.write_table(table, local_path)

            file_count += 1
            row_count += table.num_rows

            print(f"Saved: {relative_path}")

    if file_count == 0:
        raise RuntimeError(f"No Parquet files found for {dataset}")

    print(f"Files extracted: {file_count}")
    print(f"Total rows: {row_count}")

print("\nS3 extraction completed successfully!")
