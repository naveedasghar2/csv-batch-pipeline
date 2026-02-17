-- Transform: apply missing-value defaults + anonymize PII
-- Source: raw.customer_churn → Target: stg.customers

CREATE SCHEMA IF NOT EXISTS stg;

CREATE OR REPLACE TABLE stg.customers AS
WITH defaults AS (
    SELECT
        -- PII: hash CustomerID
        sha256(CAST(CustomerID AS VARCHAR))::VARCHAR AS customer_id_hash,

        -- PII: bucket Age into bands (drop raw age)
        CASE
            WHEN COALESCE(Age, (SELECT CAST(median(Age) AS INTEGER) FROM raw.customer_churn)) < 26  THEN '18-25'
            WHEN COALESCE(Age, (SELECT CAST(median(Age) AS INTEGER) FROM raw.customer_churn)) < 36  THEN '26-35'
            WHEN COALESCE(Age, (SELECT CAST(median(Age) AS INTEGER) FROM raw.customer_churn)) < 46  THEN '36-45'
            WHEN COALESCE(Age, (SELECT CAST(median(Age) AS INTEGER) FROM raw.customer_churn)) < 56  THEN '46-55'
            ELSE '56+'
        END AS age_band,

        -- Gender: dropped (PII)

        -- Missing-value defaults for remaining columns
        COALESCE(Tenure, 0)                          AS tenure,
        COALESCE(MonthlyCharges, 0.0)                AS monthly_charges,
        COALESCE(ContractType, 'Month-to-Month')     AS contract_type,
        COALESCE(InternetService, 'None')            AS internet_service,
        COALESCE(TotalCharges, 0.0)                  AS total_charges,
        CASE WHEN COALESCE(TechSupport::VARCHAR, 'No') IN ('Yes', 'true') THEN 'Yes' ELSE 'No' END AS tech_support,
        CASE WHEN COALESCE(Churn::VARCHAR, 'No') IN ('Yes', 'true') THEN 'Yes' ELSE 'No' END AS churn

    FROM raw.customer_churn
)
SELECT
    *,

    -- Derived: tenure bucket
    CASE
        WHEN tenure <= 12 THEN '0-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '49+ months'
    END AS tenure_bucket,

    -- Derived: monthly charges tier
    CASE
        WHEN monthly_charges < 40  THEN 'Low'
        WHEN monthly_charges < 80  THEN 'Medium'
        ELSE 'High'
    END AS charges_tier

FROM defaults;
