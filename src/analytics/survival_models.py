"""
Survival Models for Churn Analysis
---------------------------------

Implements:
- Kaplan–Meier survival curves
- Hazard rate estimation

Used to model time-to-churn.
"""

from __future__ import annotations
import pandas as pd
from lifelines import KaplanMeierFitter


def prepare_survival_data(subscriptions: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare durations and event indicators.

    churned = 1 if end_date exists
    duration = days between start_date and end_date (or today)
    """

    df = subscriptions.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["end_date"] = pd.to_datetime(df["end_date"])

    df["churned"] = df["end_date"].notna().astype(int)
    df["duration_days"] = (
        df["end_date"].fillna(pd.Timestamp.today()) - df["start_date"]
    ).dt.days

    return df[["duration_days", "churned"]]


def fit_kaplan_meier(df: pd.DataFrame) -> KaplanMeierFitter:
    """
    Fit Kaplan–Meier survival model.
    """

    kmf = KaplanMeierFitter()
    kmf.fit(
        durations=df["duration_days"],
        event_observed=df["churned"],
        label="User Survival"
    )
    return kmf


def hazard_rates(kmf: KaplanMeierFitter) -> pd.DataFrame:
    """
    Approximate hazard rates from survival function.
    """

    survival = kmf.survival_function_.reset_index()
    survival.columns = ["time", "survival_prob"]

    survival["hazard_rate"] = -survival["survival_prob"].diff()

    return survival.dropna()
