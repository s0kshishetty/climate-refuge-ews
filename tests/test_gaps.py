"""Offline test with fixture rows."""
import pandas as pd
from pipeline.gaps import classify


def test_gaps_are_named_not_filled():
    g = pd.DataFrame({"iso3": ["A"] * 5 + ["B"], "year": [1, 2, 3, 4, 5, 1],
                      "has_record": [False, True, False, True, False, False]})
    assert classify(g).status.tolist() == ["before_first_record", "recorded", "gap_between_records",
                                           "recorded", "after_last_record", "never_recorded"]
