"""
Bayesian Survival Modeling for Churn
-----------------------------------

Uses a simple Bayesian exponential survival model
to estimate uncertainty in time-to-churn.
"""

import pymc as pm
import numpy as np
import pandas as pd


def bayesian_exponential_survival(df: pd.DataFrame):
    """
    Bayesian exponential survival model.

    df must contain:
    - duration_days
    - churned (1/0)
    """

    durations = df["duration_days"].values
    events = df["churned"].values

    with pm.Model() as model:
        lambda_ = pm.Exponential("lambda_", 1.0)

        likelihood = pm.Exponential(
            "likelihood",
            lam=lambda_,
            observed=durations[events == 1]
        )

        trace = pm.sample(
            draws=1000,
            tune=1000,
            chains=2,
            target_accept=0.9,
            progressbar=False,
        )

    return trace
