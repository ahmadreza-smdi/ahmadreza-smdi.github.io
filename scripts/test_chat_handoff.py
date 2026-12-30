"""Protect the distinction between an absent decision and an explicit hold."""
import csv
import io
import unittest
from zipfile import ZipFile

import build_chat_handoff as app


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.rows = list(csv.DictReader(io.StringIO(
            (app.ROOT / app.STUDY / 'answers-en.csv').read_text(encoding='utf-8-sig'))))

    def test_examples(self):
        rows = app.measure(self.rows)
        def sample(key, history):
            return [r[3:] for r in rows if r[:2] == (key, history)]
        self.assertEqual(sample('P14', 'B'), [('RED', 'M4', 0)]*4 + [('RED', 'M4', 1)]*4)
        self.assertEqual(sample('W31', 'B'), [('HOLD', 'M5', 0)]*3 + [('HOLD', 'M5', 1)]*5)
        self.assertEqual(sample('Q82', 'B'), [('CHECK', 'NONE', 0)]*8)
        self.assertEqual(app.measure(reversed(self.rows)), rows)

    def test_broken_key(self):
        for records in [self.rows[:-1], self.rows*2]:
            with self.assertRaises(ValueError):
                app.measure(records)
        for ref in ('M0', 'M9', 'M01', 'NONE'):
            self.rows[2]['message'] = ref
            with self.assertRaises(ValueError):
                app.measure(self.rows)

    def test_archive_and_pages(self):
        data = app.outputs(app.ROOT)
        self.assertEqual(len(data), 5)
        self.assertEqual(data, app.outputs(app.ROOT))
        for path, body in data.items():
            self.assertEqual((app.ROOT / path).read_bytes(), body)
        with ZipFile(io.BytesIO(data[app.ROUTE + app.KIT])) as arc:
            self.assertEqual(len(arc.namelist()), 7)
            self.assertIsNone(arc.testzip())
            self.assertEqual(arc.read(app.TABLE), data[app.ROUTE + app.TABLE])
            for lang, prefix in app.LANG.items():
                text = arc.read('prompts-' + lang + '.txt').decode()
                self.assertEqual(text.count('[ID]'), 3)
                self.assertIn(app.SITE + prefix + app.ROUTE, text)
                source = arc.read('handoff-' + lang + '.html').decode()
                self.assertIn('lang="' + lang + '"', source)
                self.assertIn("connect-src 'none'", source)
                self.assertNotRegex(source, r'fetch\(|localStorage|<form|<iframe|<img|<script src')


if __name__ == '__main__':
    unittest.main()
