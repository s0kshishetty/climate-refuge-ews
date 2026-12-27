# Model results

Target: a flood recorded in IFI in the next 3 months. 0 means none recorded, not none occurred.

Models are trained on 1986-2012. Settings and thresholds were chosen on validation only.

## Baseline to beat

| model | split | roc_auc | pr_auc | precision | recall | brier |
|---|---|---|---|---|---|---|
| state + month history | validation | 0.801 | 0.726 | 0.656 | 0.675 | 0.1771 |
| state + month history | test | 0.688 | 0.651 | 0.645 | 0.56 | 0.2567 |
| state + month history | separate_2021_2023 | 0.779 | 0.771 | 0.735 | 0.625 | 0.1973 |

## Models

| model | features | setting | split | roc_auc | pr_auc | precision | recall | brier |
|---|---|---|---|---|---|---|---|---|
| logistic_regression | season_state | C=0.01 | validation | 0.801 | 0.738 | 0.582 | 0.783 | 0.1716 |
| logistic_regression | season_state | C=0.01 | test | 0.689 | 0.64 | 0.578 | 0.656 | 0.2475 |
| logistic_regression | season_state | C=0.01 | separate_2021_2023 | 0.779 | 0.764 | 0.646 | 0.724 | 0.1973 |
| random_forest | season_state | min_leaf=30 | validation | 0.803 | 0.733 | 0.599 | 0.795 | 0.1704 |
| random_forest | season_state | min_leaf=30 | test | 0.678 | 0.647 | 0.587 | 0.656 | 0.2442 |
| random_forest | season_state | min_leaf=30 | separate_2021_2023 | 0.788 | 0.778 | 0.661 | 0.721 | 0.1922 |
| gradient_boosting | season_state | trees=200, depth=2 | validation | 0.79 | 0.719 | 0.539 | 0.819 | 0.1773 |
| gradient_boosting | season_state | trees=200, depth=2 | test | 0.653 | 0.619 | 0.528 | 0.677 | 0.2486 |
| gradient_boosting | season_state | trees=200, depth=2 | separate_2021_2023 | 0.78 | 0.752 | 0.622 | 0.783 | 0.2009 |
| logistic_regression | season_state_climate | C=0.01 | validation | 0.804 | 0.734 | 0.604 | 0.751 | 0.1714 |
| logistic_regression | season_state_climate | C=0.01 | test | 0.692 | 0.653 | 0.596 | 0.636 | 0.2468 |
| logistic_regression | season_state_climate | C=0.01 | separate_2021_2023 | 0.787 | 0.77 | 0.677 | 0.69 | 0.1947 |
| random_forest | season_state_climate | min_leaf=10 | validation | 0.801 | 0.713 | 0.63 | 0.724 | 0.1723 |
| random_forest | season_state_climate | min_leaf=10 | test | 0.675 | 0.652 | 0.611 | 0.608 | 0.2437 |
| random_forest | season_state_climate | min_leaf=10 | separate_2021_2023 | 0.79 | 0.77 | 0.682 | 0.69 | 0.192 |
| gradient_boosting | season_state_climate | trees=200, depth=2 | validation | 0.796 | 0.723 | 0.579 | 0.768 | 0.1743 |
| gradient_boosting | season_state_climate | trees=200, depth=2 | test | 0.663 | 0.639 | 0.558 | 0.612 | 0.2444 |
| gradient_boosting | season_state_climate | trees=200, depth=2 | separate_2021_2023 | 0.784 | 0.767 | 0.635 | 0.69 | 0.1998 |

## Saved model

logistic_regression (C=0.01). Beats the baseline on validation Brier score: yes.
