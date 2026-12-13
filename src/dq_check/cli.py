import argparse

from dq_check import __version__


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
        print(f"[dq-check] target: {args.path}")
        print("checks are not implemented yet.")


if __name__ == "__main__":
    main()