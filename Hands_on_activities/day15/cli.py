from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path
import sys

from dotenv import load_dotenv

from gradebook import (
    DEFAULT_STATE_FILE,
    GradebookError,
    TraineeRecord,
    fetch,
    list_records,
    load,
    load_file,
    save,
    summarise,
)

load_dotenv()

logging.basicConfig(
    level=getattr(logging, os.environ.get("LOG_LEVEL", "INFO").upper(), logging.INFO),
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gradebook", description="Trainee Gradebook CLI")
    parser.add_argument(
        "--state",
        default=DEFAULT_STATE_FILE,
        help="Path to JSON state file (default: gradebook_state.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("load", help="Load records from a text file")
    p_load.add_argument("path", help="Path to records file")

    p_add = sub.add_parser("add", help="Add a single trainee record")
    p_add.add_argument("name", help="Trainee name")
    p_add.add_argument("score", type=int, help="Numeric score (0-100)")

    p_list = sub.add_parser("list", help="List trainee records")
    p_list.add_argument("--passing", action="store_true", help="Show only passing records")
    p_list.add_argument(
        "--sort-by",
        choices=("score", "name"),
        default="score",
        help="Sort order (default: score)",
    )

    sub.add_parser("report", help="Print summary statistics and grade distribution")

    p_fetch = sub.add_parser("fetch", help="Fetch supplementary trainee profile from API")
    p_fetch.add_argument("id", type=int, help="Remote user ID")

    p_save_state = sub.add_parser("save-state", help="Persist current gradebook state to JSON")
    p_save_state.add_argument("path", nargs="?", default=None, help="Destination JSON path")

    p_load_state = sub.add_parser("load-state", help="Restore gradebook state from JSON")
    p_load_state.add_argument("path", help="Source JSON path")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    state_path = Path(args.state)

    try:
        if args.command == "load":
            loaded, skipped = load_file(args.path)
            save(loaded, state_path)
            print(f"loaded {len(loaded)} records (skipped {skipped} bad rows)")

        elif args.command == "add":
            records = load(state_path)
            record = TraineeRecord(name=args.name, score=args.score)
            records.append(record)
            save(records, state_path)
            print(f"added {record}")

        elif args.command == "list":
            records = load(state_path)
            for rec in list_records(records, passing_only=args.passing, sort_by=args.sort_by):
                print(rec)

        elif args.command == "report":
            records = load(state_path)
            print(summarise(records))

        elif args.command == "fetch":
            profile = fetch(args.id)
            if profile is None:
                print(f"error: unable to fetch supplementary record for id={args.id}", file=sys.stderr)
                return 1
            print(f"Fetched #{profile.get('id')}: {profile.get('name')} <{profile.get('email')}>")

        elif args.command == "save-state":
            records = load(state_path)
            dest = Path(args.path) if args.path else state_path
            saved_path = save(records, dest)
            print(f"saved {len(records)} records to {saved_path}")

        elif args.command == "load-state":
            restored = load(args.path)
            save(restored, state_path)
            print(f"restored {len(restored)} records from {args.path}")

        return 0

    except GradebookError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

