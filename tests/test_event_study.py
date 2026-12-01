from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from ecb_event_study import (
    EventStudy,
    bmp_test,
    fit_market_model,
    hc1_regression,
    load_events,
    run_event_study,
    sign_test,
)
from ecb_event_study.report import run

EVENTS = Path(__file__).resolve().parents[1] / "data" / "ecb_decisions.csv"


def synthetic_returns(effect: float, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bank returns = 1.3 * market + noise, plus `effect` on the day of every ECB hike."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2021-01-04", "2026-11-30")
    m = rng.normal(0.0003, 0.012, len(idx))
    r = pd.DataFrame({"GD.AT": m}, index=idx)
    for bank in ["EUROB.AT", "TPEIR.AT", "ETE.AT", "ALPHA.AT"]:
        r[bank] = 0.0002 + 1.3 * m + rng.normal(0, 0.02, len(idx))
    events = load_events(EVENTS)
    hikes = idx.searchsorted(events.loc[events["decision"] == "hike", "date"])
    r.iloc[hikes, 1:] += effect
    return r, events


def test_market_model_matches_linregress():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 0.01, 300)
    y = 0.001 + 1.4 * x + rng.normal(0, 0.005, 300)
    mm, ref = fit_market_model(y, x), stats.linregress(x, y)
    assert mm.beta == pytest.approx(ref.slope)
    assert mm.alpha == pytest.approx(ref.intercept)


def test_car_std_single_day_is_prediction_error():
    rng = np.random.default_rng(2)
    x = rng.normal(0, 0.01, 200)
    mm = fit_market_model(0.5 * x + rng.normal(0, 0.01, 200), x)
    x0 = 0.02
    expected = mm.sigma * np.sqrt(1 + 1 / mm.n + (x0 - mm.market_mean) ** 2 / mm.market_ssx)
    assert mm.car_std(np.array([x0])) == pytest.approx(expected)


def test_detects_injected_effect():
    r, ev = synthetic_returns(effect=0.03)
    es = run_event_study(r, ev, ["EUROB.AT", "ETE.AT"], "GD.AT")
    hike = es.cars[(es.cars["decision"] == "hike") & (es.cars["window"] == "(0,0)")]
    assert hike["car"].mean() == pytest.approx(0.03, abs=0.01)
    assert bmp_test(hike["scar"]).p_value < 0.01


def test_no_effect_is_not_significant_on_average():
    pvals = []
    for seed in range(20):
        r, ev = synthetic_returns(effect=0.0, seed=seed)
        es = run_event_study(r, ev, ["EUROB.AT"], "GD.AT")
        hold = es.cars[(es.cars["decision"] == "hold") & (es.cars["window"] == "(-1,1)")]
        pvals.append(bmp_test(hold["scar"]).p_value)
    assert np.mean(np.array(pvals) < 0.05) <= 0.2     # roughly the 5% size of the test


def test_estimation_window_excludes_other_events():
    r, ev = synthetic_returns(effect=0.10)            # huge hike effect would bias beta/sigma
    clean = run_event_study(r, ev, ["EUROB.AT"], "GD.AT", EventStudy(exclude_other_events=True))
    dirty = run_event_study(r, ev, ["EUROB.AT"], "GD.AT", EventStudy(exclude_other_events=False))
    assert clean.cars["sigma"].mean() < dirty.cars["sigma"].mean()


def test_event_on_holiday_moves_to_next_trading_day():
    r, ev = synthetic_returns(effect=0.0)
    r = r.drop(pd.Timestamp("2022-07-21"))            # pretend Athens was closed on a hike day
    es = run_event_study(r, ev, ["EUROB.AT"], "GD.AT")
    day0 = es.ar[(es.ar["event_date"] == "2022-07-21") & (es.ar["day"] == 0)]
    assert len(day0) == 1


def test_hc1_matches_textbook_formula():
    rng = np.random.default_rng(3)
    x = rng.normal(size=80)
    y = 1 + 2 * x + rng.normal(size=80) * (1 + np.abs(x))
    reg = hc1_regression(y, x)
    X = np.column_stack([np.ones(80), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    inv = np.linalg.inv(X.T @ X)
    cov = 80 / 78 * inv @ (X.T * e**2) @ X @ inv
    assert reg.coef == pytest.approx(b)
    assert reg.se == pytest.approx(np.sqrt(np.diag(cov)))


def test_sign_test():
    assert sign_test(np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10.0])).p_value < 0.01
    assert sign_test(np.array([1, -1, 2, -2.0])).p_value == pytest.approx(1.0)


def test_events_file_is_consistent():
    ev = load_events(EVENTS)
    assert ev["date"].is_unique
    assert (ev["deposit_rate_after"].diff().dropna() * 100 == ev["deposit_rate_change_bp"].iloc[1:]).all()


def test_full_pipeline(tmp_path):
    r, _ = synthetic_returns(effect=0.02)
    prices = np.exp(r.cumsum()) * 10
    prices.index.name = "date"
    prices.to_csv(tmp_path / "prices.csv")
    result = run(tmp_path / "prices.csv", EVENTS, tmp_path / "out")
    assert result["sample"]["events_used"] == 39
    assert (tmp_path / "out" / "report.md").read_text().count("| Equal-weighted bank portfolio |") == 12
    for f in ("car_paths_banks.png", "car_by_event.png", "car_vs_rate_change.png"):
        assert (tmp_path / "out" / "figures" / f).is_file()


def test_short_history_bank_is_left_out_of_portfolio(tmp_path):
    r, _ = synthetic_returns(effect=0.0)
    prices = np.exp(r.cumsum()) * 10
    prices.iloc[: int(len(prices) * 0.75), prices.columns.get_loc("ALPHA.AT")] = np.nan
    prices.index.name = "date"
    prices.to_csv(tmp_path / "prices.csv")
    result = run(tmp_path / "prices.csv", EVENTS, tmp_path / "out")
    assert "ALPHA.AT" not in result["portfolio_banks"]
    assert result["events_per_asset"]["BANKS"] == 39
    assert 0 < result["events_per_asset"]["ALPHA.AT"] < 39
