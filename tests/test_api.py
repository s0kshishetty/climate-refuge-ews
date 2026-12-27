"""Offline API test with fixture numbers only."""
import pandas as pd
from fastapi.testclient import TestClient
from api import main
from pipeline import predict


def test_bands():
    assert [predict.risk_level(p) for p in (0.249, 0.25, 0.5, 0.75)] == ["Low", "Moderate", "High", "Critical"]


def test_endpoints(monkeypatch):
    frame = pd.DataFrame({"state": ["Goa"], "month": pd.PeriodIndex(["2026-11"], freq="M"), "probability": [0.3],
                          "risk_level": ["Moderate"], "period": ["recent"], "flood_recorded": [None]})
    monkeypatch.setattr(main, "data", lambda: frame)
    api = TestClient(main.app)
    r = api.get("/api/predictions?year=2026&month=11").json()["results"][0]
    assert r["forecast_to"] == "2027-02" and r["flood_recorded"] is None
    assert api.get("/api/predictions?year=2000&month=1").status_code == 404
    assert api.get("/api/countries/JPN/states").json() == []
    assert len(api.get("/api/countries/IND/states").json()) == 28
