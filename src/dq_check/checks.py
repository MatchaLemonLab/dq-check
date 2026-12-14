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

@dataclass
class DuplicateResult:
    key_columns: list[str]
    duplicate_count: int
    duplicate_rows: list[int]


def check_duplicates(
    df: pd.DataFrame, key_columns: list[str] | None = None
) -> DuplicateResult:
    """Find duplicated rows.

    If key_columns is None, all columns are compared.
    The first occurrence is kept; later ones are reported as duplicates.
    """
    subset = key_columns if key_columns else list(df.columns)
    mask = df.duplicated(subset=subset, keep="first")
    row_numbers = [int(i) + 2 for i in df.index[mask]]
    return DuplicateResult(
        key_columns=subset,
        duplicate_count=int(mask.sum()),
        duplicate_rows=row_numbers,
    )