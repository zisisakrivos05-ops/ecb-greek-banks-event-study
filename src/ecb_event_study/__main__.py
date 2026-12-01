"""Command-line entry point: python -m ecb_event_study"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .report import run


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Event study: ECB decisions and Greek bank stocks.")
    ap.add_argument("--prices", type=Path, default=Path("data/prices.csv"))
    ap.add_argument("--events", type=Path, default=Path("data/ecb_decisions.csv"))
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args(argv)
    result = run(a.prices, a.events, a.out)
    print(json.dumps(result, indent=2, default=float))
    print(f"\nTables and figures written to {a.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
