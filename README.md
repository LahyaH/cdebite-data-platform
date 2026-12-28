# CDEBite Data Platform

## Project Overview

CDEBite is a food delivery company operating in Lisbon, Porto, Braga and Coimbra, Portugal.

The objective of this project is to build a unified data engineering platform that integrates multiple data sources and transforms raw data into reliable, analytics-ready datasets.

The platform supports order profitability analysis, delivery performance, marketing campaign performance and customer retention analysis.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| PostgreSQL / Supabase | Transactional data source |
| AWS S3 | Application events and courier GPS data |
| Google Sheets | Operational business data |
| Google Cloud Storage | Raw data storage |
| Apache Parquet | Data storage format |
| Databricks | Data warehouse |
| dbt | Data transformation, modelling and testing |
| Apache Airflow | Pipeline orchestration |
| Docker | Containerisation |
| Terraform | Infrastructure as code |
| GitHub Actions | CI/CD |
| GitHub Container Registry | Docker image storage |
| Slack | Pipeline failure notifications |
| Ruff | Python code checks |

## Data Sources

### PostgreSQL

- Users
- Restaurants
- Orders
- Order items
- Payments
- Couriers

### AWS S3

- Application events
- Driver GPS pings

### Google Sheets

- Courier shifts and incentives
- Marketing campaigns and promotions
- Restaurant commission contracts
- Support refunds and disputes

## Project Architecture

```mermaid
flowchart TD
    A[PostgreSQL] --> D[Python Extraction]
    B[AWS S3] --> D
    C[Google Sheets] --> D
    D --> E[Raw Parquet Files]
    E --> F[Google Cloud Storage]
    F --> G[Databricks Bronze]
    G --> H[dbt Silver]
    H --> I[dbt Gold]
    I --> J[Business Analytics]
    K[Apache Airflow] -. Orchestration .-> D
    K -. Failure Alerts .-> L[Slack]
    M[Terraform] -. Infrastructure .-> F
    N[GitHub Actions] --> O[GitHub Container Registry]
```

## Data Modelling

The platform follows a medallion architecture:

- **Bronze:** Raw data loaded into Databricks.
- **Silver:** Cleaned, standardised and enriched data.
- **Gold:** Business-ready dimension and fact tables.

### Dimension Tables

- dim_users
- dim_restaurants
- dim_couriers
- dim_date

### Fact Tables

- fct_orders
- fct_payments
- fct_order_profitability
- fct_delivery_performance
- fct_marketing_funnel
- fct_campaign_performance
- fct_customer_retention

## Incremental Loading

PostgreSQL extraction uses timestamp-based watermarks and primary-key deduplication.

AWS S3 extraction uses object ETags to identify new or modified files.

Google Sheets are extracted as full snapshots.

## Data Quality

Data quality checks include:

- Primary key uniqueness
- Not-null checks
- Referential integrity checks
- Ingestion metadata validation
- Parquet file validation
- GPS record deduplication

## Pipeline Orchestration

Apache Airflow orchestrates the extraction, loading and transformation processes.

The pipeline includes a daily schedule, automatic retries and a Slack failure notification callback.

## Infrastructure

Terraform manages the Google Cloud Storage raw data bucket, Terraform state bucket and existing ingestion service account.

The main Terraform configuration uses a remote GCS backend.

## CI/CD

GitHub Actions automatically performs Python code checks, builds the Docker image and publishes it to GitHub Container Registry.

Docker image:

`ghcr.io/lahyah/cdebite-data-platform:latest`

## Project Structure

```text
cdebite-data-platform/
├── .github/workflows/
├── dags/
├── dbt/
├── src/
│   ├── ingestion/
│   └── loading/
├── terraform/
├── tests/
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Getting Started

Clone the repository:

```bash
git clone https://github.com/LahyaH/cdebite-data-platform.git
cd cdebite-data-platform
```

Create a local environment configuration:

```bash
cp .env.example .env
cp dbt/profiles.example.yml dbt/profiles.yml
```

Configure valid AWS, Google Cloud, Google Sheets, Databricks and Slack credentials.

The Docker Compose configuration also requires the local AWS and Google Cloud authentication files and the Google Sheets service account JSON.

Start Airflow:

```bash
docker compose up -d --build
```

Access the Airflow dashboard:

`http://localhost:8081`

Enable and trigger the `cdebite_data_pipeline` DAG.

## Known Limitations

- Incremental extraction is implemented for PostgreSQL and AWS S3. Downstream warehouse loading and dbt transformations currently use full refreshes.
- Source deletions and backdated PostgreSQL updates are not automatically captured.
- New and modified source records have not been independently tested.
- Some IAM permissions and Databricks infrastructure are configured manually.
- Slack failure notifications have been tested using a simulated failure callback.
- Profitability calculations represent estimated contribution margins rather than complete net profit.
- Marketing funnel analysis is limited to the available application event data.

## Security

Credentials, environment variables, raw data and local Terraform state files are excluded from GitHub.

## Author

## Author

Lahya Haidula

BSc in Software Development/ Aspiring Data Engineer / AI enthuasist / 

Data Engineering Capstone Project — December 2026 — December 2026.