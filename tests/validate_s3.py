
from pathlib import Path

import pyarrow.parquet as pq

# Define the two S3 datasets
datasets = [
    "app_events",
    "driver_gps_pings",
]

for dataset in datasets:
    folder = Path("data/raw/s3") / dataset
    files = list(folder.rglob("*.parquet"))

    assert files, f"No files found for {dataset}"

    total_rows = 0

    for file in files:
        table = pq.ParquetFile(file).read()

        assert table.num_rows > 0
        assert "_ingested_at" in table.column_names
        assert "_source" in table.column_names
        assert table["_ingested_at"].null_count == 0
        assert all(
            value == "aws_s3"
            for value in table["_source"].to_pylist()
        )

        total_rows += table.num_rows

    print(f"\nDataset: {dataset}")
    print(f"Files: {len(files)}")
    print(f"Total rows: {total_rows}")
    print("Validation: PASSED")

print("\nAll S3 datasets passed validation!")
