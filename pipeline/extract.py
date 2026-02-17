import logging

import duckdb

from pipeline.config import CSV_PATH, DUCKDB_PATH, SQL_DIR

logger = logging.getLogger(__name__)


def extract_and_load_raw() -> int:
    """Read CSV and load into DuckDB raw schema. Returns row count."""
    con = duckdb.connect(DUCKDB_PATH)
    try:
        raw_ddl = (SQL_DIR / "01_raw_schema.sql").read_text()
        con.execute(raw_ddl)

        con.execute(
            """
            CREATE OR REPLACE TABLE raw.customer_churn AS
            SELECT * FROM read_csv_auto(?)
            """,
            [CSV_PATH],
        )

        row_count = con.execute("SELECT count(*) FROM raw.customer_churn").fetchone()[0]
        logger.info("Extracted %d rows into raw.customer_churn", row_count)
        return row_count
    finally:
        con.close()
