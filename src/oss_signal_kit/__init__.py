"""Local-first maintainer analytics for open-source projects."""

from .application import generate_application_draft
from .metrics import summarize_repository
from .report import render_markdown_report

__all__ = [
    "generate_application_draft",
    "render_markdown_report",
    "summarize_repository",
]

__version__ = "0.1.0"
