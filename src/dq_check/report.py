import json
from dataclasses import asdict
from html import escape
from pathlib import Path

from dq_check.checks import DuplicateResult, MissingResult, Violation


def build_summary(
    path: str,
    total_rows: int,
    missing: list[MissingResult],
    duplicates: DuplicateResult,
    violations: list[Violation],
) -> dict:
    return {
        "target": path,
        "total_rows": total_rows,
        "missing": [asdict(m) for m in missing],
        "duplicates": asdict(duplicates),
        "violations": [asdict(v) for v in violations],
        "violation_count": len(violations),
        "passed": len(violations) == 0,
    }


def write_json(summary: dict, output: str) -> None:
    Path(output).write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_html(summary: dict, output: str) -> None:
    status = "PASSED" if summary["passed"] else "FAILED"
    color = "#2e7d32" if summary["passed"] else "#c62828"

    missing_rows = "".join(
        f"<tr><td>{escape(m['column'])}</td><td>{m['missing_count']}</td>"
        f"<td>{m['missing_rate']:.1%}</td></tr>"
        for m in summary["missing"]
    )

    violation_rows = "".join(
        f"<tr><td>{v['row']}</td><td>{escape(v['column'])}</td>"
        f"<td>{escape(v['rule'])}</td>"
        f"<td>{escape('(missing)' if v['value'] is None else v['value'])}</td>"
        f"<td>{escape(v['message'])}</td></tr>"
        for v in summary["violations"]
    )
    if not violation_rows:
        violation_rows = '<tr><td colspan="5">No violations</td></tr>'

    dup = summary["duplicates"]
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>dq-check report</title>
<style>
  body {{ font-family: sans-serif; margin: 2rem; color: #222; }}
  h1 {{ margin-bottom: 0.2rem; }}
  .status {{ color: {color}; font-weight: bold; font-size: 1.2rem; }}
  table {{ border-collapse: collapse; margin: 0.5rem 0 1.5rem; }}
  th, td {{ border: 1px solid #ccc; padding: 4px 10px; text-align: left; }}
  th {{ background: #f3f3f3; }}
</style>
</head>
<body>
<h1>dq-check report</h1>
<p>Target: {escape(summary['target'])} ({summary['total_rows']} rows)</p>
<p class="status">{status} - {summary['violation_count']} violation(s)</p>

<h2>Rule violations</h2>
<table>
<tr><th>Line</th><th>Column</th><th>Rule</th><th>Value</th><th>Message</th></tr>
{violation_rows}
</table>

<h2>Missing values</h2>
<table>
<tr><th>Column</th><th>Count</th><th>Rate</th></tr>
{missing_rows}
</table>

<h2>Duplicates</h2>
<p>Key: {escape(', '.join(dup['key_columns']))} /
duplicated rows: {dup['duplicate_count']}
(lines: {escape(str(dup['duplicate_rows']))})</p>
</body>
</html>
"""
    Path(output).write_text(html, encoding="utf-8")
    