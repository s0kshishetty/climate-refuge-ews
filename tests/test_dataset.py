"""Offline tests with tiny fixtures (never used as project data)."""
import pandas as pd
from pipeline import dataset, ifi


def test_label_uses_only_next_three_months():
    ev = pd.DataFrame({"state": ["Goa"], "start": pd.to_datetime(["2000-05-10"])})
    d = dataset.labels(ev)
    got = d[(d.state == "Goa") & (d.flood_recorded_next_3m == 1)].month.astype(str).tolist()
    assert got == ["2000-02", "2000-03", "2000-04"]


def test_purge():
    m = pd.Series(pd.PeriodIndex(["2012-09", "2012-10", "2012-12", "2013-01"], freq="M"))
    assert dataset.assign_split(m).fillna("purged").tolist() == ["train", "purged", "purged", "validation"]


def test_features_do_not_see_future():
    months = pd.period_range("2000-01", "2010-12", freq="M").astype(str)
    c = pd.DataFrame({"region": "Goa", "month": months, **{v: range(len(months)) for v in dataset.VARS}})
    full, cut = dataset.climate_features(c), dataset.climate_features(c.iloc[:90])
    pd.testing.assert_frame_equal(full.iloc[:90], cut)


def test_new_aliases():
    df = pd.DataFrame({"UEI": ["a"], "State": ["Madras, East Rajasthan"], "Start Date": ["22-10-1969 00:00"],
                       "Human Displaced": [None]})
    assert ifi.explode_states(df).state.tolist() == ["Tamil Nadu", "Rajasthan"]
