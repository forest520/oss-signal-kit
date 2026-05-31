import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from oss_signal_kit.cli import main


class CliTest(unittest.TestCase):
    def test_brief_writes_report_and_summary(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = root / "issues.json"
            prs = root / "prs.json"
            repo = root / "repo.json"
            report = root / "report.md"
            metrics = root / "metrics.json"
            issues.write_text(
                json.dumps(
                    [
                        {
                            "number": 1,
                            "title": "triage me",
                            "state": "OPEN",
                            "updatedAt": "2026-05-01T00:00:00Z",
                            "createdAt": "2026-05-01T00:00:00Z",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            prs.write_text("[]", encoding="utf-8")
            repo.write_text(json.dumps({"nameWithOwner": "owner/repo"}), encoding="utf-8")

            code = main(
                [
                    "brief",
                    "--issues",
                    str(issues),
                    "--prs",
                    str(prs),
                    "--repo",
                    str(repo),
                    "--out",
                    str(report),
                    "--json-out",
                    str(metrics),
                    "--as-of",
                    "2026-05-31",
                ]
            )

            self.assertEqual(code, 0)
            self.assertIn("Maintainer Brief: owner/repo", report.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(metrics.read_text(encoding="utf-8"))["issues"]["open"], 1)


if __name__ == "__main__":
    unittest.main()
