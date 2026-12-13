from dataclasses import dataclass

import pandas as pd


@dataclass
class MissingResult:
    column: str
    missing_count: int
    missing_rate: float


def check_missing(df: pd.DataFrame) -> list[MissingResult]:
    """Count missing values per column."""
    total = len(df)
    results = []
    for column in df.columns:
        count = int(df[column].isna().sum())
        rate = count / total if total > 0 else 0.0
        results.append(MissingResult(column, count, rate))
    return results