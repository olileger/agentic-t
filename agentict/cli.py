from __future__ import annotations

import argparse
import sys
from pathlib import Path

from agentict.monitor import WatchlistFormatError, monitor_watchlist, render_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agentict")
    subparsers = parser.add_subparsers(dest="command", required=True)

    monitor_parser = subparsers.add_parser(
        "monitor",
        help="Run one-time PESTLE signal monitoring for a markdown watchlist",
    )
    monitor_parser.add_argument("--file", required=True, help="Path to markdown watchlist file")
    monitor_parser.set_defaults(handler=_run_monitor)
    return parser


def _run_monitor(args: argparse.Namespace) -> int:
    watchlist_path = Path(args.file)
    try:
        markdown = watchlist_path.read_text(encoding="utf-8")
        rows = monitor_watchlist(markdown)
        print(render_report(rows))
        return 0
    except FileNotFoundError:
        print(f"Error: watchlist file not found: {watchlist_path}", file=sys.stderr)
        return 2
    except WatchlistFormatError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
