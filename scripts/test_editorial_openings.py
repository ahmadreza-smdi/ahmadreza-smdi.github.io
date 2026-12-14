"""Failure fixtures for edited-article checks."""
import unittest

from check_editorial_openings import opening_checks

DATE = "2026-12-07T16:30:00+03:30"
LATER = "2026-12-07T17:30:00+03:30"
RECORD = {"modified": DATE, "article_citations": [], "sources": ["https://example.org/official"]}
SCHEMA = f'<script type="application/ld+json">{{"@type":"Article","dateModified":"{DATE}"}}</script>'


def page(words, url=RECORD["sources"][0]):
    return f'{SCHEMA}<main><article><p class="lead">{words} <a href="{url}">[Source 1]</a></p></article></main>'


class Openings(unittest.TestCase):
    def test_opening_with_reviewed_source(self):
        opening_checks(page("Short answer."), RECORD, LATER)

    def test_long_openings_fail(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            opening_checks(page("word " * 61), RECORD, LATER)

    def test_changed_source_fails(self):
        with self.assertRaisesRegex(ValueError, "citation"):
            opening_checks(page("Short answer.", "https://example.org/other"), RECORD, LATER)

    def test_body_only_reference_must_remain_visible_and_in_schema(self):
        url = "https://example.org/manual"
        record = dict(RECORD, article_citations=[url])
        html = page("Answer.").replace('{"@type"', '{"citation":["' + url + '"],"@type"')
        with self.assertRaisesRegex(ValueError, "missing from the article body"):
            opening_checks(html, record, LATER)
        html = html.replace("</main>", f'<a href="{url}">Manual</a></main>')
        opening_checks(html, record, LATER)
        with self.assertRaisesRegex(ValueError, "Article citations"):
            opening_checks(html.replace(url, url + "/changed", 1), record, LATER)

    def test_banned_word_below_opening_fails(self):
        html = page("Answer.").replace("</article>", "<p>Revolutionary.</p></article>")
        with self.assertRaisesRegex(ValueError, "hype"):
            opening_checks(html, RECORD, LATER)

    def test_future_article_date_fails(self):
        with self.assertRaisesRegex(ValueError, "later"):
            opening_checks(page("Short answer."), RECORD, "2026-12-06T17:30:00+03:30")


if __name__ == "__main__":
    unittest.main()
