"""
Churn Analytics as a Service (CaaS)
==================================

Production-grade analytics API for churn, retention,
survival analysis, and LTV estimation.

Design principles:
- SQL-first metrics
- Explicit churn definitions
- Product-focused data science
- Deterministic, batch-friendly logic
"""

from __future__ import annotations

import os
from typing import Dict, List

import pandas as pd
import psycopg2
from fastapi import FastAPI, HTTPException, Header, Depends

from src.analytics.churn_metrics import overall_churn_rate
from src.analytics.survival_models import (
    prepare_survival_data,
    fit_kaplan_meier,
)
from src.analytics.ltv import estimate_ltv


# ------------------------------------------------------------
# App
# ------------------------------------------------------------

app = FastAPI(
    title="Churn Analytics as a Service (CaaS)",
    version="1.0.0",
    description="PostgreSQL-backed churn, retention, survival, and LTV analytics API",
)

# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "churn")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

API_KEY = os.getenv("API_KEY", "changeme")


# ------------------------------------------------------------
# Authentication
# ------------------------------------------------------------

def authenticate(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")


# ------------------------------------------------------------
# Database utilities
# ------------------------------------------------------------

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def fetch_dataframe(query: str) -> pd.DataFrame:
    conn = get_connection()
    try:
        return pd.read_sql(query, conn)
    finally:
        conn.close()


# ------------------------------------------------------------
# Health
# ------------------------------------------------------------

@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


# ------------------------------------------------------------
# Overall churn
# ------------------------------------------------------------

@app.get("/metrics/churn", dependencies=[Depends(authenticate)])
def churn_metric():
    """
    Overall churn rate.

    Churn definition:
    - User churns if subscription has end_date
    - Denominator = active users at period start
    """

    subs = fetch_dataframe("SELECT * FROM subscriptions")

    return overall_churn_rate(
        subscriptions=subs,
        period_start=pd.Timestamp("2024-01-01"),
        period_end=pd.Timestamp("2024-03-31"),
    )


# ------------------------------------------------------------
# Segment-level churn
# ------------------------------------------------------------

@app.get("/metrics/churn/segments", dependencies=[Depends(authenticate)])
def churn_by_segment(segment: str = "plan") -> List[Dict]:
    """
    Segment-level churn.

    Allowed segments:
    - plan
    - country
    - device
    """

    if segment not in {"plan", "country", "device"}:
        raise HTTPException(
            status_code=400,
            detail="segment must be one of: plan, country, device",
        )

    query = f"""
        SELECT
            {segment},
            COUNT(DISTINCT user_id) FILTER (WHERE end_date IS NOT NULL) AS churned_users,
            COUNT(DISTINCT user_id) AS total_users
        FROM subscriptions
        JOIN users USING (user_id)
        GROUP BY {segment}
        ORDER BY churned_users DESC;
    """

    df = fetch_dataframe(query)
    df["churn_rate"] = (df["churned_users"] / df["total_users"]).round(4)

    return df.to_dict(orient="records")


# ------------------------------------------------------------
# Retention cohorts (Netflix-style)
# ------------------------------------------------------------

@app.get("/metrics/retention", dependencies=[Depends(authenticate)])
def retention_cohorts() -> List[Dict]:
    """
    Cohort-based retention counts.

    Cohort = signup month
    """

    query = """
        SELECT
            DATE_TRUNC('month', signup_date) AS cohort_month,
            COUNT(DISTINCT user_id) AS users
        FROM users
        GROUP BY cohort_month
        ORDER BY cohort_month;
    """

    df = fetch_dataframe(query)
    return df.to_dict(orient="records")


# ------------------------------------------------------------
# Survival analysis
# ------------------------------------------------------------

@app.get("/metrics/survival", dependencies=[Depends(authenticate)])
def survival_metrics():
    """
    Kaplan–Meier survival curve for time-to-churn.
    """

    subs = fetch_dataframe("SELECT * FROM subscriptions")
    survival_df = prepare_survival_data(subs)
    kmf = fit_kaplan_meier(survival_df)

    return {
        "timeline_days": kmf.timeline.tolist(),
        "survival_probability": (
            kmf.survival_function_["User Survival"]
            .round(4)
            .tolist()
        ),
    }


# ------------------------------------------------------------
# LTV estimation
# ------------------------------------------------------------

@app.get("/metrics/ltv", dependencies=[Depends(authenticate)])
def ltv(monthly_revenue: float = 15.0):
    """
    Estimate Lifetime Value using survival-based expected lifetime.
    """

    subs = fetch_dataframe("SELECT * FROM subscriptions")
    survival_df = prepare_survival_data(subs)

    estimated_ltv = estimate_ltv(
        survival_df=survival_df,
        monthly_revenue=monthly_revenue,
    )

    return {
        "monthly_revenue": monthly_revenue,
        "estimated_ltv": estimated_ltv,
        "method": "survival-based",
    }


# ------------------------------------------------------------
# Global error handling
# ------------------------------------------------------------

@app.exception_handler(Exception)
def internal_error_handler(_, exc: Exception):
    raise HTTPException(
        status_code=500,
        detail=f"Internal error: {exc}",
    )
