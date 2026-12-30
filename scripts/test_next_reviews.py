"""Protect the distinction between changing a whole list and adding files."""
import csv
import io
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

import build_review_queues as queues


class NextReviews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.config = json.loads((cls.root / 'locales/review-queues.json').read_text(encoding='utf-8'))
        cls.examples, cls.summary = queues.extra_cases(cls.root, cls.config)

    def test_comparisons_start_from_different_choices(self):
        separate = queues.expansion(self.root, self.config)
        self.assertEqual((separate['far'], separate['wide']), (2, 6))
        self.assertEqual(self.summary, dict(fixed=13, retained=2, switched=5, overlap=3,
                                            keepTotal=15, changeTotal=18))

    def test_original_and_extra_are_disjoint(self):
        for ex in self.examples:
            self.assertEqual(set(ex['first']), set(ex['other']))
            self.assertEqual(len(set(ex['first'])), len(ex['first']))
            for order in ('first', 'other'):
                chosen = [key for key in ex[order] if key not in ex['locked']][:ex['slots']]
                self.assertEqual(len(chosen), ex['slots'])
                self.assertFalse(set(chosen) & set(ex['locked']))

    def test_case_in_first_period(self):
        ex = self.examples[1]
        self.assertEqual(ex['first'].index('221') + 1, 14)
        self.assertEqual(ex['other'][0], '221')
        self.assertIn('221', ex['errors'])
        self.assertEqual([v for v in ex['other'] if v not in ex['locked']][:3], ['221', '380', '319'])

    def test_language_downloads(self):
        bundle = queues.worksheet(self.root, self.config, self.examples)
        self.assertEqual(bundle, (self.root / queues.ROUTE / queues.NEXT).read_bytes())
        with ZipFile(io.BytesIO(bundle)) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(archive.namelist()), 3)
            for lang in queues.LANG:
                text = archive.read('Next-' + lang + '.html').decode()
                payload = json.loads(text.split('type="application/json">')[1].split('</script>')[0])
                self.assertEqual(payload['words'], self.config['worksheet'][lang])
                self.assertEqual(payload['examples'], self.examples)
                self.assertIn("default-src 'none'", text)
                self.assertNotIn('<script src=', text)

    def test_all_case_ids_preserved(self):
        with (self.root / queues.ROUTE / 'review-capacity.csv').open(encoding='utf-8') as stream:
            ids = sorted(row['id'] for row in csv.DictReader(stream))
        self.assertEqual(sorted(v for batch in self.examples[1:] for v in batch['first']), ids)


if __name__ == '__main__':
    unittest.main()
