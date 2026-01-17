"""
Lifetime Value (LTV) Estimation
------------------------------

LTV = ARPU × Expected Lifetime
"""

import pandas as pd


def estimate_ltv(
    survival_df: pd.DataFrame,
    monthly_revenue: float,
) -> float:
    """
    Estimate LTV using expected survival time.
    """

    expected_lifetime_days = survival_df["duration_days"].mean()
    expected_lifetime_months = expected_lifetime_days / 30

    ltv = expected_lifetime_months * monthly_revenue
    return round(ltv, 2)
