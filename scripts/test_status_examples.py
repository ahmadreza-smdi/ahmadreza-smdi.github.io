"""Offline checks on translated studies and the photo-review examples."""
from copy import deepcopy
import itertools
import json
import unittest

import build_status_pages as status
from seo_document import Document


class StatusExamples(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(status.DATA.read_text())
        self.pages = self.data["pages"][0]["locales"]

    def focus(self, lang):
        return next(s for s in self.pages[lang]["sections"] if s["id"] == "focus")

    def test_citation_survives_both_editions(self):
        status.validate(self.data)
        for lang in ("en", "ar"):
            route = status.route("now", lang)
            study = self.focus(lang)["study"]
            expected = status.prefix(lang) + "studies/ai-instruction-test/"
            self.assertEqual(expected, status.prefix(lang) + study["path"])
            path = status.ROOT / route
            doc = Document(path.read_text())
            links = [a for a in doc.tags("a") if a.get("href") == "/" + expected]
            self.assertEqual(len(links), 1)
            self.assertEqual(study["label"], links[0].text())
            self.assertTrue(links[0].within(lambda par: par.tag == "p"))
            self.assertIn(status.BASE + expected, path.with_suffix(".md").read_text())

    def test_citations_cannot_redirect_or_change_the_reading_list(self):
        focus = self.focus("ar")
        original = deepcopy(focus["study"])
        for change in ({"path": "https://example.org/"}, {"path": "studies/../"},
                       {"path": "studies/business-ai/"}, {"label": " "}, {"extra": ""}):
            focus["study"] = {**original, **change}
            with self.assertRaises(ValueError):
                status.validate(self.data)
        focus["study"] = original
        focus["links"].pop()
        with self.assertRaises(ValueError):
            status.validate(self.data)

    def test_decisions_possible_from_visible_fields(self):
        for lang in ("fa", "ar"):
            data = status.ROOT / lang / "writing/photo-evidence.txt"
            rows = [json.loads(line) for line in data.read_text().splitlines()]
            self.assertEqual(["A", "B", "C"], [r[0] for r in rows])
            self.assertTrue(all(len(r) == 4 and r[3].startswith(r[2]) for r in rows))
            self.assertEqual(rows[0][2], rows[2][2])
            self.assertNotEqual(rows[0][1], rows[2][1])
            self.assertEqual(rows[1][1], rows[2][1])
            for col, ceiling in ((2, 2), (3, 3)):
                keys = sorted({r[col] for r in rows})
                rules = (dict(zip(keys, outputs)) for outputs in
                         itertools.product({r[1] for r in rows}, repeat=len(keys)))
                self.assertEqual(ceiling, max(sum(rule[r[col]] == r[1] for r in rows)
                                              for rule in rules))


if __name__ == "__main__":
    unittest.main()
