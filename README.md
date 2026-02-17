# Customer Churn ELT Pipeline

A containerized ELT pipeline that ingests customer churn CSV data, applies transformations (missing value defaults + PII anonymization), and loads into PostgreSQL for reporting.

## Architecture

```
CSV File → [Extract] → DuckDB (raw)
                          ↓
                   [Transform]
                   - Default missing values
                   - Anonymize PII (hash CustomerID, bucket Age, drop Gender)
                          ↓
                   [Load] → PostgreSQL (reporting views)
```

**Stack**: Python, DuckDB (staging), PostgreSQL (reporting), Prefect (orchestration), Docker Compose

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

This starts three services:

| Service | URL / Port | Purpose |
|---------|-----------|---------|
| PostgreSQL | `localhost:5432` | Reporting database |
| Prefect Server | `http://localhost:4200` | Orchestration UI |
| Pipeline Worker | — | Runs the ELT flow on schedule |

The CSV file is bind-mounted from `~/Downloads` by default. To change this, set `CSV_SOURCE_DIR` in `.env`.

## Trigger a Manual Run

```bash
docker compose exec pipeline-worker python -m pipeline.flow --run-once
```

## Query Reporting Data

```bash
docker compose exec postgres psql -U pipeline -d reporting
```

```sql
SELECT * FROM reporting.churn_summary;
SELECT * FROM reporting.churn_by_contract;
SELECT * FROM reporting.churn_by_service;
SELECT * FROM reporting.churn_by_tenure;
SELECT * FROM reporting.customers LIMIT 10;
```

## Configuration

All settings are configured via environment variables in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `CSV_PATH` | `/data/input/customer_churn_data.csv` | Path to CSV inside the container |
| `CSV_SOURCE_DIR` | `~/Downloads` | Host directory bind-mounted as input |
| `SCHEDULE_CRON` | `0 * * * *` | Cron schedule (default: every hour) |
| `POSTGRES_DB` | `reporting` | PostgreSQL database name |
| `POSTGRES_USER` | `pipeline` | PostgreSQL user |
| `POSTGRES_PASSWORD` | `pipeline` | PostgreSQL password |

### Changing the Schedule

Edit `SCHEDULE_CRON` in `.env` and restart:

```bash
# Run every 30 minutes
SCHEDULE_CRON=*/30 * * * *

# Run daily at 2am
SCHEDULE_CRON=0 2 * * *
```

```bash
docker compose restart pipeline-worker
```

## Transformation Details

### Missing Value Defaults

| Column | Default |
|--------|---------|
| Age | Median age from dataset |
| Tenure | 0 |
| MonthlyCharges | 0.0 |
| TotalCharges | 0.0 |
| TechSupport | No |
| ContractType | Month-to-Month |
| InternetService | None |
| Churn | No |

### PII Anonymization

| Field | Method |
|-------|--------|
| CustomerID | SHA-256 hash → `customer_id_hash` |
| Age | Bucketed into bands (18-25, 26-35, 36-45, 46-55, 56+) → `age_band` |
| Gender | Dropped entirely |

## Project Structure

```
csv-batch-pipeline/
├── pipeline/
│   ├── config.py        # Environment-based configuration
│   ├── extract.py       # CSV → DuckDB raw table
│   ├── transform.py     # Missing values + PII anonymization
│   ├── load.py          # DuckDB → PostgreSQL reporting tables
│   └── flow.py          # Prefect flow and scheduling
├── sql/
│   ├── 01_raw_schema.sql
│   ├── 02_transform.sql
│   └── 03_reporting.sql
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Teardown

```bash
docker compose down           # stop services
docker compose down -v        # stop services and delete data volumes
```
