-- Reporting views for PostgreSQL
-- Run after reporting.customers table is populated

CREATE OR REPLACE VIEW reporting.churn_by_contract AS
SELECT
    contract_type,
    count(*)                                           AS total_customers,
    count(*) FILTER (WHERE churn = 'Yes')              AS churned,
    round((100.0 * count(*) FILTER (WHERE churn = 'Yes') / count(*))::numeric, 2) AS churn_rate_pct
FROM reporting.customers
GROUP BY contract_type
ORDER BY churn_rate_pct DESC;

CREATE OR REPLACE VIEW reporting.churn_by_service AS
SELECT
    internet_service,
    count(*)                                           AS total_customers,
    count(*) FILTER (WHERE churn = 'Yes')              AS churned,
    round((100.0 * count(*) FILTER (WHERE churn = 'Yes') / count(*))::numeric, 2) AS churn_rate_pct
FROM reporting.customers
GROUP BY internet_service
ORDER BY churn_rate_pct DESC;

CREATE OR REPLACE VIEW reporting.churn_by_tenure AS
SELECT
    tenure_bucket,
    count(*)                                           AS total_customers,
    count(*) FILTER (WHERE churn = 'Yes')              AS churned,
    round((100.0 * count(*) FILTER (WHERE churn = 'Yes') / count(*))::numeric, 2) AS churn_rate_pct
FROM reporting.customers
GROUP BY tenure_bucket
ORDER BY churn_rate_pct DESC;

CREATE OR REPLACE VIEW reporting.churn_summary AS
SELECT
    churn,
    count(*)                                    AS customer_count,
    round(avg(tenure)::numeric, 1)              AS avg_tenure,
    round(avg(monthly_charges)::numeric, 2)     AS avg_monthly_charges,
    round(avg(total_charges)::numeric, 2)       AS avg_total_charges
FROM reporting.customers
GROUP BY churn;
