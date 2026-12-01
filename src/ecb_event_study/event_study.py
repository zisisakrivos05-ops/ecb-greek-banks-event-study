"""Abnormal returns around ECB decisions."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .model import fit_market_model


@dataclass(frozen=True)
class EventStudy:
    estimation_window: tuple[int, int] = (-260, -11)
    event_window: tuple[int, int] = (-5, 5)
    car_windows: tuple[tuple[int, int], ...] = ((0, 0), (0, 1), (-1, 1), (0, 5))
    min_estimation_obs: int = 150
    exclude_other_events: bool = True      # drop other events' windows from estimation
    ar: pd.DataFrame = field(default=None, repr=False)     # long format: one row per event-asset-day
    cars: pd.DataFrame = field(default=None, repr=False)   # one row per event-asset-window


def _event_positions(index: pd.DatetimeIndex, dates: pd.Series) -> np.ndarray:
    """Position of the first trading day on or after each event date.

    ECB decisions are published at 14:15 CET while the Athens exchange is open, so day 0
    is the decision day itself (or the next trading day if Athens was closed).
    """
    pos = index.searchsorted(pd.DatetimeIndex(dates))
    if (pos >= len(index)).any():
        raise ValueError("An event falls after the last price date.")
    return pos


def run_event_study(
    returns: pd.DataFrame,
    events: pd.DataFrame,
    assets: list[str],
    market: str,
    design: EventStudy | None = None,
) -> EventStudy:
    d = design or EventStudy()
    idx = returns.index
    t0s = _event_positions(idx, events["date"])
    lo, hi = d.event_window
    est_lo, est_hi = d.estimation_window

    blocked = np.zeros(len(idx), dtype=bool)          # days inside any event window
    for t0 in t0s:
        blocked[max(t0 + lo, 0): t0 + hi + 1] = True

    ar_rows, car_rows = [], []
    for (_, ev), t0 in zip(events.iterrows(), t0s):
        if t0 + est_lo < 0 or t0 + hi >= len(idx):
            continue
        est = np.arange(t0 + est_lo, t0 + est_hi + 1)
        if d.exclude_other_events:
            est = est[~blocked[est]]
        win = np.arange(t0 + lo, t0 + hi + 1)
        for asset in assets:
            y_est, m_est = returns[asset].iloc[est], returns[market].iloc[est]
            ok = y_est.notna() & m_est.notna()
            if ok.sum() < d.min_estimation_obs:
                continue
            mm = fit_market_model(y_est[ok].to_numpy(), m_est[ok].to_numpy())
            y_win = returns[asset].iloc[win].to_numpy()
            m_win = returns[market].iloc[win].to_numpy()
            if np.isnan(y_win).any() or np.isnan(m_win).any():
                continue
            ar = y_win - mm.expected(m_win)
            rel = np.arange(lo, hi + 1)
            for r, a in zip(rel, ar):
                ar_rows.append((ev["date"], asset, ev["decision"], int(r), float(a)))
            for w0, w1 in d.car_windows:
                sel = (rel >= w0) & (rel <= w1)
                car = float(ar[sel].sum())
                sd = mm.car_std(m_win[sel])
                car_rows.append({
                    "event_date": ev["date"], "asset": asset, "decision": ev["decision"],
                    "rate_change_bp": ev["deposit_rate_change_bp"], "window": f"({w0},{w1})",
                    "car": car, "scar": car / sd, "beta": mm.beta, "sigma": mm.sigma,
                    "estimation_obs": mm.n,
                })

    ar_df = pd.DataFrame(ar_rows, columns=["event_date", "asset", "decision", "day", "ar"])
    car_df = pd.DataFrame(car_rows)
    return EventStudy(d.estimation_window, d.event_window, d.car_windows, d.min_estimation_obs,
                      d.exclude_other_events, ar_df, car_df)
