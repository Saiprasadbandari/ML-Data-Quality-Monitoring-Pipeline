"""Unit tests for ingestion helpers."""
import pandas as pd
import pytest

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dags"))

from ingestion_utils import (
    compute_criticality,
    should_alert,
    split_good_bad,
)


def test_missing_column_is_high():
    assert compute_criticality(10, 0, missing_column=True) == "high"


def test_over_50_percent_is_high():
    assert compute_criticality(10, 6, missing_column=False) == "high"


def test_exactly_50_percent_is_medium():
    assert compute_criticality(10, 5, missing_column=False) == "medium"


def test_between_10_and_50_is_medium():
    assert compute_criticality(10, 3, missing_column=False) == "medium"


def test_under_10_percent_is_low():
    assert compute_criticality(100, 5, missing_column=False) == "low"


def test_no_errors_is_none():
    assert compute_criticality(10, 0, missing_column=False) == "none"


def test_empty_dataframe_is_none():
    assert compute_criticality(0, 0, missing_column=False) == "none"


def test_missing_column_overrides_zero_invalid_rows():
    assert compute_criticality(100, 0, missing_column=True) == "high"


def test_only_medium_high_alert():
    assert should_alert("high") is True
    assert should_alert("medium") is True
    assert should_alert("low") is False
    assert should_alert("none") is False


def test_split_good_bad_counts():
    df = pd.DataFrame({"a": [1, 2, 3, 4]})
    out = split_good_bad(df, [False, True, False, True])
    assert len(out["good"]) == 2
    assert len(out["bad"]) == 2


def test_split_good_bad_preserves_values():
    df = pd.DataFrame({"a": [10, 20, 30]})
    out = split_good_bad(df, [False, True, False])
    assert list(out["good"]["a"]) == [10, 30]
    assert list(out["bad"]["a"]) == [20]


def test_split_all_good():
    df = pd.DataFrame({"x": [1, 2, 3]})
    out = split_good_bad(df, [False, False, False])
    assert len(out["good"]) == 3
    assert len(out["bad"]) == 0


def test_split_all_bad():
    df = pd.DataFrame({"x": [1, 2, 3]})
    out = split_good_bad(df, [True, True, True])
    assert len(out["good"]) == 0
    assert len(out["bad"]) == 3
