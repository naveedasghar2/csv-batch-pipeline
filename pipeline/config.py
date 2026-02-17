import os
from pathlib import Path


CSV_PATH = os.getenv("CSV_PATH", "/data/input/customer_churn_data.csv")
DUCKDB_PATH = os.getenv("DUCKDB_PATH", "/data/staging.duckdb")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "reporting")
POSTGRES_USER = os.getenv("POSTGRES_USER", "pipeline")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pipeline")

POSTGRES_URL = os.getenv(
    "POSTGRES_URL",
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
)

SCHEDULE_CRON = os.getenv("SCHEDULE_CRON", "0 * * * *")

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"

PREFECT_API_URL = os.getenv("PREFECT_API_URL", "http://prefect-server:4200/api")
