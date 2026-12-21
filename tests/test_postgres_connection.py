
import json
import os

import boto3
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

# Create PostgreSQL connection URL
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=credentials["username"],
    password=credentials["password"],
    host=credentials["host"],
    port=5432,
    database=credentials["database_name"],
    query={"sslmode": "require"}
)

# Create database engine
engine = create_engine(connection_url)

# Test the connection
with engine.connect() as connection:
    result = connection.execute(text("SELECT 1"))

    print("PostgreSQL connection successful!")
    print("Connection test result:", result.scalar())

# Discover available database tables
with engine.connect() as connection:
    tables = connection.execute(text("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema NOT IN (
            'information_schema', 'pg_catalog'
        )
        AND table_type = 'BASE TABLE'
        ORDER BY table_schema, table_name
    """))

    print("\nAvailable database tables:")

    for table in tables:
        print(f"{table.table_schema}.{table.table_name}")

engine.dispose()
