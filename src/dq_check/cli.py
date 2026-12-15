import argparse

from dq_check import __version__
from dq_check.checks import check_duplicates, check_missing, check_rules
from dq_check.loader import load_csv
from dq_check.config import ConfigError, EXIT_CONFIG_ERROR, load_rules, validate_rules_against_columns
from dq_check.report import build_summary, write_html, write_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dq-check",
        description="Data quality check tool for CSV files.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    subparsers = parser.add_subparsers(dest="command")

    run = subparsers.add_parser("run", help="Run checks on a CSV file.")
    run.add_argument("path", help="Path to the CSV file.")
    run.add_argument("--config", help="Path to the YAML rules file.")
    run.add_argument("--output", help="Path to the output report.")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    if args.command == "run":
        rules = []
        if args.config:
            try:
                rules = load_rules(args.config)
            except ConfigError as e:
                print(f"[dq-check] config error: {e}")
                raise SystemExit(EXIT_CONFIG_ERROR)

        try:
            df = load_csv(args.path)
        except FileNotFoundError as e:
            print(f"[dq-check] error: {e}")
            raise SystemExit(3)

        try:
            validate_rules_against_columns(rules, list(df.columns))
        except ConfigError as e:
            print(f"[dq-check] config error: {e}")
            raise SystemExit(EXIT_CONFIG_ERROR)

        print(f"[dq-check] target: {args.path} ({len(df)} rows)")
        if args.config:
            print(f"[dq-check] rules: {args.config} ({len(rules)} columns)")

        try:
            df = load_csv(args.path)
        except FileNotFoundError as e:
            print(f"[dq-check] error: {e}")
            raise SystemExit(1)

        print()
        print("== Missing values ==")
        for r in check_missing(df):
            print(f"{r.column:<14} {r.missing_count:>3}  ({r.missing_rate:.1%})")

        print()
        print("== Duplicates (all columns) ==")
        dup = check_duplicates(df)
        print(f"duplicated rows: {dup.duplicate_count}")
        if dup.duplicate_rows:
            print(f"rows (CSV line numbers): {dup.duplicate_rows}")

        print()
        print("== Duplicates (key: id) ==")
        dup_id = check_duplicates(df, ["id"])
        print(f"duplicated rows: {dup_id.duplicate_count}")
        if dup_id.duplicate_rows:
            print(f"rows (CSV line numbers): {dup_id.duplicate_rows}")

        violations = []
        if rules:
            violations = check_rules(df, rules)
            print()
            print("== Rule violations ==")
            if not violations:
                print("none")
            for v in violations:
                shown = "(missing)" if v.value is None else repr(v.value)
                print(f"line {v.row:>3}  {v.column:<12} {v.rule:<9} {shown}  {v.message}")
            print(f"total violations: {len(violations)}")

        if args.output:
            summary = build_summary(
                args.path,
                len(df),
                check_missing(df),
                check_duplicates(df),
                violations,
            )
            try:
                if args.output.lower().endswith(".json"):
                    write_json(summary, args.output)
                elif args.output.lower().endswith((".html", ".htm")):
                    write_html(summary, args.output)
                else:
                    print("[dq-check] error: --output must end with .html or .json")
                    raise SystemExit(2)
            except OSError as e:
                print(f"[dq-check] error: cannot write report: {e}")
                raise SystemExit(3)
            print(f"[dq-check] report written: {args.output}")
        
        if violations:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
