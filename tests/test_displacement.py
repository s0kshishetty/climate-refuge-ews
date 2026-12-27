"""Offline test with fixture rows."""
import pandas as pd
from pipeline.displacement import country_year


def test_filters_and_keeps_missing_years():
    ev = pd.DataFrame({"iso3": ["PHL", "PHL", "PHL", "USA"], "year": [2008, 2008, 2009, 2009],
                       "hazard_category_name": ["Weather related", "Weather related", "Geophysical", "Weather related"],
                       "hazard_type_name": ["Storm", "Flood", "Earthquake", "Storm"],
                       "new_displacement": [100, 50, 999, 7]})
    _, out = country_year(ev)
    phl = out[out.iso3 == "PHL"].set_index("year")
    assert phl.loc[2008, "displaced"] == 150 and phl.loc[2008, "storm_events"] == 1
    assert not phl.loc[2009, "has_record"] and pd.isna(phl.loc[2009, "displaced"])
    assert "USA" not in set(out.iso3)
