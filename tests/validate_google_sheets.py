
from pathlib import Path

import pandas as pd

# Location of our raw data
folder = Path("data/raw/google_sheets")

expected_datasets = [
    "courier_shifts_incentives",
    "marketing_campaigns_promos",
    "restaurant_commission_contracts",
    "support_refunds_disputes",
]

# Validate each dataset
for name in expected_datasets:
    file = folder / f"{name}.parquet"
    df = pd.read_parquet(file)

    print(f"\nDataset: {file.name}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Column names: {list(df.columns)}")

    assert not df.empty, "Dataset is empty"
    assert "_ingested_at" in df.columns
    assert "_source" in df.columns
    assert df["_ingested_at"].notna().all()
    assert df["_source"].eq("google_sheets").all()

    print("Validation: PASSED")

print("\nAll four datasets passed validation!")
