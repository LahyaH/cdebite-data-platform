
import os
from datetime import datetime, timezone
from pathlib import Path

import gspread
import pandas as pd
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

# Load environment variables
load_dotenv()

# Configure Google Sheets access
scopes = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]

credentials = Credentials.from_service_account_file(
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"],
    scopes=scopes
)

client = gspread.authorize(credentials)

# Define our four data sources
spreadsheets = {
    "support_refunds_disputes": os.environ["SHEET_1_ID"],
    "restaurant_commission_contracts": os.environ["SHEET_2_ID"],
    "marketing_campaigns_promos": os.environ["SHEET_3_ID"],
    "courier_shifts_incentives": os.environ["SHEET_4_ID"],
}

# Create local raw data folder
output_folder = Path("data/raw/google_sheets")
output_folder.mkdir(parents=True, exist_ok=True)

# Record ingestion time
ingestion_time = datetime.now(timezone.utc)

# Extract and save each spreadsheet
for name, spreadsheet_id in spreadsheets.items():
    spreadsheet = client.open_by_key(spreadsheet_id)
    worksheets = spreadsheet.worksheets()

    for index, worksheet in enumerate(worksheets):
        rows = worksheet.get_all_values()

        if not rows:
            print(f"Skipping empty worksheet: {worksheet.title}")
            continue

        # Convert data into a DataFrame
        df = pd.DataFrame(rows[1:], columns=rows[0])

        # Add ingestion metadata
        df["_ingested_at"] = ingestion_time
        df["_source"] = "google_sheets"

        # Set output filename
        if len(worksheets) == 1:
            filename = f"{name}.parquet"
        else:
            filename = f"{name}_{index + 1}.parquet"

        file_path = output_folder / filename

        # Save as Parquet
        df.to_parquet(file_path, index=False)

        print(f"Dataset: {name}")
        print(f"Worksheet: {worksheet.title}")
        print(f"Rows extracted: {len(df)}")
        print(f"Saved to: {file_path}\n")

print("Google Sheets ingestion completed successfully!")
