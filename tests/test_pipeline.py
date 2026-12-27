"""Offline tests. The tiny inputs here are test fixtures only, never project data."""
import pandas as pd
from shapely.geometry import box
from pipeline import config, ifi, nasa_power, points, worldbank, http_cache


def test_lists():
    assert len(config.STATES) == 28 and len(set(config.ASIA)) == 50


def test_fill_value_and_sparse_month():
    days = {"20200101": 1.0, "20200102": -999.0}
    body = {"header": {"fill_value": -999.0}, "properties": {"parameter": {v: days for v in nasa_power.VARS}}}
    d = nasa_power.parse(body)
    assert d.T2M.isna().sum() == 1
    out = nasa_power.monthly(d.rename_axis("date").reset_index().assign(region="x"))
    assert pd.isna(out.PRECTOTCORR[0])


def test_states():
    df = pd.DataFrame({"UEI": ["a"], "State": ["Uttar pradesh, Jammu & Kashmir, Delhi"],
                       "Start Date": ["02-07-1967 00:00"], "Human Displaced": ["M"]})
    out = ifi.explode_states(df)
    assert list(out.state.dropna()) == ["Uttar Pradesh"]  # J&K and Delhi are Union Territories
    assert out.displaced.isna().all() and out.start.dt.month.eq(7).all()


def test_points_inside_and_names():
    assert all(0 < a < 1 and 0 < b < 1 for a, b in points.grid_points(box(0, 0, 1, 1), 3))
    assert points.plain("Mahārāshtra") == "maharashtra"


def test_worldbank_keeps_missing():
    body = [{"pages": 1}, [{"countryiso3code": "IND", "date": "2020", "value": None}]]
    assert worldbank.parse(body, "p")[0]["value"] is None


def test_cache_hides_key_and_reuses(tmp_path, monkeypatch):
    calls = []

    class Reply:
        ok = True
        def json(self):
            return {"n": 1}

    monkeypatch.setattr(config, "CACHE", tmp_path)
    monkeypatch.setattr(http_cache.requests, "get", lambda *a, **k: calls.append(1) or Reply())
    for _ in range(2):
        http_cache.get_json("https://example.test", {"client_id": "SECRET123"}, pause=0)
    assert len(calls) == 1
    assert "SECRET123" not in next(tmp_path.rglob("*.json")).read_text()
