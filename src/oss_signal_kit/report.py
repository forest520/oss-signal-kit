"""Markdown report rendering."""

from __future__ import annotations

from typing import Any

from .github_export import label_names, number, parse_datetime, state_name, title


def render_markdown_report(
    summary: dict[str, Any],
    issues: list[dict[str, Any]],
    pull_requests: list[dict[str, Any]],
    *,
    max_items: int = 8,
) -> str:
    repo = summary["repository"]
    lines = [
        f"# Maintainer Brief: {repo['name']}",
        "",
        f"Generated: {summary['as_of']}",
        "",
        "## Repository",
        "",
        f"- URL: {repo['url'] or 'not provided'}",
        f"- Description: {repo['description'] or 'not provided'}",
        f"- Stars / forks / watchers: {repo['stars']} / {repo['forks']} / {repo['watchers']}",
        f"- Primary language: {repo['primary_language'] or 'not provided'}",
        "",
        "## Queue health",
        "",
        f"- Issues: {summary['issues']['open']} open, {summary['issues']['stale']} stale, median open age {summary['issues']['median_open_age_days']} days",
        f"- Pull requests: {summary['pull_requests']['open']} open, {summary['pull_requests']['review_queue']} awaiting review, {summary['pull_requests']['blocked']} blocked",
        f"- Recent authors in export: {summary['people']['active_authors']}",
        "",
        "## Top labels",
        "",
    ]

    if summary["labels"]:
        lines.extend([f"- {label['name']}: {label['count']}" for label in summary["labels"]])
    else:
        lines.append("- No labels found in export.")

    lines.extend(
        [
            "",
            "## Recommended actions",
            "",
            *[f"- {action}" for action in summary["maintenance"]["recommended_actions"]],
            "",
            "## Open issue sample",
            "",
        ]
    )
    lines.extend(_item_lines(issues, kind="issue", max_items=max_items))
    lines.extend(["", "## Open pull request sample", ""])
    lines.extend(_item_lines(pull_requests, kind="pull_request", max_items=max_items))
    lines.append("")
    return "\n".join(lines)


def _item_lines(items: list[dict[str, Any]], *, kind: str, max_items: int) -> list[str]:
    open_items = [item for item in items if state_name(item) == "OPEN"]
    open_items.sort(key=lambda item: item.get("updatedAt") or item.get("updated_at") or "")
    if not open_items:
        return [f"- No open {kind.replace('_', ' ')}s in export."]
    return [_format_item(item) for item in open_items[:max_items]]


def _format_item(item: dict[str, Any]) -> str:
    labels = ", ".join(label_names(item)[:4]) or "no labels"
    updated = parse_datetime(item.get("updatedAt") or item.get("updated_at"))
    date = updated.date().isoformat() if updated else "unknown date"
    url = item.get("url") or item.get("html_url") or ""
    link = f" ({url})" if url else ""
    return f"- #{number(item)} {title(item)} [{labels}], updated {date}{link}"
