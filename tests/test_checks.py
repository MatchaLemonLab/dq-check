import pandas as pd

from dq_check.checks import check_missing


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