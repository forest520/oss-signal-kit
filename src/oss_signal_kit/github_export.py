"""Helpers for reading GitHub CLI JSON exports."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


class JsonInputError(ValueError):
    """Raised when a JSON export cannot be interpreted."""


def load_json(path: str | Path) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise JsonInputError(f"{path} is not valid JSON: {exc}") from exc


def load_items(path: str | Path, preferred_key: str) -> list[dict[str, Any]]:
    """Load a list from common GitHub CLI or GraphQL export shapes."""

    value = load_json(path)
    if isinstance(value, list):
        return [_ensure_mapping(item, path) for item in value]
    if isinstance(value, dict):
        for key in (preferred_key, "items", "nodes", "data"):
            nested = value.get(key)
            if isinstance(nested, list):
                return [_ensure_mapping(item, path) for item in nested]
        edges = value.get("edges")
        if isinstance(edges, list):
            nodes = [edge.get("node") for edge in edges if isinstance(edge, dict)]
            return [_ensure_mapping(item, path) for item in nodes]
    raise JsonInputError(f"{path} must contain a JSON list or a dict with {preferred_key!r}.")


def _ensure_mapping(item: Any, path: str | Path) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise JsonInputError(f"{path} contains a non-object item: {item!r}")
    return item


def parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def label_names(item: dict[str, Any]) -> list[str]:
    raw_labels = item.get("labels") or []
    names: list[str] = []
    if isinstance(raw_labels, list):
        for label in raw_labels:
            if isinstance(label, str):
                names.append(label)
            elif isinstance(label, dict):
                name = label.get("name")
                if isinstance(name, str) and name:
                    names.append(name)
    return names


def author_login(item: dict[str, Any]) -> str | None:
    author = item.get("author")
    if isinstance(author, dict):
        login = author.get("login") or author.get("name")
        return login if isinstance(login, str) and login else None
    if isinstance(author, str) and author:
        return author
    return None


def state_name(item: dict[str, Any], default: str = "OPEN") -> str:
    raw = item.get("state") or default
    return str(raw).upper()


def number(item: dict[str, Any]) -> str:
    value = item.get("number")
    return str(value) if value is not None else "?"


def title(item: dict[str, Any]) -> str:
    value = item.get("title")
    return str(value).strip() if value else "(untitled)"
