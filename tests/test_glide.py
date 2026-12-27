"""Offline test with fixture rows."""
import pandas as pd
from pipeline.glide_check import clean, compare


def test_codes_and_no_filling():
    raw = pd.DataFrame({"glidenumber": ["FL-2010-1-IND", "FL-2010-1-IND", "TC-2008-2----", "EQ-2010-3-IND"],
                        "geocode": ["---", "---", "---", "IND"], "event": ["FL", "FL", "TC", "EQ"],
                        "year": [2010, 2010, 2008, 2010], "month": [1, 1, 5, 1], "day": [1, 1, 1, 1]})
    used, no_code = clean(raw)
    assert len(used) == 1 and len(no_code) == 1
    gaps = pd.DataFrame({"iso3": ["IND", "IND"], "year": [2010, 2011], "label": ["Insufficient Data"] * 2})
    out = compare(gaps, used)
    assert out.glide_events.tolist() == [1, 0] and set(out.label) == {"Insufficient Data"}
