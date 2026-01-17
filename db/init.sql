/* ============================================================
   Churn Analytics as a Service (CaaS)
   PostgreSQL Initialization Schema
   ============================================================

   Purpose:
   - Store user, subscription, and event-level data
   - Support churn, retention, and survival analysis
   - Enable SQL-first, auditable metric definitions

   Design Principles:
   - Event-level data (no premature aggregation)
   - Clear churn semantics
   - Analytics-friendly indexing
============================================================ */


/* ------------------------------------------------------------
   USERS
------------------------------------------------------------ */

CREATE TABLE IF NOT EXISTS users (
    user_id       SERIAL PRIMARY KEY,
    signup_date   DATE NOT NULL,
    country       TEXT,
    device        TEXT,

    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE users IS
'Unique users of the SaaS product';

COMMENT ON COLUMN users.signup_date IS
'Date the user first registered';


/* ------------------------------------------------------------
   SUBSCRIPTIONS
------------------------------------------------------------ */

CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id SERIAL PRIMARY KEY,
    user_id         INT NOT NULL REFERENCES users(user_id),
    plan            TEXT NOT NULL,
    start_date      DATE NOT NULL,
    end_date        DATE,

    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_subscription_dates
        CHECK (end_date IS NULL OR end_date >= start_date)
);

COMMENT ON TABLE subscriptions IS
'User subscription lifecycle. end_date != NULL implies churn';

COMMENT ON COLUMN subscriptions.end_date IS
'Subscription cancellation date; NULL means active';


/* ------------------------------------------------------------
   EVENTS (PRODUCT USAGE)
------------------------------------------------------------ */

CREATE TABLE IF NOT EXISTS events (
    event_id     SERIAL PRIMARY KEY,
    user_id      INT NOT NULL REFERENCES users(user_id),
    event_date   DATE NOT NULL,
    event_type   TEXT NOT NULL
        CHECK (event_type IN ('login', 'usage', 'upgrade', 'cancel')),

    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE events IS
'Event-level product interaction data for retention analysis';


/* ------------------------------------------------------------
   INDEXING STRATEGY (ANALYTICS-FOCUSED)
------------------------------------------------------------ */

CREATE INDEX IF NOT EXISTS idx_users_signup_date
    ON users (signup_date);

CREATE INDEX IF NOT EXISTS idx_subscriptions_user
    ON subscriptions (user_id);

CREATE INDEX IF NOT EXISTS idx_subscriptions_end_date
    ON subscriptions (end_date);

CREATE INDEX IF NOT EXISTS idx_events_user_date
    ON events (user_id, event_date);

CREATE INDEX IF NOT EXISTS idx_events_type
    ON events (event_type);


-- ============================================================
-- End of schema
-- ============================================================
