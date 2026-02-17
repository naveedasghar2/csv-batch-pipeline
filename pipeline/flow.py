"""Prefect flow definition for the customer churn ELT pipeline."""

import argparse
import logging
import sys

from prefect import flow, task

from pipeline.config import SCHEDULE_CRON
from pipeline.extract import extract_and_load_raw
from pipeline.transform import transform
from pipeline.load import load_to_postgres

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@task(retries=2, retry_delay_seconds=30, name="extract")
def extract_task() -> int:
    return extract_and_load_raw()


@task(retries=2, retry_delay_seconds=30, name="transform")
def transform_task() -> int:
    return transform()


@task(retries=2, retry_delay_seconds=30, name="load")
def load_task() -> int:
    return load_to_postgres()


@flow(name="customer-churn-elt")
def customer_churn_elt():
    """Extract CSV → Transform (defaults + anonymize PII) → Load to PostgreSQL."""
    raw_count = extract_task()
    staged_count = transform_task(wait_for=[raw_count])
    loaded_count = load_task(wait_for=[staged_count])

    logger.info(
        "Pipeline complete — raw: %s, staged: %s, loaded: %s",
        raw_count,
        staged_count,
        loaded_count,
    )
    return loaded_count


def deploy():
    """Register a scheduled deployment with Prefect server."""
    customer_churn_elt.serve(
        name="customer-churn-elt-scheduled",
        cron=SCHEDULE_CRON,
    )


def main():
    parser = argparse.ArgumentParser(description="Customer Churn ELT Pipeline")
    parser.add_argument(
        "--run-once",
        action="store_true",
        help="Run the pipeline once and exit (no scheduling)",
    )
    args = parser.parse_args()

    if args.run_once:
        customer_churn_elt()
    else:
        logger.info("Deploying with schedule: %s", SCHEDULE_CRON)
        deploy()


if __name__ == "__main__":
    main()
