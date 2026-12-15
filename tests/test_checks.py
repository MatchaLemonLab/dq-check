import pandas as pd

from dq_check.checks import check_duplicates, check_missing, check_rules
from dq_check.config import ColumnRule


def test_check_missing_counts_and_rates():
    df = pd.DataFrame(
        {
            "a": ["1", None, "3", None],
            "b": ["x", "y", "z", "w"],
        }
    )

    results = {r.column: r for r in check_missing(df)}

    assert results["a"].missing_count == 2
    assert results["a"].missing_rate == 0.5
    assert results["b"].missing_count == 0
    assert results["b"].missing_rate == 0.0


def test_check_missing_empty_dataframe():
    df = pd.DataFrame({"a": []})

    results = check_missing(df)

    assert results[0].missing_count == 0
    assert results[0].missing_rate == 0.0

def test_check_duplicates_all_columns():
    df = pd.DataFrame({"id": ["1", "2", "2"], "name": ["a", "b", "b"]})

    result = check_duplicates(df)

    assert result.duplicate_count == 1
    assert result.duplicate_rows == [4]

def test_check_duplicates_by_key():
    df = pd.DataFrame({"id": ["1", "2", "2"], "name": ["a", "b", "c"]})

    assert check_duplicates(df).duplicate_count == 0
    result = check_duplicates(df, ["id"])
    assert result.duplicate_count == 1
    assert result.duplicate_rows == [4]

def test_check_duplicates_none():
    df = pd.DataFrame({"id": ["1", "2", "3"]})

    result = check_duplicates(df)

    assert result.duplicate_count == 0
    assert result.duplicate_rows == []

def _rules_for(df, **kwargs):
    return check_rules(df, [ColumnRule(name="x", **kwargs)])


def test_required_detects_missing():
    df = pd.DataFrame({"x": ["a", None]})

    result = _rules_for(df, required=True)

    assert [(v.row, v.rule) for v in result] == [(3, "required")]


def test_type_integer_detects_text():
    df = pd.DataFrame({"x": ["1", "abc", "3"]})

    result = _rules_for(df, type="integer")

    assert [(v.row, v.rule, v.value) for v in result] == [(3, "type", "abc")]


def test_type_date_detects_invalid_date():
    df = pd.DataFrame({"x": ["2024-01-15", "2024-13-45"]})

    result = _rules_for(df, type="date", format="%Y-%m-%d")

    assert [(v.row, v.rule) for v in result] == [(3, "type")]


def test_min_max_detects_out_of_range():
    df = pd.DataFrame({"x": ["-5", "10", "200"]})

    result = _rules_for(df, type="integer", min=0, max=120)

    assert [(v.row, v.rule) for v in result] == [(2, "min"), (4, "max")]


def test_allowed_detects_unknown_value():
    df = pd.DataFrame({"x": ["M", "F", "X"]})

    result = _rules_for(df, allowed=["M", "F"])

    assert [(v.row, v.value) for v in result] == [(4, "X")]


def test_unique_detects_duplicates():
    df = pd.DataFrame({"x": ["1", "2", "2", None, None]})

    result = _rules_for(df, unique=True)

    assert [(v.row, v.rule) for v in result] == [(4, "unique")]


def test_text_value_is_not_reported_as_out_of_range():
    df = pd.DataFrame({"x": ["abc"]})

    result = _rules_for(df, type="integer", min=0)

    assert [v.rule for v in result] == ["type"]

def test_check_rules_covers_all_rules_and_sorts_by_row():
    df = pd.DataFrame({"a": ["1", "x"], "b": ["Z", "M"]})
    rules = [
        ColumnRule(name="a", type="integer"),
        ColumnRule(name="b", allowed=["M"]),
    ]

    result = check_rules(df, rules)

    assert [(v.row, v.column) for v in result] == [(2, "b"), (3, "a")]