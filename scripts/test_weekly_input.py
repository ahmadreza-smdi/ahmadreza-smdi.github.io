"""The local weekly importer never infers publication from the project."""
from datetime import date, timedelta
import unittest

from add_weekly_video import cue_headings, validate_publication, weekly_hub


class WeeklyInput(unittest.TestCase):
    def test_needs_public_url_and_date(self):
        day = date.today()
        for link in ("", "http://youtube.com/watch?v=12345678901", "https://youtube.com/",
                     "https://youtube.com/shorts/", "https://youtube.com/shorts/tooshort",
                     "https://example.org/watch?v=12345678901", "https://youtube.com/@channel",
                     "https://user@youtu.be/12345678901", "https://youtu.be/1234567890 "):
            with self.subTest(link=link), self.assertRaises(ValueError):
                validate_publication(link, day)
        for when in (None, day + timedelta(days=1)):
            with self.subTest(when=when), self.assertRaises(ValueError):
                validate_publication("https://youtu.be/12345678901", when)

    def test_post_shapes(self):
        for link in ("https://youtube.com/shorts/12345678901",
                     "https://www.youtube.com/watch?v=12345678901", "https://youtu.be/12345678901"):
            validate_publication(link, date.today())
        with self.assertRaises(ValueError):
            validate_publication("https://youtu.be/12345678901", date.today(), "https://www.linkedin.com/")

    def test_cue_text_and_language_pair(self):
        words = {"en": ["a", "b", "c", "d", "e"], "fa": ["A", "B", "C", "D", "E"]}
        for row in cue_headings(words):
            for language in words:
                self.assertEqual(row[language], words[language][row["cue"] - 1])
        with self.assertRaises(ValueError):
            cue_headings({"en": ["a", "b"], "fa": ["A"]})

    def test_before_and_after_hold(self):
        self.assertEqual(weekly_hub("fa", date(2027, 2, 1)), "fa/topics/business-systems-dubai.html")
        self.assertEqual(weekly_hub("fa", date(2027, 2, 2)), "fa/topics/tech-explained.html")


if __name__ == "__main__":
    unittest.main()
