# Results: ECB decisions and Greek bank stocks

Sample: 2021-01-05 to 2026-12-01 (1468 trading days), 39 ECB decisions: {'hold': 19, 'hike': 12, 'cut': 8}.

Abnormal returns from the market model estimated on days -260 to -11 against the Athens General Index, excluding the windows of other ECB decisions. p-values: * 10%, ** 5%, *** 1%.

Bank portfolio: equal-weighted Eurobank, Piraeus, National Bank. Groups with fewer than 3 events are not reported.

## CAR(0,0)

| Asset | Decision | N | Mean CAR | Median CAR | % positive | t-test p | BMP p | sign p |
|---|---|---|---|---|---|---|---|---|
| Equal-weighted bank portfolio | hike | 12 | +0.87% | +0.61% | 92% | 0.012** | 0.016** | 0.006*** |
| Equal-weighted bank portfolio | cut | 8 | +0.02% | -0.12% | 50% | 0.931 | 0.989 | 1.000 |
| Equal-weighted bank portfolio | hold | 19 | +0.03% | +0.14% | 58% | 0.908 | 0.987 | 0.648 |
| Eurobank | hike | 12 | +0.88% | +1.21% | 67% | 0.046** | 0.057* | 0.388 |
| Eurobank | cut | 8 | -0.37% | -0.12% | 38% | 0.445 | 0.418 | 0.727 |
| Eurobank | hold | 19 | -0.21% | -0.07% | 42% | 0.531 | 0.492 | 0.648 |
| Piraeus | hike | 12 | +0.81% | +0.86% | 75% | 0.094* | 0.153 | 0.146 |
| Piraeus | cut | 8 | +0.08% | +0.25% | 50% | 0.836 | 0.850 | 1.000 |
| Piraeus | hold | 18 | +0.19% | +0.18% | 56% | 0.459 | 0.963 | 0.815 |
| National Bank | hike | 12 | +0.92% | +0.63% | 100% | 0.010*** | 0.009*** | 0.000*** |
| National Bank | cut | 8 | +0.35% | +0.38% | 62% | 0.453 | 0.449 | 0.727 |
| National Bank | hold | 19 | +0.19% | -0.03% | 47% | 0.627 | 0.581 | 1.000 |

## CAR(0,1)

| Asset | Decision | N | Mean CAR | Median CAR | % positive | t-test p | BMP p | sign p |
|---|---|---|---|---|---|---|---|---|
| Equal-weighted bank portfolio | hike | 12 | +0.50% | +0.31% | 83% | 0.265 | 0.229 | 0.039** |
| Equal-weighted bank portfolio | cut | 8 | -0.01% | -0.06% | 50% | 0.984 | 0.916 | 1.000 |
| Equal-weighted bank portfolio | hold | 19 | -0.07% | +0.03% | 53% | 0.828 | 0.584 | 1.000 |
| Eurobank | hike | 12 | +0.54% | +0.66% | 75% | 0.088* | 0.093* | 0.146 |
| Eurobank | cut | 8 | -0.50% | +0.05% | 62% | 0.516 | 0.484 | 0.727 |
| Eurobank | hold | 19 | -0.11% | +0.25% | 53% | 0.849 | 0.708 | 1.000 |
| Piraeus | hike | 12 | +0.54% | +0.47% | 58% | 0.313 | 0.263 | 0.774 |
| Piraeus | cut | 8 | +0.10% | +0.27% | 62% | 0.760 | 0.763 | 0.727 |
| Piraeus | hold | 18 | -0.36% | -0.33% | 39% | 0.282 | 0.101 | 0.481 |
| National Bank | hike | 12 | +0.44% | +0.74% | 67% | 0.608 | 0.569 | 0.388 |
| National Bank | cut | 8 | +0.38% | +0.24% | 62% | 0.562 | 0.570 | 0.727 |
| National Bank | hold | 19 | +0.37% | +0.39% | 53% | 0.547 | 0.517 | 1.000 |

## CAR(-1,1)

