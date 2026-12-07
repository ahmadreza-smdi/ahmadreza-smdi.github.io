"""Failure fixtures for edited-article checks."""
import unittest

from check_editorial_openings import opening_checks

DATE = "2026-12-07T16:30:00+03:30"
LATER = "2026-12-07T17:30:00+03:30"
RECORD = {"modified": DATE, "sources": ["https://example.org/official"]}
SCHEMA = f'<script type="application/ld+json">{{"@type":"Article","dateModified":"{DATE}"}}</script>'


def page(words, url=RECORD["sources"][0]):
    return f'{SCHEMA}<p class="lead">{words} <a href="{url}">[Source 1]</a></p>'


class Openings(unittest.TestCase):
    def test_opening_with_reviewed_source(self):
        opening_checks(page("Short answer."), RECORD, LATER)

    def test_long_openings_fail(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            opening_checks(page("word " * 61), RECORD, LATER)

    def test_changed_source_fails(self):
        with self.assertRaisesRegex(ValueError, "citation"):
            opening_checks(page("Short answer.", "https://example.org/other"), RECORD, LATER)

    def test_future_article_date_fails(self):
        with self.assertRaisesRegex(ValueError, "later"):
            opening_checks(page("Short answer."), RECORD, "2026-12-06T17:30:00+03:30")


if __name__ == "__main__":
    unittest.main()
