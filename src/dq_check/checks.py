from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from dq_check.config import ColumnRule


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
@dataclass
class Violation:
    row: int  # CSV line number (header is line 1)
    column: str
    rule: str
    value: str | None
    message: str


def _is_integer(value: str) -> bool:
    try:
        int(value.strip())
        return True
    except ValueError:
        return False


def _is_float(value: str) -> bool:
    try:
        float(value.strip())
        return True
    except ValueError:
        return False


def _is_date(value: str, fmt: str) -> bool:
    try:
        datetime.strptime(value.strip(), fmt)
        return True
    except ValueError:
        return False


def check_rules(df: pd.DataFrame, rules: list[ColumnRule]) -> list[Violation]:
    """Check every rule and return all violations found."""
    violations: list[Violation] = []

    for rule in rules:
        series = df[rule.name]

        for index, value in series.items():
            row = int(index) + 2

            if pd.isna(value):
                if rule.required:
                    violations.append(
                        Violation(row, rule.name, "required", None, "value is missing")
                    )
                continue  # other rules are skipped for missing values

            if rule.type == "integer" and not _is_integer(value):
                violations.append(
                    Violation(row, rule.name, "type", value, "not an integer")
                )
                continue
            if rule.type == "float" and not _is_float(value):
                violations.append(
                    Violation(row, rule.name, "type", value, "not a number")
                )
                continue
            if rule.type == "date":
                fmt = rule.format or "%Y-%m-%d"
                if not _is_date(value, fmt):
                    violations.append(
                        Violation(
                            row, rule.name, "type", value, f"not a date ({fmt})"
                        )
                    )
                    continue

            if rule.min is not None or rule.max is not None:
                if _is_float(value):
                    number = float(value)
                    if rule.min is not None and number < rule.min:
                        violations.append(
                            Violation(
                                row, rule.name, "min", value, f"less than {rule.min}"
                            )
                        )
                    if rule.max is not None and number > rule.max:
                        violations.append(
                            Violation(
                                row, rule.name, "max", value, f"greater than {rule.max}"
                            )
                        )

            if rule.allowed is not None and value not in rule.allowed:
                violations.append(
                    Violation(
                        row,
                        rule.name,
                        "allowed",
                        value,
                        f"not in {rule.allowed}",
                    )
                )

        if rule.unique:
            non_missing = series.dropna()
            dup_mask = non_missing.duplicated(keep="first")
            for index in non_missing.index[dup_mask]:
                violations.append(
                    Violation(
                        int(index) + 2,
                        rule.name,
                        "unique",
                        non_missing[index],
                        "duplicate value",
                    )
                )

        return sorted(violations, key=lambda v: (v.row, v.column))
