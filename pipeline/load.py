import logging

import duckdb
import psycopg2
from psycopg2.extras import execute_values

from pipeline.config import DUCKDB_PATH, POSTGRES_URL, SQL_DIR

logger = logging.getLogger(__name__)

CUSTOMERS_DDL = """
CREATE TABLE IF NOT EXISTS reporting.customers (
    customer_id_hash TEXT,
    age_band         TEXT,
    tenure           INTEGER,
    monthly_charges  DOUBLE PRECISION,
    contract_type    TEXT,
    internet_service TEXT,
    total_charges    DOUBLE PRECISION,
    tech_support     TEXT,
    churn            TEXT,
    tenure_bucket    TEXT,
    charges_tier     TEXT
);
"""


def load_to_postgres() -> int:
    """Load transformed data from DuckDB staging into PostgreSQL reporting tables."""
    duck = duckdb.connect(DUCKDB_PATH, read_only=True)
    pg = psycopg2.connect(POSTGRES_URL)
    try:
        rows = duck.execute("SELECT * FROM stg.customers").fetchall()
        columns = [
            desc[0]
            for desc in duck.execute("SELECT * FROM stg.customers LIMIT 0").description
        ]

        cur = pg.cursor()

        cur.execute("CREATE SCHEMA IF NOT EXISTS reporting;")
        cur.execute("DROP TABLE IF EXISTS reporting.customers CASCADE;")
        cur.execute(CUSTOMERS_DDL)

        insert_sql = (
            f"INSERT INTO reporting.customers ({', '.join(columns)}) VALUES %s"
        )
        execute_values(cur, insert_sql, rows, page_size=500)

        reporting_sql = (SQL_DIR / "03_reporting.sql").read_text()
        cur.execute(reporting_sql)

        pg.commit()
        logger.info("Loaded %d rows into reporting.customers", len(rows))

        cur.execute(
            "SELECT 'churn_by_contract' AS view, count(*) FROM reporting.churn_by_contract "
            "UNION ALL SELECT 'churn_by_service', count(*) FROM reporting.churn_by_service "
            "UNION ALL SELECT 'churn_by_tenure', count(*) FROM reporting.churn_by_tenure "
            "UNION ALL SELECT 'churn_summary', count(*) FROM reporting.churn_summary"
        )
        for view_name, cnt in cur.fetchall():
            logger.info("  %s: %d rows", view_name, cnt)

        return len(rows)
    finally:
        duck.close()
        pg.close()
