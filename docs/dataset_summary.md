# Dataset summary

Target: at least one IFI-recorded flood starting in the next 3 months.

**0 means no flood was recorded in IFI. It does not mean no flood occurred.**

Neighbouring rows overlap (3-month windows), so they are not independent events.

## Splits (issue months)

- train: 1981-01 to 2012-09
- validation: 2013-01 to 2017-09
- test: 2018-01 to 2020-09
- separate_2021_2023: 2021-01 to 2023-05

## Class balance

| split | rows | recorded | no_flood_recorded | recorded_pct |
|---|---|---|---|---|
| train | 10668 | 3364 | 7304 | 31.5 |
| validation | 1596 | 590 | 1006 | 37.0 |
| test | 924 | 418 | 506 | 45.2 |
| separate_2021_2023 | 812 | 355 | 457 | 43.7 |

## Class balance by state (all splits)

| state | rows | recorded | no_flood_recorded | recorded_pct |
|---|---|---|---|---|
| Andhra Pradesh | 500 | 202 | 298 | 40.4 |
| Arunachal Pradesh | 500 | 158 | 342 | 31.6 |
| Assam | 500 | 304 | 196 | 60.8 |
| Bihar | 500 | 196 | 304 | 39.2 |
| Chhattisgarh | 500 | 85 | 415 | 17.0 |
| Goa | 500 | 42 | 458 | 8.4 |
| Gujarat | 500 | 189 | 311 | 37.8 |
| Haryana | 500 | 117 | 383 | 23.4 |
| Himachal Pradesh | 500 | 247 | 253 | 49.4 |
| Jharkhand | 500 | 62 | 438 | 12.4 |
| Karnataka | 500 | 320 | 180 | 64.0 |
| Kerala | 500 | 367 | 133 | 73.4 |
| Madhya Pradesh | 500 | 188 | 312 | 37.6 |
| Maharashtra | 500 | 338 | 162 | 67.6 |
| Manipur | 500 | 52 | 448 | 10.4 |
| Meghalaya | 500 | 85 | 415 | 17.0 |
| Mizoram | 500 | 68 | 432 | 13.6 |
| Nagaland | 500 | 33 | 467 | 6.6 |
| Odisha | 500 | 185 | 315 | 37.0 |
| Punjab | 500 | 188 | 312 | 37.6 |
| Rajasthan | 500 | 209 | 291 | 41.8 |
| Sikkim | 500 | 93 | 407 | 18.6 |
| Tamil Nadu | 500 | 229 | 271 | 45.8 |
| Telangana | 500 | 54 | 446 | 10.8 |
| Tripura | 500 | 93 | 407 | 18.6 |
| Uttar Pradesh | 500 | 244 | 256 | 48.8 |
| Uttarakhand | 500 | 138 | 362 | 27.6 |
| West Bengal | 500 | 241 | 259 | 48.2 |

## Missing values (% of rows)

| feature | train | validation | test | separate_2021_2023 |
|---|---|---|---|---|
| T2M | 0.0 | 0.0 | 0.0 | 0.0 |
| T2M_MAX | 0.0 | 0.0 | 0.0 | 0.0 |
| PRECTOTCORR | 0.0 | 0.0 | 0.0 | 0.0 |
| RH2M | 0.0 | 0.0 | 0.0 | 0.0 |
| WS10M | 0.0 | 0.0 | 0.0 | 0.0 |
| T2M_anomaly | 15.75 | 0.0 | 0.0 | 0.0 |
| T2M_3m | 0.52 | 0.0 | 0.0 | 0.0 |
| T2M_MAX_anomaly | 15.75 | 0.0 | 0.0 | 0.0 |
| T2M_MAX_3m | 0.52 | 0.0 | 0.0 | 0.0 |
| PRECTOTCORR_anomaly | 15.75 | 0.0 | 0.0 | 0.0 |
| PRECTOTCORR_3m | 0.52 | 0.0 | 0.0 | 0.0 |
| RH2M_anomaly | 15.75 | 0.0 | 0.0 | 0.0 |
| RH2M_3m | 0.52 | 0.0 | 0.0 | 0.0 |
| WS10M_anomaly | 15.75 | 0.0 | 0.0 | 0.0 |
| WS10M_3m | 0.52 | 0.0 | 0.0 | 0.0 |

## Baselines (no ML)

| baseline | split | roc_auc | pr_auc | precision | recall | brier | threshold |
|---|---|---|---|---|---|---|---|
| constant train rate | validation | 0.5 | 0.37 | 0.37 | 1.0 | 0.236 | 0.315 |
| constant train rate | test | 0.5 | 0.452 | 0.452 | 1.0 | 0.2665 | 0.315 |
| constant train rate | separate_2021_2023 | 0.5 | 0.437 | 0.437 | 1.0 | 0.2609 | 0.315 |
| state + month history | validation | 0.801 | 0.726 | 0.656 | 0.675 | 0.1771 | 0.344 |
| state + month history | test | 0.688 | 0.651 | 0.645 | 0.56 | 0.2567 | 0.344 |
| state + month history | separate_2021_2023 | 0.779 | 0.771 | 0.735 | 0.625 | 0.1973 | 0.344 |
