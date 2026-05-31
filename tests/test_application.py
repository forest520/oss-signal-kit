import unittest

from oss_signal_kit.application import application_fields, compact


class ApplicationTest(unittest.TestCase):
    def test_compact_limits_text(self):
        text = "word " * 200
        self.assertLessEqual(len(compact(text, 50)), 50)

    def test_application_fields_do_not_exceed_form_limit(self):
        fields = application_fields(
            {
                "project_name": "OSS Signal Kit",
                "repo_url": "https://github.com/example/oss-signal-kit",
                "maintainer_role": "primary maintainer",
                "ecosystem_importance": "important " * 120,
                "api_credit_plan": "review PRs " * 120,
            }
        )

        self.assertLessEqual(len(fields["Why this repository qualifies"]), 500)
        self.assertLessEqual(len(fields["How API credits would be used"]), 500)


if __name__ == "__main__":
    unittest.main()
