import pandas as pd

from dq_check.checks import check_duplicates, check_missing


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
