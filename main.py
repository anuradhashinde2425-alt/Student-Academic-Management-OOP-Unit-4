"""Entry point for the Object-Oriented Student Academic Management System."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.cli import run_cli
from src.storage import DEFAULT_DATA_DIR, DEFAULT_REPORTS_DIR


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Student Academic Management System (Object-Oriented CLI)"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Directory for CSV and text data persistence (default: data/).",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=DEFAULT_REPORTS_DIR,
        help="Directory for generated text reports (default: reports/).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_cli(data_dir=args.data_dir, reports_dir=args.reports_dir)


if __name__ == "__main__":
    main()
