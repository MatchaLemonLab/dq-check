import pytest

from dq_check.config import (
    ConfigError,
    load_rules,
    validate_rules_against_columns,
)


def write(tmp_path, text):
    path = tmp_path / "rules.yaml"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_load_rules_valid(tmp_path):
    path = write(tmp_path, "columns:\n  age:\n    type: integer\n    min: 0\n")

    rules = load_rules(path)

    assert len(rules) == 1
    assert rules[0].name == "age"
    assert rules[0].type == "integer"
    assert rules[0].min == 0


def test_load_rules_file_missing():
    with pytest.raises(ConfigError):
        load_rules("no_such_rules.yaml")


def test_load_rules_unknown_key(tmp_path):
    path = write(tmp_path, "columns:\n  age:\n    minn: 0\n")

    with pytest.raises(ConfigError, match="Unknown rule"):
        load_rules(path)


def test_load_rules_invalid_type(tmp_path):
    path = write(tmp_path, "columns:\n  age:\n    type: number\n")

    with pytest.raises(ConfigError, match="Invalid type"):
        load_rules(path)


def test_load_rules_missing_columns_key(tmp_path):
    path = write(tmp_path, "foo: bar\n")

    with pytest.raises(ConfigError):
        load_rules(path)


def test_validate_rules_against_columns():
    rules = load_rules_from_names(["id", "ghost"])

    with pytest.raises(ConfigError, match="ghost"):
        validate_rules_against_columns(rules, ["id", "name"])


def load_rules_from_names(names):
    from dq_check.config import ColumnRule

    return [ColumnRule(name=n) for n in names]