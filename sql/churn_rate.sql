/* ============================================================
   Churn Rate Metric
   Churn Analytics as a Service (CaaS)
   ============================================================

   Definition:
   A user is considered churned if their subscription has an end_date
   within the observation window.

   Churn Rate =
       churned_users / active_users_at_period_start

   Design goals:
   - Time-bounded
   - SQL-first and auditable
   - Segment-ready
   - Conservative by default
============================================================ */

-- ------------------------------------------------------------
-- Parameters (adjust as needed)
-- ------------------------------------------------------------
WITH params AS (
    SELECT
        DATE '2024-01-01' AS period_start,
        DATE '2024-03-31' AS period_end
),

-- ------------------------------------------------------------
-- Active users at period start
-- ------------------------------------------------------------
active_users AS (
    SELECT DISTINCT s.user_id
    FROM subscriptions s
    CROSS JOIN params p
    WHERE s.start_date <= p.period_start
      AND (s.end_date IS NULL OR s.end_date >= p.period_start)
),

-- ------------------------------------------------------------
-- Users who churned during the period
-- ------------------------------------------------------------
churned_users AS (
    SELECT DISTINCT s.user_id
    FROM subscriptions s
    CROSS JOIN params p
    WHERE s.end_date BETWEEN p.period_start AND p.period_end
),

-- ------------------------------------------------------------
-- Final churn computation
-- ------------------------------------------------------------
churn_calculation AS (
    SELECT
        COUNT(DISTINCT c.user_id) AS churned_users,
        COUNT(DISTINCT a.user_id) AS active_users
    FROM active_users a
    LEFT JOIN churned_users c
        ON a.user_id = c.user_id
)

SELECT
    churned_users,
    active_users,

    ROUND(
        churned_users::NUMERIC
        / NULLIF(active_users, 0),
        4
    ) AS churn_rate

FROM churn_calculation;
