"""Repository maintenance metrics."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from statistics import median
from typing import Any

from .github_export import author_login, label_names, parse_datetime, state_name


def summarize_repository(
    issues: list[dict[str, Any]],
    pull_requests: list[dict[str, Any]],
    repo: dict[str, Any] | None = None,
    *,
    as_of: datetime | None = None,
    stale_days: int = 30,
) -> dict[str, Any]:
    """Return deterministic metrics for issue and PR exports."""

    now = as_of or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    now = now.astimezone(timezone.utc)

    issue_stats = _issue_stats(issues, now, stale_days)
    pr_stats = _pr_stats(pull_requests, now, stale_days)
    label_counts = _top_labels(issues + pull_requests)
    authors = sorted(
        {
            author
            for item in issues + pull_requests
            if (author := author_login(item)) is not None
        }
    )

    summary = {
        "repository": _repo_stats(repo or {}),
        "as_of": now.date().isoformat(),
        "stale_days": stale_days,
        "issues": issue_stats,
        "pull_requests": pr_stats,
        "labels": label_counts,
        "people": {
            "active_authors": len(authors),
            "sample_authors": authors[:10],
        },
    }
    summary["maintenance"] = {
        "signals": _maintenance_signals(summary),
        "recommended_actions": _recommended_actions(summary),
    }
    return summary


def _repo_stats(repo: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": repo.get("nameWithOwner") or repo.get("full_name") or repo.get("name") or "unknown/repository",
        "description": repo.get("description") or "",
        "url": repo.get("url") or repo.get("html_url") or "",
        "stars": int(repo.get("stargazerCount") or repo.get("stars") or repo.get("stargazers_count") or 0),
        "forks": int(repo.get("forkCount") or repo.get("forks") or repo.get("forks_count") or 0),
        "watchers": int(repo.get("watchers") or repo.get("watchers_count") or 0),
        "primary_language": _language_name(repo.get("primaryLanguage")),
    }


def _language_name(value: Any) -> str:
    if isinstance(value, dict):
        name = value.get("name")
        return name if isinstance(name, str) else ""
    return value if isinstance(value, str) else ""


def _issue_stats(issues: list[dict[str, Any]], now: datetime, stale_days: int) -> dict[str, Any]:
    open_items = [item for item in issues if state_name(item) == "OPEN"]
    closed_items = [item for item in issues if state_name(item) == "CLOSED"]
    stale_items = [item for item in open_items if _age_days(item.get("updatedAt") or item.get("updated_at"), now) >= stale_days]
    open_ages = [_age_days(item.get("createdAt") or item.get("created_at"), now) for item in open_items]
    high_comment_threads = [
        item for item in open_items if int(item.get("comments") or item.get("commentsCount") or 0) >= 10
    ]
    return {
        "total": len(issues),
        "open": len(open_items),
        "closed": len(closed_items),
        "stale": len(stale_items),
        "median_open_age_days": _safe_median(open_ages),
        "high_comment_threads": len(high_comment_threads),
    }


def _pr_stats(pull_requests: list[dict[str, Any]], now: datetime, stale_days: int) -> dict[str, Any]:
    open_items = [item for item in pull_requests if state_name(item) == "OPEN"]
    merged_items = [item for item in pull_requests if state_name(item) == "MERGED"]
    closed_items = [item for item in pull_requests if state_name(item) == "CLOSED"]
    drafts = [item for item in open_items if bool(item.get("isDraft") or item.get("draft"))]
    stale_items = [item for item in open_items if _age_days(item.get("updatedAt") or item.get("updated_at"), now) >= stale_days]
    review_queue = [item for item in open_items if _needs_review(item)]
    blocked = [item for item in open_items if str(item.get("mergeStateStatus") or "").upper() in {"BLOCKED", "DIRTY", "UNKNOWN"}]
    open_ages = [_age_days(item.get("createdAt") or item.get("created_at"), now) for item in open_items]
    return {
        "total": len(pull_requests),
        "open": len(open_items),
        "merged": len(merged_items),
        "closed": len(closed_items),
        "drafts": len(drafts),
        "stale": len(stale_items),
        "review_queue": len(review_queue),
        "blocked": len(blocked),
        "median_open_age_days": _safe_median(open_ages),
    }


def _top_labels(items: list[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    for item in items:
        counts.update(label_names(item))
    return [{"name": name, "count": count} for name, count in counts.most_common(limit)]


def _needs_review(item: dict[str, Any]) -> bool:
    if bool(item.get("isDraft") or item.get("draft")):
        return False
    decision = str(item.get("reviewDecision") or "").upper()
    return decision in {"", "REVIEW_REQUIRED", "CHANGES_REQUESTED"}


def _age_days(value: Any, now: datetime) -> int:
    parsed = parse_datetime(value)
    if parsed is None:
        return 0
    delta = now - parsed
    return max(delta.days, 0)


def _safe_median(values: list[int]) -> int:
    if not values:
        return 0
    return int(median(values))


def _maintenance_signals(summary: dict[str, Any]) -> list[str]:
    signals: list[str] = []
    issues = summary["issues"]
    prs = summary["pull_requests"]
    repo = summary["repository"]
    if repo["stars"] or repo["forks"]:
        signals.append(f"{repo['stars']} stars and {repo['forks']} forks")
    if issues["open"]:
        signals.append(f"{issues['open']} open issues")
    if prs["review_queue"]:
        signals.append(f"{prs['review_queue']} PRs awaiting review")
    if issues["stale"] or prs["stale"]:
        signals.append(f"{issues['stale'] + prs['stale']} stale open items")
    if summary["people"]["active_authors"]:
        signals.append(f"{summary['people']['active_authors']} recent authors")
    return signals


def _recommended_actions(summary: dict[str, Any]) -> list[str]:
    issues = summary["issues"]
    prs = summary["pull_requests"]
    actions: list[str] = []
    if prs["review_queue"]:
        actions.append("Review non-draft pull requests before starting new feature work.")
    if prs["blocked"]:
        actions.append("Unblock PRs with failing merge checks or conflicts.")
    if issues["stale"]:
        actions.append("Re-triage stale issues and close or label items that no longer need maintainer attention.")
    if issues["high_comment_threads"]:
        actions.append("Summarize high-comment issue threads so new contributors can enter the discussion quickly.")
    if not actions:
        actions.append("Maintenance queue looks manageable; prepare the next release or contributor call for help.")
    return actions
