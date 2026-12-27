"""Read-only API for the dashboard."""
from functools import lru_cache
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pipeline import calibration, config, predict

app = FastAPI(title="Flood-record risk API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET"])
NOTE = ("Chance that IFI-Impacts records at least one flood starting in the next 3 months. "
        "No record does not mean no flood. This is not a migration or displacement forecast.")


@lru_cache
def data():
    return predict.predictions()  # restart the server after retraining or new climate data


def rows(frame):
    return [{"state": r.state, "issue_year": r.month.year, "issue_month": r.month.month,
             "forecast_from": str(r.month + 1), "forecast_to": str(r.month + 3),
             "probability": round(float(r.probability), 4), "risk_level": r.risk_level, "period": r.period,
             "flood_recorded": None if pd.isna(r.flood_recorded) else bool(r.flood_recorded)}
            for r in frame.itertuples()]


@app.get("/api/continents")
def continents():
    return ["Asia"]


@app.get("/api/countries")
def countries():
    return [{"iso3": c, "has_predictions": c == "IND"} for c in config.ASIA]


@app.get("/api/countries/{iso3}/states")
def states(iso3: str):
    if iso3 not in config.ASIA:
        raise HTTPException(404, "Unknown country")
    return config.STATES if iso3 == "IND" else []


@app.get("/api/periods")
def periods():
    months = sorted(data().month.unique())
    return {y: [m.month for m in months if m.year == y] for y in sorted({m.year for m in months})}


@app.get("/api/predictions")
def by_month(year: int, month: int):
    d = data()
    found = d[(d.month.dt.year == year) & (d.month.dt.month == month)]
    if found.empty:
        raise HTTPException(404, "No prediction available for this month")
    return {"note": NOTE, "results": rows(found)}


@app.get("/api/states/{state}")
def by_state(state: str, year: int):
    d = data()
    found = d[(d.state == state) & (d.month.dt.year == year)]
    if found.empty:
        raise HTTPException(404, "No prediction available for this state and year")
    return {"note": NOTE, "results": rows(found)}


@app.get("/api/model")
def model_info():
    meta = predict.load_model()[1]
    return {**meta, "note": NOTE, "calibration": calibration.summarise(data()),
            "bands": {"Low": "below 0.25", "Moderate": "0.25 to below 0.50",
                      "High": "0.50 to below 0.75", "Critical": "0.75 or more"}}
