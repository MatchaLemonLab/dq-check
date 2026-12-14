from dataclasses import dataclass
from pathlib import Path

import yaml

EXIT_CONFIG_ERROR = 2

VALID_TYPES = {"integer", "float", "date", "string"}
VALID_RULE_KEYS = {"type", "required", "unique", "min", "max", "allowed", "format"}


class ConfigError(Exception):
    """Raised when the rules file is missing or invalid."""


@dataclass
class ColumnRule:
    name: str
    type: str | None = None
    required: bool = False
    unique: bool = False
    min: float | None = None
    max: float | None = None
    allowed: list[str] | None = None
    format: str | None = None


def load_rules(path: str) -> list[ColumnRule]:
    file_path = Path(path)
    if not file_path.exists():
        raise ConfigError(f"Rules file not found: {path}")

    try:
        data = yaml.safe_load(file_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML syntax: {e}") from e

    if not isinstance(data, dict) or not isinstance(data.get("columns"), dict):
        raise ConfigError("Rules file must have a 'columns' mapping at the top level.")

    rules = []
    for column, spec in data["columns"].items():
        rules.append(_parse_column_rule(str(column), spec))
    return rules


def _parse_column_rule(column: str, spec: object) -> ColumnRule:
    if spec is None:
        spec = {}
    if not isinstance(spec, dict):
        raise ConfigError(f"Rules for column '{column}' must be a mapping.")

    unknown = set(spec) - VALID_RULE_KEYS
    if unknown:
        raise ConfigError(
            f"Unknown rule(s) for column '{column}': {', '.join(sorted(unknown))}"
        )

    rule_type = spec.get("type")
    if rule_type is not None and rule_type not in VALID_TYPES:
        raise ConfigError(
            f"Invalid type '{rule_type}' for column '{column}'. "
            f"Use one of: {', '.join(sorted(VALID_TYPES))}"
        )

    allowed = spec.get("allowed")
    if allowed is not None:
        if not isinstance(allowed, list):
            raise ConfigError(f"'allowed' for column '{column}' must be a list.")
        allowed = [str(v) for v in allowed]

    for key in ("min", "max"):
        value = spec.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise ConfigError(f"'{key}' for column '{column}' must be a number.")

    return ColumnRule(
        name=column,
        type=rule_type,
        required=bool(spec.get("required", False)),
        unique=bool(spec.get("unique", False)),
        min=spec.get("min"),
        max=spec.get("max"),
        allowed=allowed,
        format=spec.get("format"),
    )


def validate_rules_against_columns(
    rules: list[ColumnRule], columns: list[str]
) -> None:
    """Raise ConfigError if a rule refers to a column the data does not have."""
    missing = [r.name for r in rules if r.name not in columns]
    if missing:
        raise ConfigError(
            f"Rules refer to columns not found in the data: {', '.join(missing)}"
        )