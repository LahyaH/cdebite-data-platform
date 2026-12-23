import os
import io

from dotenv import load_dotenv
from google.cloud import storage
from databricks.sdk import WorkspaceClient

load_dotenv()

# Google Cloud configuration
project_id = os.environ["GCP_PROJECT_ID"]
bucket_name = os.environ["GCS_RAW_BUCKET"]

# Databricks configuration
volume_path = os.environ["DATABRICKS_VOLUME"]

# Connect to Google Cloud using Application Default Credentials
os.environ.pop("GOOGLE_APPLICATION_CREDENTIALS", None)

gcs_client = storage.Client(project=project_id)

# Connect to Databricks
workspace = WorkspaceClient(
    host=os.environ["DATABRICKS_HOST"],
    token=os.environ["DATABRICKS_PAT_TOKEN"]
)

# Retrieve files from Google Cloud Storage
blobs = gcs_client.list_blobs(bucket_name)

uploaded_count = 0

for blob in blobs:

    if not blob.name.endswith(".parquet"):
        continue

    destination = f"{volume_path}/{blob.name}"
    directory = destination.rsplit("/", 1)[0]

    # Create the destination directory
    workspace.files.create_directory(directory)

    # Download the Parquet file from GCS
    file_data = blob.download_as_bytes()

    # Upload the file to Databricks
    workspace.files.upload(
        destination,
        io.BytesIO(file_data),
        overwrite=True
    )

    uploaded_count += 1
    print(f"Uploaded: {blob.name}")

if uploaded_count == 0:
    raise RuntimeError("No Parquet files found in GCS.")

print(f"\nTotal files transferred: {uploaded_count}")
print("Databricks file transfer completed successfully!")