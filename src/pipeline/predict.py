"""Run the saved model. Every probability comes from predict_proba."""
import json
import joblib
import pandas as pd
from . import config, dataset, train

FIRST_MONTH = pd.Period("2013-01", "M")  # earlier months were used for training


def risk_level(p):
    return "Low" if p < 0.25 else "Moderate" if p < 0.5 else "High" if p < 0.75 else "Critical"


def period(month):
    for name, label in (("validation", "validation"), ("test", "historical_test"),
                        ("separate_2021_2023", "historical_separate")):
        a, b = dataset.SPLITS[name]
        if pd.Period(a, "M") <= month <= pd.Period(b, "M"):
            return label
    return "recent" if month >= pd.Period("2026-01", "M") else "not_evaluated"


def load_model():
    meta = json.loads((train.MODELS / "flood_model.json").read_text())
    return joblib.load(train.MODELS / "flood_model.joblib"), meta


def predictions():
    model, meta = load_model()
    climate = pd.read_csv(config.PROCESSED / "climate_monthly_india.csv")
    recent = config.PROCESSED / "climate_recent_india.csv"
    if recent.exists():
        climate = pd.concat([climate, pd.read_csv(recent)]).drop_duplicates(["region", "month"])
    data = dataset.climate_features(climate)
    data = data[data.month >= FIRST_MONTH].reset_index(drop=True)
    x = train.features(data)["season_state_climate"][meta["features"]]
    complete = x.notna().all(axis=1)  # months with missing climate get no prediction
    out = data.loc[complete, ["state", "month"]].copy()
    out["probability"] = model.predict_proba(x[complete])[:, 1]
    out["risk_level"] = out.probability.map(risk_level)
    out["period"] = out.month.map(period)
    table = config.PROCESSED / "model_table_india.csv"
    known = pd.read_csv(table, usecols=["state", "month", train.Y])
    known["month"] = pd.PeriodIndex(known.month, freq="M")
    return out.merge(known, on=["state", "month"], how="left").rename(columns={train.Y: "flood_recorded"})
