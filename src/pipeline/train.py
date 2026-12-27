"""Train and compare three models. Every choice is made on validation data only."""
import json
from datetime import datetime, timezone
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from . import config, dataset

Y = "flood_recorded_next_3m"
MODELS = config.ROOT / "models"
BASELINE = "state + month history"


def candidates():
    for c in (0.01, 0.1, 1.0):
        yield "logistic_regression", f"C={c}", make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=5000))
    for leaf in (10, 30, 100):
        yield "random_forest", f"min_leaf={leaf}", RandomForestClassifier(
            n_estimators=300, min_samples_leaf=leaf, random_state=42, n_jobs=-1)
    for n, depth in ((100, 2), (200, 2), (100, 3)):
        yield "gradient_boosting", f"trees={n}, depth={depth}", GradientBoostingClassifier(
            n_estimators=n, max_depth=depth, learning_rate=0.03, random_state=42)


def features(data):
    """Returns two feature tables: without and with climate. No flood-history inputs."""
    angle = 2 * np.pi * data.month.dt.month / 12
    base = pd.DataFrame({"month_sin": np.sin(angle), "month_cos": np.cos(angle)}, index=data.index)
    for state in config.STATES:
        base[f"state_{state}"] = (data.state == state).astype(int)
    climate = [f"{v}{s}" for v in dataset.VARS for s in ("", "_anomaly", "_3m")]
    return {"season_state": base, "season_state_climate": pd.concat([base, data[climate]], axis=1)}


def best_threshold(y, p):
    cuts = np.unique(np.quantile(p, np.linspace(0, 1, 201)))
    return float(max(cuts, key=lambda t: 2 * ((p >= t) & (y == 1)).sum() / max(1, (p >= t).sum() + y.sum())))


def score(y, p, threshold):
    return {"roc_auc": round(roc_auc_score(y, p), 3), "pr_auc": round(average_precision_score(y, p), 3),
            "precision": round(precision_score(y, p >= threshold, zero_division=0), 3),
            "recall": round(recall_score(y, p >= threshold, zero_division=0), 3),
            "brier": round(brier_score_loss(y, p), 4)}


def run(data):
    X = features(data)
    complete = X["season_state_climate"].notna().all(axis=1)  # drops 1981-1985, same rows for every model
    train = (data.split == "train") & complete
    val = data.split == "validation"
    if not complete[data.split != "train"].all():
        raise ValueError("Climate features are missing after the training period.")
    rows, chosen = [], {}
    for feature_set, table_x in X.items():
        for name, setting, model in candidates():
            model.fit(table_x[train], data.loc[train, Y])
            p = model.predict_proba(table_x[val])[:, 1]
            brier = brier_score_loss(data.loc[val, Y], p)
            key = (name, feature_set)
            if key not in chosen or brier < chosen[key]["val_brier"]:
                chosen[key] = {"val_brier": brier, "setting": setting, "model": model,
                               "threshold": best_threshold(data.loc[val, Y], p)}
    for (name, feature_set), c in chosen.items():
        for split in ("validation", "test", "separate_2021_2023"):
            m = data.split == split
            p = c["model"].predict_proba(X[feature_set][m])[:, 1]
            rows.append({"model": name, "features": feature_set, "setting": c["setting"], "split": split,
                         **score(data.loc[m, Y], p, c["threshold"])})
    # the saved model must use climate; pick it by validation Brier score only
    key = min((k for k in chosen if k[1] == "season_state_climate"), key=lambda k: chosen[k]["val_brier"])
    return pd.DataFrame(rows), key, chosen[key], list(X[key[1]].columns)


def main():
    path = config.PROCESSED / "model_table_india.csv"
    if not path.exists():
        raise SystemExit("Run python -m pipeline.dataset first.")
    data = pd.read_csv(path)
    data["month"] = pd.PeriodIndex(data.month, freq="M")
    if "T2M_anomaly" not in data:
        raise SystemExit("The table has no climate features. Download climate data and rebuild it.")
    results, key, best, columns = run(data)
    base = dataset.baselines(data)
    base = base[base.baseline == BASELINE].drop(columns="threshold").rename(columns={"baseline": "model"})
    base_val = float(base.loc[base.split == "validation", "brier"].iloc[0])
    beats = bool(best["val_brier"] < base_val)
    MODELS.mkdir(exist_ok=True)
    joblib.dump(best["model"], MODELS / "flood_model.joblib")
    meta = {"model": key[0], "setting": best["setting"], "features": columns, "threshold": best["threshold"],
            "beats_baseline_on_validation": beats, "sklearn_version": sklearn.__version__,
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "target": "At least one IFI-recorded flood starting in the next 3 months"}
    (MODELS / "flood_model.json").write_text(json.dumps(meta, indent=2))
    report = "\n\n".join([
        "# Model results",
        "Target: a flood recorded in IFI in the next 3 months. 0 means none recorded, not none occurred.",
        "Models are trained on 1986-2012. Settings and thresholds were chosen on validation only.",
        "## Baseline to beat", dataset.table(base),
        "## Models", dataset.table(results),
        "## Saved model",
        f"{key[0]} ({best['setting']}). Beats the baseline on validation Brier score: {'yes' if beats else 'NO'}.",
    ])
    (config.DOCS / "model_results.md").write_text(report + "\n", encoding="utf-8")
    print("Wrote docs/model_results.md and models/flood_model.joblib")


if __name__ == "__main__":
    main()
