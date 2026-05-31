"""Draft truthful application answers from project data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


MAX_FORM_CHARS = 500


def load_profile(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def generate_application_draft(
    profile: dict[str, Any],
    summary: dict[str, Any] | None = None,
    *,
    max_chars: int = MAX_FORM_CHARS,
) -> str:
    """Return Markdown with concise form answers.

    The function only uses provided profile and summary data. It does not invent
    adoption metrics.
    """

    fields = application_fields(profile, summary, max_chars=max_chars)
    lines = [
        "# Codex for OSS Application Draft",
        "",
        "Use this as a truthful starting point. Replace placeholders before submitting.",
        "",
    ]
    for name, value in fields.items():
        lines.extend([f"## {name}", "", value, ""])
    return "\n".join(lines)


def application_fields(
    profile: dict[str, Any],
    summary: dict[str, Any] | None = None,
    *,
    max_chars: int = MAX_FORM_CHARS,
) -> dict[str, str]:
    project = str(profile.get("project_name") or _summary_repo(summary, "name") or "PROJECT_NAME")
    repo_url = str(profile.get("repo_url") or _summary_repo(summary, "url") or "REPOSITORY_URL")
    role = str(profile.get("maintainer_role") or "primary maintainer")
    importance = str(profile.get("ecosystem_importance") or "Describe who depends on this project and why it matters.")
    current_use = _current_use_text(profile, summary)
    api_use = str(
        profile.get("api_credit_plan")
        or "Use API credits for pull-request review summaries, issue triage suggestions, release checklist generation, and maintainer handoff notes."
    )
    extra = str(
        profile.get("additional_notes")
        or "The repository is public, maintainer information is accurate, and all adoption metrics should be updated before submission."
    )

    why = compact(
        f"{project} ({repo_url}) is maintained by me as {role}. {importance} {current_use}",
        max_chars,
    )
    api = compact(api_use, max_chars)
    notes = compact(extra, max_chars)
    return {
        "Repository URL": repo_url,
        "Maintainer role": role,
        "Why this repository qualifies": why,
        "How API credits would be used": api,
        "Additional notes": notes,
    }


def compact(text: str, limit: int = MAX_FORM_CHARS) -> str:
    cleaned = " ".join(str(text).split())
    if len(cleaned) <= limit:
        return cleaned
    if limit <= 3:
        return cleaned[:limit]
    return cleaned[: limit - 3].rstrip() + "..."


def _current_use_text(profile: dict[str, Any], summary: dict[str, Any] | None) -> str:
    metrics = profile.get("metrics")
    if isinstance(metrics, dict) and metrics:
        parts = []
        for key in ("stars", "downloads", "dependents", "monthly_users"):
            if metrics.get(key) not in (None, ""):
                parts.append(f"{key}: {metrics[key]}")
        if parts:
            return "Current public metrics: " + ", ".join(parts) + "."
    if summary:
        repo = summary.get("repository", {})
        issues = summary.get("issues", {})
        prs = summary.get("pull_requests", {})
        people = summary.get("people", {})
        return (
            "Current export shows "
            f"{repo.get('stars', 0)} stars, {repo.get('forks', 0)} forks, "
            f"{issues.get('open', 0)} open issues, {prs.get('review_queue', 0)} PRs awaiting review, "
            f"and {people.get('active_authors', 0)} recent authors."
        )
    return "Replace this sentence with current stars, downloads, dependents, or a concrete ecosystem-importance explanation."


def _summary_repo(summary: dict[str, Any] | None, key: str) -> Any:
    if not summary:
        return None
    repo = summary.get("repository")
    if isinstance(repo, dict):
        return repo.get(key)
    return None
