"""Verify the paired ticket fixture and all three editions of the buyer's request."""
import csv
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

import build_model_comparison as comparison


class BuyerQuestions(unittest.TestCase):
    def setUp(self):
        self.home = Path(__file__).resolve().parents[1]
        self.base = self.home / comparison.ROUTE
        with (self.base / comparison.SUPPLIER_TABLE).open(encoding='ascii', newline='') as f:
            self.rows = list(csv.DictReader(f))

    def test_complete_table(self):
        self.assertEqual(comparison.check_lists(self.rows), dict(total=243, matched=12, passed=6))

    def test_missing_and_repeated_case(self):
        with self.assertRaises(ValueError):
            comparison.check_lists(self.rows[1:])
        with self.assertRaises(ValueError):
            comparison.check_lists(self.rows[1:]+[self.rows[1]])

    def test_bad_result(self):
        self.rows[0]['passes_rule'] = '8'
        with self.assertRaises(ValueError):
            comparison.check_lists(self.rows)

    def test_worksheet(self):
        with ZipFile(self.base / comparison.SUPPLIER_ZIP) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual((self.base / comparison.SUPPLIER_TABLE).read_bytes(),
                             z.read(comparison.SUPPLIER_TABLE))
            for name, sequence in [('before', 'aaabb'), ('after', 'bbbab'), ('alternative', 'abbaa')]:
                rows = list(csv.DictReader(z.read(name + '.csv').decode().splitlines()))
                self.assertEqual(len(rows), 5)
                keyed = {x['id']: x for x in rows}
                self.assertEqual(sorted(keyed), ['X1', 'X2', 'X3', 'X4', 'X5'])
                self.assertEqual(''.join(keyed[k]['truth'] for k in sorted(keyed)), 'abcab')
                self.assertEqual(''.join(keyed[k]['prediction'] for k in sorted(keyed)), sequence)
            config = json.loads((self.home / 'locales/model-comparison.json').read_text(encoding='utf-8'))
            for lang, prefix in comparison.LANG.items():
                question = config['languages'][lang]['supplier']['request']
                self.assertIn(question, z.read('Request-' + lang + '.txt').decode())
                self.assertIn(question, z.read('Meeting-' + lang + '.html').decode())
                path = self.home / prefix / comparison.ROUTE / 'index.html'
                page = path.read_text(encoding='utf-8')
                self.assertIn(question, page)
                self.assertIn(comparison.flip_study(lang), page)
                pilot = self.home / prefix / 'tools/ai-pilot-checklist/index.html'
                self.assertIn(comparison.SITE + prefix + comparison.ROUTE + '#supplier',
                              pilot.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
