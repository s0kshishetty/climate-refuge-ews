"""Build the state-month modelling table and summarise it. No ML model is trained here."""
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, precision_score, recall_score, roc_auc_score
from . import config, ifi

# Issue month = month at whose end the forecast is made. Target = the next 3 months.
# Each split's target months stay inside its own years; 3 issue months are purged between splits.
SPLITS = {
    "train": ("1981-01", "2012-09"),
    "validation": ("2013-01", "2017-09"),
    "test": ("2018-01", "2020-09"),
    "separate_2021_2023": ("2021-01", "2023-05"),  # IFI's last event starts 12 Sep 2023
}
VARS = ["T2M", "T2M_MAX", "PRECTOTCORR", "RH2M", "WS10M"]


def labels(events):
    """events: one row per (state, start). 1 = at least one flood RECORDED in months t+1..t+3."""
    months = pd.period_range("1981-01", "2023-05", freq="M")
    seen = set(zip(events.state, events.start.dt.to_period("M")))
    rows = [(s, m, int(any((s, m + h) in seen for h in (1, 2, 3)))) for s in config.STATES for m in months]
    return pd.DataFrame(rows, columns=["state", "month", "flood_recorded_next_3m"])


def assign_split(months):
    out = pd.Series(None, index=months.index, dtype=object)
    for name, (a, b) in SPLITS.items():
        out[(months >= pd.Period(a, "M")) & (months <= pd.Period(b, "M"))] = name
    return out


def climate_features(climate):
    """Only information available at the end of month t."""
    c = climate.rename(columns={"region": "state"}).copy()
    c["month"] = pd.PeriodIndex(c.month, freq="M")
    c = c.sort_values(["state", "month"]).reset_index(drop=True)
    out = c[["state", "month"] + VARS].copy()
    for v in VARS:
        # difference from the average of the SAME calendar month in earlier years only
        past = c.groupby(["state", c.month.dt.month])[v].transform(lambda x: x.shift().expanding(5).mean())
        out[f"{v}_anomaly"] = c[v] - past
        out[f"{v}_3m"] = c.groupby("state")[v].transform(lambda x: x.rolling(3).mean())
    return out


def baselines(data):
    """Fitted on training rows only."""
    d = data.assign(cal=data.month.dt.month)
    train = d[d.split == "train"]
    y = "flood_recorded_next_3m"
    seasonal = train.groupby(["state", "cal"])[y].mean()
    preds = {"constant train rate": pd.Series(train[y].mean(), index=d.index),
             "state + month history": pd.Series(seasonal.reindex(pd.MultiIndex.from_frame(d[["state", "cal"]])).values,
                                                index=d.index)}
    rows = []
    for name, p in preds.items():
        val = d.split == "validation"
        cuts = np.unique(p[val])
        # threshold with the best F1 on validation, then fixed for the other splits
        def f1(t):
            hit = p[val] >= t
            return 2 * (hit & (d.loc[val, y] == 1)).sum() / max(1, hit.sum() + d.loc[val, y].sum())
        threshold = max(cuts, key=f1)
        for split in list(SPLITS)[1:]:
            m = d.split == split
            yt, yp = d.loc[m, y], p[m]
            both = yt.nunique() == 2
            rows.append({"baseline": name, "split": split,
                         "roc_auc": round(roc_auc_score(yt, yp), 3) if both else "n/a",
                         "pr_auc": round(average_precision_score(yt, yp), 3) if both else "n/a",
                         "precision": round(precision_score(yt, yp >= threshold, zero_division=0), 3),
                         "recall": round(recall_score(yt, yp >= threshold, zero_division=0), 3),
                         "brier": round(brier_score_loss(yt, yp), 4),
                         "threshold": round(float(threshold), 3)})
    return pd.DataFrame(rows)


def table(df):
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns)
    return "\n".join([head] + ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)])


def main():
    ifi.fetch()
    ev = ifi.explode_states(pd.read_csv(ifi.RAW_FILE)).dropna(subset=["state", "start"])
    data = labels(ev)
    data["split"] = assign_split(data.month)
    data = data.dropna(subset=["split"])
    y = "flood_recorded_next_3m"

    def balance(by):
        g = data.groupby(by, sort=False)[y].agg(rows="count", recorded="sum").reset_index()
        g["no_flood_recorded"] = g.rows - g.recorded
        g["recorded_pct"] = (100 * g.recorded / g.rows).round(1)
        return g

    parts = ["# Dataset summary",
             "Target: at least one IFI-recorded flood starting in the next 3 months.\n\n"
             "**0 means no flood was recorded in IFI. It does not mean no flood occurred.**\n\n"
             "Neighbouring rows overlap (3-month windows), so they are not independent events.",
             "## Splits (issue months)", "\n".join(f"- {k}: {a} to {b}" for k, (a, b) in SPLITS.items()),
             "## Class balance", table(balance("split")),
             "## Class balance by state (all splits)", table(balance("state")),
             "## Missing values (% of rows)"]
    path = config.PROCESSED / "climate_monthly_india.csv"
    if path.exists():
        feats = climate_features(pd.read_csv(path))
        data = data.merge(feats, on=["state", "month"], how="left", validate="one_to_one")
        cols = [c for c in feats.columns if c not in ("state", "month")]
        miss = data.groupby("split", sort=False)[cols].apply(lambda x: x.isna().mean() * 100).round(2)
        parts.append(table(miss.T.rename_axis("feature").reset_index()))
    else:
        parts.append("Not computed: data/processed/climate_monthly_india.csv is missing.")
    parts += ["## Baselines (no ML)", table(baselines(data))]
    data.to_csv(config.PROCESSED / "model_table_india.csv", index=False)
    (config.DOCS / "dataset_summary.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("Wrote docs/dataset_summary.md")


if __name__ == "__main__":
    main()
