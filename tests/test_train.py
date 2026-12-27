"""Checks that training runs. Random fixture numbers: the scores mean nothing."""
import numpy as np
import pandas as pd
from pipeline import config, dataset, train


def test_training_runs_without_flood_history_inputs():
    months = pd.PeriodIndex(["2000-01", "2000-07", "2014-01", "2014-07", "2019-01", "2019-07",
                             "2022-01", "2022-07"], freq="M")
    data = pd.DataFrame([(s, m) for s in config.STATES for m in months], columns=["state", "month"])
    rng = np.random.default_rng(0)
    for v in dataset.VARS:
        for suffix in ("", "_anomaly", "_3m"):
            data[v + suffix] = rng.random(len(data))
    data[train.Y] = rng.integers(0, 2, len(data))
    data["split"] = dataset.assign_split(data.month)
    results, key, best, columns = train.run(data)
    assert len(results) == 3 * 2 * 3 and key[1] == "season_state_climate"
    assert train.Y not in columns and "split" not in columns
