import pytest

from dq_check.loader import load_csv


def test_load_csv_reads_all_columns_as_strings(tmp_path):
    csv_path = tmp_path / "data.csv"
    csv_path.write_text("id,age\n1,34\n2,abc\n", encoding="utf-8")

    df = load_csv(str(csv_path))

    assert list(df.columns) == ["id", "age"]
    assert df["age"].tolist() == ["34", "abc"]


def test_load_csv_raises_when_file_missing():
    with pytest.raises(FileNotFoundError):
        load_csv("no_such_file.csv")
        