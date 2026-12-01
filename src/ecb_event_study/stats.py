"""Test statistics for abnormal returns."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class TestResult:
    name: str
    statistic: float
    p_value: float
    n: int


def t_test(car: np.ndarray) -> TestResult:
    """Cross-sectional t-test: H0 mean CAR = 0."""
    c = np.asarray(car, dtype=float)
    n = len(c)
    res = stats.ttest_1samp(c, 0.0)
    return TestResult("t-test", float(res.statistic), float(res.pvalue), n)


def bmp_test(scar: np.ndarray) -> TestResult:
    """Boehmer, Musumeci & Poulsen (1991) standardized cross-sectional test.

    Uses CARs standardized by their own forecast-error standard deviation, so events
    with noisier estimation windows get less weight, and it stays valid if the event
    itself raises volatility.
    """
    s = np.asarray(scar, dtype=float)
    n = len(s)
    z = s.mean() / (s.std(ddof=1) / np.sqrt(n))
    return TestResult("BMP", float(z), float(2 * stats.t.sf(abs(z), n - 1)), n)


def sign_test(car: np.ndarray) -> TestResult:
    """Non-parametric sign test: H0 positive and negative CARs are equally likely."""
    c = np.asarray(car, dtype=float)
    c = c[c != 0]
    k = int((c > 0).sum())
    res = stats.binomtest(k, len(c), 0.5)
    return TestResult("sign", k / len(c), float(res.pvalue), len(c))


@dataclass(frozen=True)
class Regression:
    coef: np.ndarray
    se: np.ndarray
    t: np.ndarray
    p: np.ndarray
    r2: float
    n: int


def hc1_regression(y: np.ndarray, x: np.ndarray) -> Regression:
    """OLS of y on [1, x] with White heteroskedasticity-robust (HC1) standard errors."""
    y = np.asarray(y, dtype=float)
    X = np.column_stack([np.ones(len(y)), np.asarray(x, dtype=float)])
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    b = xtx_inv @ X.T @ y
    e = y - X @ b
    meat = X.T @ (X * e[:, None] ** 2)
    cov = n / (n - k) * xtx_inv @ meat @ xtx_inv
    se = np.sqrt(np.diag(cov))
    t = b / se
    p = 2 * stats.t.sf(np.abs(t), n - k)
    r2 = 1 - (e @ e) / ((y - y.mean()) ** 2).sum()
    return Regression(b, se, t, p, float(r2), n)
