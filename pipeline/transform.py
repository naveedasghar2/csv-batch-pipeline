import logging

import duckdb

from pipeline.config import DUCKDB_PATH, SQL_DIR

logger = logging.getLogger(__name__)


def transform() -> int:
    """Apply transformations: missing value defaults + PII anonymization. Returns row count."""
    con = duckdb.connect(DUCKDB_PATH)
    try:
        transform_sql = (SQL_DIR / "02_transform.sql").read_text()
        con.execute(transform_sql)

        row_count = con.execute("SELECT count(*) FROM stg.customers").fetchone()[0]
        logger.info("Transformed %d rows into stg.customers", row_count)
        return row_count
    finally:
        con.close()
