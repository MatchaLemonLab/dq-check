import json

from dq_check.checks import DuplicateResult, MissingResult, Violation
from dq_check.report import build_summary, write_html, write_json


def _summary(violations):
    return build_summary(
        "data.csv",
        3,
        [MissingResult("a", 1, 1 / 3)],
        DuplicateResult(["a"], 0, []),
        violations,
    )


def test_write_json_contains_violations(tmp_path):
    out = tmp_path / "report.json"
    v = Violation(3, "age", "type", "abc", "not an integer")

    write_json(_summary([v]), str(out))

    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["passed"] is False
    assert data["violation_count"] == 1
    assert data["violations"][0]["value"] == "abc"


def test_write_html_escapes_values(tmp_path):
    out = tmp_path / "report.html"
    v = Violation(2, "name", "allowed", "<script>alert(1)</script>", "bad")

    write_html(_summary([v]), str(out))

    html = out.read_text(encoding="utf-8")
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_write_html_passed_status(tmp_path):
    out = tmp_path / "report.html"

    write_html(_summary([]), str(out))

    html = out.read_text(encoding="utf-8")
    assert "PASSED" in html
    assert "No violations" in html