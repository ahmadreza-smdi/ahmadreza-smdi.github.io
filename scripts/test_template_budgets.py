"""Exercise offline build and browser receipt failures without a network."""
from copy import deepcopy
import unittest

from check_template_budgets import validate


class TemplateChecks(unittest.TestCase):
    def setUp(self):
        self.rule = {"max_bytes": 100, "code_sha256": "original", "max_task_ms": 300,
                     "samples": {"index.html": {"html_sha256": "reviewed",
                                                "longest_task_ms": [0, 55, 0, 300, 0]}}}

    def check(self, rule):
        validate({"home": rule}, {"index.html": 100}, {"home": "original"}, {"index.html": "reviewed"})

    def test_byte_budget(self):
        self.check(self.rule)
        with self.assertRaisesRegex(ValueError, "initial bytes"):
            self.check(dict(self.rule, max_bytes=99))

    def test_time_budget(self):
        for runs in [[0, 0, 0, 0, 301], [], [0] * 4, [0, 1, 2, 3, float("nan")]]:
            rule = deepcopy(self.rule)
            rule["samples"]["index.html"]["longest_task_ms"] = runs
            with self.subTest(runs=runs), self.assertRaisesRegex(ValueError, "five runs"):
                self.check(rule)

    def test_stale_source(self):
        with self.assertRaisesRegex(ValueError, "remeasure"):
            self.check(dict(self.rule, code_sha256="new script"))
        self.rule["samples"]["index.html"]["html_sha256"] = "different markup"
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check(self.rule)

    def test_coverage(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            validate({}, {"index.html": 100}, {"home": "original"}, {"index.html": "reviewed"})


if __name__ == "__main__":
    unittest.main()
