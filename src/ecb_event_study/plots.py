"""Figures."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

COLORS = {"hike": "#c53030", "cut": "#2f855a", "hold": "#718096"}
LABELS = {"BANKS": "Greek banks (equal-weighted)"}
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 150, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_car_paths(ar: pd.DataFrame, asset: str, path: Path) -> None:
    """Average cumulative abnormal return from day -5 to +5, by decision type, with 95% bands."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sub = ar[ar["asset"] == asset].copy()
    sub["car"] = sub.sort_values("day").groupby("event_date")["ar"].cumsum()
    for decision in COLORS:
        g = sub[sub["decision"] == decision]
        if g.empty:
            continue
        stats = g.groupby("day")["car"].agg(["mean", "std", "count"])
        mean, half = stats["mean"] * 100, 1.96 * stats["std"] / np.sqrt(stats["count"]) * 100
        n = int(stats["count"].iloc[0])
        ax.plot(stats.index, mean, color=COLORS[decision], lw=2, label=f"{decision} (n={n})")
        ax.fill_between(stats.index, mean - half, mean + half, color=COLORS[decision], alpha=0.12)
    ax.axvline(0, color="black", lw=0.8, ls="--")
    ax.axhline(0, color="black", lw=0.6)
    ax.set(xlabel="Trading days relative to the ECB decision", ylabel="Mean CAR (%)",
           title=f"Cumulative abnormal return around ECB decisions: {LABELS.get(asset, asset)}")
    ax.legend()
    _save(fig, path)


def plot_event_bars(cars: pd.DataFrame, asset: str, window: str, path: Path) -> None:
    """CAR of every event, coloured by decision type."""
    sub = cars[(cars["asset"] == asset) & (cars["window"] == window)].sort_values("event_date")
    fig, ax = plt.subplots(figsize=(11, 4.5))
    x = np.arange(len(sub))
    ax.bar(x, sub["car"] * 100, color=[COLORS[d] for d in sub["decision"]])
    ax.set_xticks(x, sub["event_date"].dt.strftime("%Y-%m"), rotation=90, fontsize=7)
    ax.axhline(0, color="black", lw=0.6)
    ax.set(ylabel=f"CAR{window} (%)", title=f"{LABELS.get(asset, asset)}: abnormal return at each ECB decision, CAR{window}")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS.values()]
    ax.legend(handles, COLORS.keys())
    _save(fig, path)


def plot_rate_change(cars: pd.DataFrame, asset: str, window: str, coef, path: Path) -> None:
    """CAR against the size of the deposit-rate change, with the fitted regression line."""
    sub = cars[(cars["asset"] == asset) & (cars["window"] == window)]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for decision, g in sub.groupby("decision"):
        jitter = np.random.default_rng(0).uniform(-2, 2, len(g))
        ax.scatter(g["rate_change_bp"] + jitter, g["car"] * 100, color=COLORS[decision], s=40,
                   alpha=0.8, label=decision, edgecolor="white")
    xs = np.linspace(sub["rate_change_bp"].min(), sub["rate_change_bp"].max(), 50)
    ax.plot(xs, (coef[0] + coef[1] * xs) * 100, color="black", lw=1.5, label="OLS fit")
    ax.axhline(0, color="black", lw=0.6)
    ax.set(xlabel="Change in the deposit facility rate (bp)", ylabel=f"CAR{window} (%)",
           title=f"{LABELS.get(asset, asset)}: does the size of the move matter?")
    ax.legend()
    _save(fig, path)
