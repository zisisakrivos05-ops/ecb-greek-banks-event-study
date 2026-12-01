"""Loading prices and ECB decision dates."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DECISIONS = ("hike", "cut", "hold")


def load_prices(path: str | Path) -> pd.DataFrame:
    """Daily closing prices: a `date` column plus one column per ticker."""
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    if df.index.has_duplicates:
        raise ValueError("Duplicate dates in price file.")
    if (df <= 0).any().any():
        raise ValueError("Prices must be strictly positive.")
    return df.astype(float)


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """r_t = ln P_t - ln P_(t-1); the first row (no previous price) is dropped."""
    return np.log(prices).diff().iloc[1:]


def load_events(path: str | Path) -> pd.DataFrame:
    """ECB decisions: date, decision (hike/cut/hold), change in the deposit rate (bp)."""
    ev = pd.read_csv(path, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    bad = set(ev["decision"]) - set(DECISIONS)
    if bad:
        raise ValueError(f"Unknown decision types: {bad}")
    sign = np.sign(ev["deposit_rate_change_bp"])
    expected = ev["decision"].map({"hike": 1, "cut": -1, "hold": 0})
    if (sign != expected).any():
        raise ValueError("Decision labels do not match the sign of the rate change.")
    return ev
