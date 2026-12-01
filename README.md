# How Do Greek Bank Stocks React to ECB Rate Decisions?

[![CI](https://github.com/zisisakrivos05-ops/ecb-greek-banks-event-study/actions/workflows/ci.yml/badge.svg)](https://github.com/zisisakrivos05-ops/ecb-greek-banks-event-study/actions/workflows/ci.yml)

An event study of all **39 ECB monetary policy decisions from February 2022 to October 2026**
(12 hikes, 8 cuts, 19 holds) and the stocks of **Eurobank, Piraeus and National Bank of Greece**.

**Question:** do Greek bank stocks earn abnormal returns, beyond what the market move explains, on the
day the ECB changes rates? Greek banks lend mostly at floating rates, so higher policy rates should raise
their net interest income, and the market should react when a hike is announced.

**Answer:** yes for hikes, no for cuts. On the day of an ECB hike the bank portfolio beat its
market-model prediction by **+0.87% on average, on 11 of 12 hikes** (BMP test p = 0.016, sign test
p = 0.006). Cuts and holds show no reaction (mean abnormal return +0.02% and +0.03%).

![Cumulative abnormal returns around ECB decisions](results/figures/car_paths_banks.png)

## Method

1. **Market model.** For each bank and each decision, estimate
   $r_{i,t} = \alpha_i + \beta_i\, r_{m,t} + \varepsilon_{i,t}$ against the Athens General Index on trading days
   −260 to −11 before the decision. The windows around *other* ECB decisions are removed from the estimation
   sample, so earlier reactions do not distort β or the residual variance.
2. **Abnormal returns.** $AR_{i,t} = r_{i,t} - (\hat\alpha_i + \hat\beta_i\, r_{m,t})$ on days −5 to +5.
   Day 0 is the decision day: the ECB publishes at 14:15 CET while the Athens exchange is still open.
3. **Cumulative abnormal returns** over (0,0), (0,1), (−1,1) and (0,5), each standardized by its own
   prediction-error standard deviation, which includes the estimation error in α and β.
4. **Tests**, by decision type: cross-sectional t-test, the **Boehmer–Musumeci–Poulsen (1991)**
   standardized test (robust to the event itself raising volatility) and a non-parametric **sign test**.
5. **Does the size of the move matter?** OLS of each decision's CAR on the change in the deposit rate,
   with **HC1 heteroskedasticity-robust** standard errors.

## Results

Equal-weighted portfolio of the three banks (full tables for every bank and window in
[`results/report.md`](results/report.md)):

| Window | Decision | N | Mean CAR | % positive | BMP p | Sign p |
|---|---|---|---|---|---|---|
| Day 0 | **Hike** | 12 | **+0.87%** | 92% | **0.016** | **0.006** |
| Day 0 | Cut | 8 | +0.02% | 50% | 0.989 | 1.000 |
| Day 0 | Hold | 19 | +0.03% | 58% | 0.987 | 0.648 |
| Days 0 to +5 | Hike | 12 | +1.04% | 83% | 0.121 | 0.039 |
| Days −1 to +1 | Hike | 12 | +0.63% | 50% | 0.317 | 1.000 |

By bank, on hike days: **National Bank +0.92%** (positive on all 12 hikes, BMP p = 0.009),
**Eurobank +0.88%** (p = 0.057), **Piraeus +0.81%** (p = 0.153).

![Abnormal return at each ECB decision](results/figures/car_by_event.png)

**Key takeaways**

- **The market reacts on the day of a hike, and the reaction is broad.** Almost every hike came with
  a positive abnormal return for the banks, which is what a floating-rate loan book would predict.
- **The effect is short and noisy.** Over wider windows the average stays positive (+1.04% over six days)
  but is no longer significant with the parametric tests: other news soon outweighs the decision.
- **Cuts did not hurt.** The 2024–2025 cuts were widely expected, so they were likely priced in before the
  announcement. An event study only picks up the *surprise* in a decision.
- **Bigger moves did not mean bigger reactions.** Regressing CAR(−1,1) on the size of the rate change gives
  +0.40% per 25 bp, but it is not significant (p = 0.22, R² = 0.07).
- **Greek banks are high-beta stocks.** Average market-model β: Piraeus 1.77, National Bank 1.51,
  Eurobank 1.46, so a 1% market move came with roughly a 1.5% move in the banks.

![CAR against the size of the rate change](results/figures/car_vs_rate_change.png)

## How it connects to my other projects

- [**capm-beta-analysis**](https://github.com/zisisakrivos05-ops/capm-beta-analysis): the same single-index
  regression is the "normal return" model here, and the HC1 robust standard errors implement one of the
  extensions listed in that project's limitations.
- [**equity-portfolio-analysis**](https://github.com/zisisakrivos05-ops/equity-portfolio-analysis): the banks
  are also studied as an equal-weighted portfolio, and the same "no look-ahead" discipline applies: each
  event only uses data from before it.

## Limitations

- **Surprise vs decision.** Decisions are classified as hike/cut/hold, not by how unexpected they were.
  Using the change in OIS or Euribor futures on the day would isolate the surprise component.
- **Small samples.** 12 hikes and 8 cuts give limited power, and testing several windows and banks raises
  the chance of a false positive. The day-0 result for hikes is strong (p < 0.02 with three different tests),
  but the wider-window results should be read with care.
- **The banks are part of the market index.** Banks are a large share of the Athens General Index, so part
  of their reaction is absorbed into the market return. This makes the estimates conservative.
- **Alpha Bank** is left out: Yahoo Finance only has about 17 months of history for its current ticker
  (24% coverage), which is too short for the estimation window. The code includes it automatically when
  a longer price series is supplied.
- **Daily data.** Intraday prices around 14:15 CET would separate the ECB news from the rest of the day.

## Project structure

```
├── data/
│   ├── ecb_decisions.csv        # 39 decisions with the deposit-rate change (source: ECB press releases)
│   └── prices.csv               # Daily adjusted closes (Yahoo Finance), created by the workflow
├── src/ecb_event_study/
│   ├── data.py                  # Loading and validating prices and decisions
│   ├── model.py                 # Market model and prediction-error variance
│   ├── event_study.py           # Abnormal returns and CARs, clean estimation windows
│   ├── stats.py                 # t-test, BMP test, sign test, HC1 regression
│   ├── plots.py                 # Figures
│   ├── report.py                # Runs everything, writes CSV, JSON and Markdown
│   └── __main__.py              # CLI
├── scripts/download_prices.py   # Price download
├── tests/test_event_study.py    # 11 tests, incl. detecting an injected effect and the size of the test
├── results/                     # report.md, summary.csv, event_cars.csv, results.json, figures/
└── .github/workflows/           # CI (tests) and "Reproduce results" (download, run, commit)
```

## Usage

```bash
git clone https://github.com/zisisakrivos05-ops/ecb-greek-banks-event-study.git
cd ecb-greek-banks-event-study
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev,data]"

python scripts/download_prices.py   # daily prices from Yahoo Finance -> data/prices.csv
python -m ecb_event_study           # tables, report and figures -> results/
pytest                              # run the tests
```

The whole analysis can also be re-run from GitHub: **Actions → Reproduce results → Run workflow**
downloads fresh prices, re-runs the study and commits the updated results.

## Tech

Python · NumPy · pandas · SciPy · Matplotlib · yfinance · pytest · GitHub Actions

## License

MIT
