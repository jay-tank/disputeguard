"""Thin CLI wrapper over disputeguard.core.check_evidence."""
from __future__ import annotations

import argparse
import json
import sys

from disputeguard.core import check_evidence
from disputeguard.render import to_json, to_text


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="disputeguard")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="Check a dispute-evidence bundle")
    check_parser.add_argument("evidence_file", help="Path to a JSON file of evidence slots")
    check_parser.add_argument("--reason-code", required=True)
    check_parser.add_argument("--deadline", required=True, help="YYYY-MM-DD representment deadline")
    check_parser.add_argument("--json", action="store_true", help="Force JSON output")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "check":
        with open(args.evidence_file) as f:
            evidence = json.load(f)

        report = check_evidence(
            reason_code=args.reason_code,
            deadline=args.deadline,
            evidence=evidence,
            provider=None,  # CLI defaults to rules-only; see docs/USAGE.md for --provider wiring
        )

        use_json = args.json or not sys.stdout.isatty()
        print(to_json(report) if use_json else to_text(report))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
