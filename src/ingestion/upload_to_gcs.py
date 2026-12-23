from pathlib import Path
from google.cloud import storage

PROJECT_ID = "cdebite-data-platform-518415"
BUCKET_NAME = "cdebite-raw-518415"

raw_folder = Path("data/raw")

client = storage.Client(project=PROJECT_ID)
bucket = client.bucket(BUCKET_NAME)

files = list(raw_folder.rglob("*.parquet"))

if not files:
    raise RuntimeError("No Parquet files found.")

uploaded_count = 0

for file in files:
    destination = file.relative_to(raw_folder).as_posix()

    blob = bucket.blob(destination)
    blob.upload_from_filename(str(file))

    uploaded_count += 1
    print(f"Uploaded: {destination}")

print(f"\nTotal files uploaded: {uploaded_count}")
print("Upload completed successfully!")