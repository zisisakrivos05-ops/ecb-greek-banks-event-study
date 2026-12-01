"""Runs the full analysis and writes CSV, Markdown and figures."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import plots
from .data import DECISIONS, load_events, load_prices, log_returns
from .event_study import EventStudy, run_event_study
from .stats import bmp_test, hc1_regression, sign_test, t_test

BANKS = {"EUROB.AT": "Eurobank", "TPEIR.AT": "Piraeus", "ETE.AT": "National Bank", "ALPHA.AT": "Alpha Bank"}
MARKET = "GD.AT"
PORTFOLIO = "BANKS"
MAIN_WINDOW = "(-1,1)"
MIN_COVERAGE = 0.95          # banks with shorter price histories are left out of the portfolio
MIN_EVENTS = 3               # smallest group reported in the summary tables


def add_bank_portfolio(returns: pd.DataFrame, banks: list[str]) -> pd.DataFrame:
    """Equal-weighted portfolio of the banks (daily rebalanced), as an extra 'asset'."""
    out = returns.copy()
    out[PORTFOLIO] = returns[banks].mean(axis=1)
    return out


def summary_table(cars: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (asset, window, decision), g in cars.groupby(["asset", "window", "decision"]):
        if len(g) < MIN_EVENTS:
            continue
        t, b, s = t_test(g["car"]), bmp_test(g["scar"]), sign_test(g["car"])
        rows.append({"asset": asset, "window": window, "decision": decision, "n": len(g),
                     "mean_car_pct": g["car"].mean() * 100, "median_car_pct": g["car"].median() * 100,
                     "share_positive": (g["car"] > 0).mean(), "t_stat": t.statistic, "t_p": t.p_value,
                     "bmp_z": b.statistic, "bmp_p": b.p_value, "sign_p": s.p_value})
    out = pd.DataFrame(rows)
    out["decision"] = pd.Categorical(out["decision"], DECISIONS)
    out["asset"] = pd.Categorical(out["asset"], [PORTFOLIO, *BANKS])
    windows = [f"({a},{b})" for a, b in EventStudy().car_windows]
    out["window"] = pd.Categorical(out["window"], windows)
    out = out.sort_values(["window", "asset", "decision"]).reset_index(drop=True)
    return out.astype({"asset": str, "window": str, "decision": str})


def _fmt_p(p: float) -> str:
    stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""
    return f"{p:.3f}{stars}"


def run(prices_path: Path, events_path: Path, out_dir: Path) -> dict:
    out_dir = Path(out_dir)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    prices = load_prices(prices_path)
    banks = [b for b in BANKS if b in prices.columns]
    if MARKET not in prices.columns or len(banks) < 2:
        raise ValueError(f"Price file needs {MARKET} and at least two of {list(BANKS)}.")
    coverage = prices[banks].notna().mean()
    core = [b for b in banks if coverage[b] >= MIN_COVERAGE]
    returns = add_bank_portfolio(log_returns(prices), core)
    events = load_events(events_path)
    events = events[events["date"] <= returns.index[-1]]
    assets = [*banks, PORTFOLIO]

    es = run_event_study(returns, events, assets, MARKET, EventStudy())
    es.cars.to_csv(out_dir / "event_cars.csv", index=False)
    summ = summary_table(es.cars)
    summ.to_csv(out_dir / "summary.csv", index=False)

    port = es.cars[(es.cars["asset"] == PORTFOLIO) & (es.cars["window"] == MAIN_WINDOW)]
    reg = hc1_regression(port["car"].to_numpy(), port["rate_change_bp"].to_numpy())
    moves = port[port["decision"] != "hold"]
    reg_moves = hc1_regression(moves["car"].to_numpy(), moves["rate_change_bp"].to_numpy())

    plots.plot_car_paths(es.ar, PORTFOLIO, fig_dir / "car_paths_banks.png")
    plots.plot_event_bars(es.cars, PORTFOLIO, MAIN_WINDOW, fig_dir / "car_by_event.png")
    plots.plot_rate_change(es.cars, PORTFOLIO, MAIN_WINDOW, reg.coef, fig_dir / "car_vs_rate_change.png")

    betas = (es.cars[es.cars["window"] == MAIN_WINDOW].groupby("asset")["beta"].mean())
    result = {
        "sample": {"start": str(returns.index[0].date()), "end": str(returns.index[-1].date()),
                   "trading_days": len(returns), "events_used": int(port["event_date"].nunique()),
                   "events_by_type": port["decision"].value_counts().to_dict()},
        "portfolio_banks": core,
        "price_coverage": coverage.round(3).to_dict(),
        "events_per_asset": es.cars[es.cars["window"] == MAIN_WINDOW].groupby("asset").size().to_dict(),
        "mean_beta": betas.round(3).to_dict(),
        "regression_all": {"intercept": reg.coef[0], "slope_per_bp": reg.coef[1], "slope_p": reg.p[1],
                           "r2": reg.r2, "n": reg.n},
        "regression_moves_only": {"intercept": reg_moves.coef[0], "slope_per_bp": reg_moves.coef[1],
                                  "slope_p": reg_moves.p[1], "r2": reg_moves.r2, "n": reg_moves.n},
    }
    (out_dir / "results.json").write_text(json.dumps(result, indent=2, default=float))
    write_markdown(summ, result, out_dir / "report.md")
    return result


def write_markdown(summ: pd.DataFrame, result: dict, path: Path) -> None:
    s = result["sample"]
    lines = [
        "# Results: ECB decisions and Greek bank stocks",
        "",
        f"Sample: {s['start']} to {s['end']} ({s['trading_days']} trading days), "
        f"{s['events_used']} ECB decisions: {s['events_by_type']}.",
        "",
        "Abnormal returns from the market model estimated on days -260 to -11 against the Athens "
        "General Index, excluding the windows of other ECB decisions. p-values: * 10%, ** 5%, *** 1%.",
        "",
        "Bank portfolio: equal-weighted " + ", ".join(BANKS[b] for b in result["portfolio_banks"]) + ". "
        f"Groups with fewer than {MIN_EVENTS} events are not reported.",
        "",
    ]
    names = {**BANKS, PORTFOLIO: "Equal-weighted bank portfolio"}
    for window in summ["window"].unique():
        lines += [f"## CAR{window}", "",
                  "| Asset | Decision | N | Mean CAR | Median CAR | % positive | t-test p | BMP p | sign p |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for _, r in summ[summ["window"] == window].iterrows():
            lines.append(f"| {names.get(r['asset'], r['asset'])} | {r['decision']} | {r['n']} | "
                         f"{r['mean_car_pct']:+.2f}% | {r['median_car_pct']:+.2f}% | "
                         f"{r['share_positive']:.0%} | {_fmt_p(r['t_p'])} | {_fmt_p(r['bmp_p'])} | "
                         f"{_fmt_p(r['sign_p'])} |")
        lines.append("")
    ra, rm = result["regression_all"], result["regression_moves_only"]
    lines += [
        f"## Does the size of the rate change matter? (bank portfolio, CAR{MAIN_WINDOW})",
        "",
        "OLS of CAR on the change in the deposit rate (bp), HC1 robust standard errors.",
        "",
        "| Sample | N | Slope per 25 bp | p-value | R² |",
        "|---|---|---|---|---|",
        f"| All decisions | {ra['n']} | {ra['slope_per_bp'] * 25 * 100:+.2f}% | {_fmt_p(ra['slope_p'])} | {ra['r2']:.3f} |",
        f"| Hikes and cuts only | {rm['n']} | {rm['slope_per_bp'] * 25 * 100:+.2f}% | {_fmt_p(rm['slope_p'])} | {rm['r2']:.3f} |",
        "",
        "## Figures",
        "",
        "![CAR paths](figures/car_paths_banks.png)",
        "![CAR by event](figures/car_by_event.png)",
        "![CAR vs rate change](figures/car_vs_rate_change.png)",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
