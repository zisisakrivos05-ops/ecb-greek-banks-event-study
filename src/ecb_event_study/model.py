"""Market model (single-index model), the same regression as in capm-beta-analysis."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MarketModel:
    alpha: float
    beta: float
    sigma: float          # residual standard error
    n: int                # estimation-window length
    market_mean: float    # mean market return in the estimation window
    market_ssx: float     # sum of squared market deviations in the estimation window

    def expected(self, market: np.ndarray) -> np.ndarray:
        return self.alpha + self.beta * np.asarray(market, dtype=float)

    def car_std(self, market: np.ndarray) -> float:
        """Standard deviation of a cumulative prediction error over the days in `market`.

        Var(sum e_t) = s^2 * [K + K^2/L + (sum(Rm_t - Rm_bar))^2 / Sxx],
        which accounts for the estimation error in alpha and beta.
        """
        m = np.asarray(market, dtype=float)
        k = len(m)
        dev = (m - self.market_mean).sum()
        return float(self.sigma * np.sqrt(k + k**2 / self.n + dev**2 / self.market_ssx))


def fit_market_model(y: np.ndarray, x: np.ndarray) -> MarketModel:
    """OLS of asset returns on market returns: y = alpha + beta * x + e."""
    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    if y.shape != x.shape:
        raise ValueError("y and x must have the same length.")
    n = len(y)
    if n < 3:
        raise ValueError("Need at least 3 observations.")
    xm = x.mean()
    sxx = ((x - xm) ** 2).sum()
    if sxx == 0:
        raise ValueError("Market returns have zero variance.")
    beta = ((x - xm) * (y - y.mean())).sum() / sxx
    alpha = y.mean() - beta * xm
    resid = y - alpha - beta * x
    sigma = np.sqrt((resid @ resid) / (n - 2))
    return MarketModel(float(alpha), float(beta), float(sigma), n, float(xm), float(sxx))
