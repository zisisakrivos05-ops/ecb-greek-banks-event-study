"""Download daily adjusted closing prices from Yahoo Finance into data/prices.csv.

    pip install yfinance
    python scripts/download_prices.py --start 2021-01-01
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

TICKERS = ["EUROB.AT", "TPEIR.AT", "ETE.AT", "ALPHA.AT", "GD.AT"]


def download(tickers: list[str], start: str, end: str | None, retries: int = 3) -> pd.DataFrame:
    import yfinance as yf

    for attempt in range(1, retries + 1):
        df = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)["Close"]
        if not df.empty and df.notna().any().all():
            return df
        print(f"Attempt {attempt}: incomplete download, retrying...")
        time.sleep(10 * attempt)
    raise RuntimeError("Download failed for: " + ", ".join(df.columns[df.isna().all()]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2021-01-01")
    ap.add_argument("--end", default=None)
    ap.add_argument("--out", type=Path, default=Path("data/prices.csv"))
    a = ap.parse_args()

    px = download(TICKERS, a.start, a.end)
    px = px[TICKERS].dropna(subset=["GD.AT"]).round(4)   # keep Athens trading days only
    px.index = pd.to_datetime(px.index).tz_localize(None)
    px.index.name = "date"
    a.out.parent.mkdir(parents=True, exist_ok=True)
    px.to_csv(a.out)
    print(f"Saved {len(px)} rows ({px.index[0].date()} to {px.index[-1].date()}) to {a.out}")
    print(px.notna().sum().to_string())


if __name__ == "__main__":
    main()
