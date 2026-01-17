"""
Churn Metrics
-------------

Purpose:
- Compute churn metrics from subscription data
- Serve as the Python counterpart to SQL-first definitions
- Provide reusable, testable business logic

Design principles:
- Explicit churn definition
- Conservative denominators
- Segment-ready
- No hidden state
"""

from __future__ import annotations

from typing import Optional, Dict
import pandas as pd


# ------------------------------------------------------------
# Core definitions
# ------------------------------------------------------------

def compute_churn_rate(
    subscriptions: pd.DataFrame,
    period_start: pd.Timestamp,
    period_end: pd.Timestamp,
    segment_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Compute churn rate for a given observation window.

    Churn definition:
    - A user is churned if subscription end_date falls within the window
    - Denominator = active users at period start

    Parameters
    ----------
    subscriptions : pd.DataFrame
        Columns required:
        - user_id
        - start_date
        - end_date
        - optional segmentation columns (plan, country, device)

    period_start : pd.Timestamp
    period_end : pd.Timestamp

    segment_cols : list[str], optional
        Columns to segment churn by (e.g., ['plan', 'country'])

    Returns
    -------
    pd.DataFrame
        churned_users
        active_users
        churn_rate
        (+ segment columns if provided)
    """

    df = subscriptions.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["end_date"] = pd.to_datetime(df["end_date"])

    # --------------------------------------------------------
    # Active users at period start
    # --------------------------------------------------------
    active_mask = (
        (df["start_date"] <= period_start)
        & ((df["end_date"].isna()) | (df["end_date"] >= period_start))
    )
    active_users = df.loc[active_mask]

    # --------------------------------------------------------
    # Users who churned during the period
    # --------------------------------------------------------
    churn_mask = df["end_date"].between(period_start, period_end)
    churned_users = df.loc[churn_mask]

    # --------------------------------------------------------
    # Aggregation
    # --------------------------------------------------------
    group_cols = segment_cols if segment_cols else []

    active_counts = (
        active_users
        .groupby(group_cols)["user_id"]
        .nunique()
        .reset_index(name="active_users")
    )

    churn_counts = (
        churned_users
        .groupby(group_cols)["user_id"]
        .nunique()
        .reset_index(name="churned_users")
    )

    result = active_counts.merge(
        churn_counts,
        on=group_cols,
        how="left"
    ).fillna({"churned_users": 0})

    result["churn_rate"] = (
        result["churned_users"] / result["active_users"]
    )

    return result


# ------------------------------------------------------------
# Convenience wrapper
# ------------------------------------------------------------

def overall_churn_rate(
    subscriptions: pd.DataFrame,
    period_start: pd.Timestamp,
    period_end: pd.Timestamp,
) -> Dict[str, float]:
    """
    Compute overall churn rate (no segmentation).
    """

    df = compute_churn_rate(
        subscriptions=subscriptions,
        period_start=period_start,
        period_end=period_end,
        segment_cols=None,
    )

    return {
        "churned_users": int(df["churned_users"].iloc[0]),
        "active_users": int(df["active_users"].iloc[0]),
        "churn_rate": round(float(df["churn_rate"].iloc[0]), 4),
    }


# ------------------------------------------------------------
# Script usage (batch-safe)
# ------------------------------------------------------------

if __name__ == "__main__":
    # Example usage with synthetic data
    data = {
        "user_id": [1, 2, 3, 4],
        "start_date": ["2024-01-01", "2024-01-05", "2024-01-10", "2024-01-15"],
        "end_date": [None, "2024-02-10", None, "2024-02-20"],
        "plan": ["basic", "basic", "pro", "pro"],
    }

    subs = pd.DataFrame(data)

    result = compute_churn_rate(
        subscriptions=subs,
        period_start=pd.Timestamp("2024-02-01"),
        period_end=pd.Timestamp("2024-02-28"),
        segment_cols=["plan"],
    )

    print("\n--- Churn Metrics ---")
    print(result)
