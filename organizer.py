from __future__ import annotations

import argparse
import sys
from pathlib import Path

from organizer_cli.organizer import organize_directory
from organizer_cli.rules import ruleset_from_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="organizer.py",
        description="Organize files in a target directory into subfolders by file extension.",
    )
    parser.add_argument(
        "target_dir",
        help="Target directory to scan (non-recursive in MVP).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without moving files.",
    )
    parser.add_argument(
        "--rules-config",
        default=None,
        help="Optional JSON file to override/add extension → category rules.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    target_path = Path(args.target_dir).expanduser().resolve()
    rules = ruleset_from_path(args.rules_config)

    try:
        result = organize_directory(target_path, dry_run=args.dry_run, rules=rules)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Error: I/O failure: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Error: unexpected failure: {exc}", file=sys.stderr)
        return 2

    print(
        "Summary: "
        f"moved={result.moved}, "
        f"renamed={result.renamed}, "
        f"skipped={result.skipped}, "
        f"failed={result.failed}"
    )
    return 0 if result.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

