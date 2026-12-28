import io
import os
import json
from datetime import datetime, timezone
from pathlib import Path

import boto3
import pyarrow.parquet as pq
import pyarrow as pa
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    "s3",
    region_name=os.environ["AWS_REGION"]
)

bucket = os.environ["SOURCE_S3_BUCKET"]

datasets = [
    "app_events",
    "driver_gps_pings",
]

output_folder = Path("data/raw/s3")

# Store previously processed files
state_file = Path("data/state/s3_processed_files.json")
state_file.parent.mkdir(parents=True, exist_ok=True)

if state_file.exists():
    processed_files = json.loads(state_file.read_text())
else:
    processed_files = {}

ingestion_time = datetime.now(timezone.utc)

for dataset in datasets:
    prefix = f"cdebite/{dataset}/"

    print(f"\nExtracting: {dataset}")

    paginator = s3.get_paginator("list_objects_v2")

    file_count = 0
    row_count = 0
    skipped_count = 0
    found_count = 0

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix=prefix
    ):
        for obj in page.get("Contents", []):
            key = obj["Key"]

            if not key.endswith(".parquet"):
                continue

            found_count += 1
            etag = obj["ETag"]

            relative_path = key.removeprefix("cdebite/")
            local_path = output_folder / relative_path

            # Skip unchanged files that already exist locally
            if processed_files.get(key) == etag and local_path.exists():
                skipped_count += 1
                continue

            local_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            response = s3.get_object(
                Bucket=bucket,
                Key=key,
                IfMatch=etag
            )

            data = response["Body"].read()
            table = pq.read_table(io.BytesIO(data))

            table = table.append_column(
                "_ingested_at",
                pa.array([ingestion_time] * table.num_rows)
            )

            table = table.append_column(
                "_source",
                pa.array(["aws_s3"] * table.num_rows)
            )

            # Write safely before updating the state
            temp_path = local_path.with_suffix(".tmp")
            pq.write_table(table, temp_path)
            temp_path.replace(local_path)

            processed_files[key] = etag

            temp_state = state_file.with_suffix(".tmp")
            temp_state.write_text(
                json.dumps(processed_files, indent=2)
            )
            temp_state.replace(state_file)

            file_count += 1
            row_count += table.num_rows

            print(f"Saved: {relative_path}")

    if found_count == 0:
        raise RuntimeError(f"No Parquet files found for {dataset}")

    print(f"New or updated files: {file_count}")
    print(f"Unchanged files skipped: {skipped_count}")
    print(f"Newly extracted rows: {row_count}")

print("\nS3 incremental extraction completed successfully!")