| Asset | Decision | N | Mean CAR | Median CAR | % positive | t-test p | BMP p | sign p |
|---|---|---|---|---|---|---|---|---|
| Equal-weighted bank portfolio | hike | 12 | +0.63% | +0.08% | 50% | 0.327 | 0.317 | 1.000 |
| Equal-weighted bank portfolio | cut | 8 | +0.03% | +0.25% | 62% | 0.926 | 0.979 | 0.727 |
| Equal-weighted bank portfolio | hold | 19 | -0.13% | -0.36% | 42% | 0.723 | 0.503 | 0.648 |
| Eurobank | hike | 12 | +0.75% | +0.64% | 67% | 0.193 | 0.192 | 0.388 |
| Eurobank | cut | 8 | -0.53% | -0.37% | 50% | 0.345 | 0.328 | 1.000 |
| Eurobank | hold | 19 | -0.02% | +0.65% | 53% | 0.979 | 0.834 | 1.000 |
| Piraeus | hike | 12 | +0.13% | -0.69% | 25% | 0.895 | 0.866 | 0.146 |
| Piraeus | cut | 8 | +0.60% | +0.77% | 88% | 0.246 | 0.278 | 0.070* |
| Piraeus | hold | 18 | -0.51% | -0.26% | 39% | 0.172 | 0.063* | 0.481 |
| National Bank | hike | 12 | +1.01% | +0.69% | 58% | 0.232 | 0.224 | 0.774 |
| National Bank | cut | 8 | +0.01% | -0.15% | 50% | 0.988 | 0.985 | 1.000 |
| National Bank | hold | 19 | +0.24% | +0.43% | 58% | 0.664 | 0.610 | 0.648 |

## CAR(0,5)

| Asset | Decision | N | Mean CAR | Median CAR | % positive | t-test p | BMP p | sign p |
|---|---|---|---|---|---|---|---|---|
| Equal-weighted bank portfolio | hike | 12 | +1.04% | +0.95% | 83% | 0.145 | 0.121 | 0.039** |
| Equal-weighted bank portfolio | cut | 8 | -0.18% | -0.09% | 50% | 0.789 | 0.765 | 1.000 |
| Equal-weighted bank portfolio | hold | 19 | +0.33% | -0.12% | 42% | 0.662 | 0.826 | 0.648 |
| Eurobank | hike | 12 | +1.11% | +0.78% | 67% | 0.164 | 0.139 | 0.388 |
| Eurobank | cut | 8 | -0.94% | -1.32% | 25% | 0.399 | 0.361 | 0.289 |
| Eurobank | hold | 19 | -0.26% | -0.86% | 32% | 0.800 | 0.707 | 0.167 |
| Piraeus | hike | 12 | +1.97% | +2.34% | 58% | 0.216 | 0.214 | 0.774 |
| Piraeus | cut | 8 | -0.17% | -0.72% | 38% | 0.826 | 0.859 | 0.727 |
| Piraeus | hold | 18 | +0.73% | -0.52% | 28% | 0.546 | 0.370 | 0.096* |
| National Bank | hike | 12 | +0.03% | +0.28% | 50% | 0.969 | 0.932 | 1.000 |
| National Bank | cut | 8 | +0.57% | +0.21% | 50% | 0.623 | 0.616 | 1.000 |
| National Bank | hold | 19 | +0.83% | -0.20% | 47% | 0.334 | 0.342 | 1.000 |

## Does the size of the rate change matter? (bank portfolio, CAR(-1,1))

OLS of CAR on the change in the deposit rate (bp), HC1 robust standard errors.

| Sample | N | Slope per 25 bp | p-value | R² |
|---|---|---|---|---|
| All decisions | 39 | +0.40% | 0.224 | 0.071 |
| Hikes and cuts only | 20 | +0.36% | 0.265 | 0.096 |

## Figures

![CAR paths](figures/car_paths_banks.png)
![CAR by event](figures/car_by_event.png)
![CAR vs rate change](figures/car_vs_rate_change.png)
