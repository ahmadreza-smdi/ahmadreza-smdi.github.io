"""Regression fixtures for the study pages' first-paint data."""
import json
import unittest

from build_explorer_initial import BUDGET, ROOT, payload
from build_study_embed_startup import EMBED, check_reservation, startup


class FirstViewTests(unittest.TestCase):
    def test_explorer_initial_matches_the_full_dataset(self):
        full = (ROOT / "studies/explorer/data.js").read_text()
        initial = (ROOT / "studies/explorer/initial.js").read_text()
        self.assertEqual(payload(full), initial)
        self.assertLessEqual(len(initial.encode()), BUDGET)
        self.assertNotIn("explorer/data.js", (ROOT / "studies/explorer.html").read_text())

    def test_explorer_rejects_an_oversize_first_result(self):
        row = {"metro_name": "A" * BUDGET}
        full = "const DATA=" + json.dumps({"burden": [row]}) + ";\nconst DOWNLOADS=[];"
        with self.assertRaisesRegex(ValueError, "exceeds"):
            payload(full)

    def test_embed_detects_missing_defaults(self):
        source = EMBED.read_text()
        self.assertEqual(source, startup(source))
        missing = source.replace('id="assumptions"', 'id="removed-assumptions"', 1)
        with self.assertRaisesRegex(ValueError, "assumption container"):
            startup(missing)

    def test_embed_reserves_results_before_render_only(self):
        styles = (EMBED.parent / "study.css").read_text()
        html = EMBED.read_text()
        check_reservation(html, styles)
        with self.assertRaisesRegex(ValueError, "wrapper"):
            check_reservation(html.replace("embed-initial-results", ""), styles)
        for height in ("69px", "65px"):
            with self.subTest(height=height), self.assertRaisesRegex(ValueError, "results space"):
                check_reservation(html, styles.replace(height, "0px"))


if __name__ == "__main__":
    unittest.main()
