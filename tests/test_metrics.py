from datetime import datetime, timezone
import unittest

from oss_signal_kit.metrics import summarize_repository


class MetricsTest(unittest.TestCase):
    def test_summarize_repository_counts_queues(self):
        issues = [
            {
                "number": 1,
                "title": "old bug",
                "state": "OPEN",
                "labels": [{"name": "bug"}],
                "author": {"login": "alice"},
                "createdAt": "2026-04-01T00:00:00Z",
                "updatedAt": "2026-04-10T00:00:00Z",
            },
            {
                "number": 2,
                "title": "done",
                "state": "CLOSED",
                "labels": [{"name": "docs"}],
                "author": {"login": "bob"},
                "createdAt": "2026-05-01T00:00:00Z",
                "updatedAt": "2026-05-02T00:00:00Z",
            },
        ]
        prs = [
            {
                "number": 3,
                "title": "needs review",
                "state": "OPEN",
                "author": {"login": "carol"},
                "createdAt": "2026-05-01T00:00:00Z",
                "updatedAt": "2026-05-28T00:00:00Z",
                "reviewDecision": "REVIEW_REQUIRED",
                "mergeStateStatus": "CLEAN",
            },
            {
                "number": 4,
                "title": "blocked draft",
                "state": "OPEN",
                "author": {"login": "alice"},
                "createdAt": "2026-05-01T00:00:00Z",
                "updatedAt": "2026-05-10T00:00:00Z",
                "isDraft": True,
                "mergeStateStatus": "BLOCKED",
            },
        ]

        summary = summarize_repository(
            issues,
            prs,
            {"nameWithOwner": "owner/repo", "stargazerCount": 5, "forkCount": 2},
            as_of=datetime(2026, 5, 31, tzinfo=timezone.utc),
            stale_days=30,
        )

        self.assertEqual(summary["repository"]["name"], "owner/repo")
        self.assertEqual(summary["issues"]["open"], 1)
        self.assertEqual(summary["issues"]["stale"], 1)
        self.assertEqual(summary["pull_requests"]["open"], 2)
        self.assertEqual(summary["pull_requests"]["review_queue"], 1)
        self.assertEqual(summary["pull_requests"]["blocked"], 1)
        self.assertEqual(summary["people"]["active_authors"], 3)


if __name__ == "__main__":
    unittest.main()
