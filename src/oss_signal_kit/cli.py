"""Command-line interface for OSS Signal Kit."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Sequence

from .application import generate_application_draft, load_profile
from .github_export import JsonInputError, load_items, load_json
from .metrics import summarize_repository
from .redact import redact_text
from .report import render_markdown_report


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except JsonInputError as exc:
        parser.exit(2, f"error: {exc}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oss-signal-kit",
        description="Local-first maintainer analytics for open-source projects.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    brief = subcommands.add_parser("brief", help="Generate a Markdown maintainer brief.")
    brief.add_argument("--issues", required=True, help="Path to GitHub issue JSON export.")
    brief.add_argument("--prs", required=True, help="Path to GitHub pull-request JSON export.")
    brief.add_argument("--repo", help="Optional path to GitHub repository JSON export.")
    brief.add_argument("--out", help="Write Markdown report to this file instead of stdout.")
    brief.add_argument("--json-out", help="Write computed metrics to this JSON file.")
    brief.add_argument("--as-of", help="Override report date, YYYY-MM-DD.")
    brief.add_argument("--stale-days", type=int, default=30, help="Days since update before an open item is stale.")
    brief.add_argument("--max-items", type=int, default=8, help="Maximum open issue/PR samples to include.")
    brief.set_defaults(func=run_brief)

    app = subcommands.add_parser("application", help="Generate a truthful application draft.")
    app.add_argument("--profile", required=True, help="Path to project profile JSON.")
    app.add_argument("--summary", help="Optional metrics JSON produced by the brief command.")
    app.add_argument("--out", help="Write draft to this file instead of stdout.")
    app.set_defaults(func=run_application)

    redact = subcommands.add_parser("redact", help="Redact common secrets from a text file.")
    redact.add_argument("--input", required=True, help="Path to log or text file.")
    redact.add_argument("--out", help="Write redacted text to this file instead of stdout.")
    redact.set_defaults(func=run_redact)

    return parser


def run_brief(args: argparse.Namespace) -> int:
    issues = load_items(args.issues, "issues")
    prs = load_items(args.prs, "pullRequests")
    repo = load_json(args.repo) if args.repo else {}
    as_of = _parse_as_of(args.as_of)
    summary = summarize_repository(issues, prs, repo, as_of=as_of, stale_days=args.stale_days)
    report = render_markdown_report(summary, issues, prs, max_items=args.max_items)
    _write_or_print(report, args.out)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def run_application(args: argparse.Namespace) -> int:
    profile = load_profile(args.profile)
    summary = load_json(args.summary) if args.summary else None
    draft = generate_application_draft(profile, summary)
    _write_or_print(draft, args.out)
    return 0


def run_redact(args: argparse.Namespace) -> int:
    text = Path(args.input).read_text(encoding="utf-8")
    _write_or_print(redact_text(text), args.out)
    return 0


def _parse_as_of(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = datetime.strptime(value, "%Y-%m-%d")
    return parsed.replace(tzinfo=timezone.utc)


def _write_or_print(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")
