"""Check the calculator against paired, single-target search results."""
import base64
import csv
from fractions import Fraction
import hashlib
from io import BytesIO, StringIO
import re
import unittest
from zipfile import ZipFile

import build_rank_calculator as model


class CalculatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = model.read_examples(model.ROOT)
        cls.files = model.outputs(model.ROOT)

    def test_denominator_includes_missing_answers(self):
        pair = [('x', 1, 2), ('y', 2, 1), ('z', 1, 4), ('w', 6, 5)]
        self.assertEqual(model.score(pair, 2), (
            [3, 2], [Fraction(5, 8), Fraction(3, 8)], ['z'], []))

    def test_invalid_inputs(self):
        for bad in [[('x', 0, 1)], [('z', 1, -3)], [('a', 1, 1), ('a', 1, 2)]]:
            with self.assertRaises(ValueError):
                model.score(bad, 3)

    def test_equal_metrics_different_losses(self):
        for k, x, y in [(1, [], ['q015', 'q093']), (3, ['q073'], [])]:
            left, right = (model.score(self.series[n], k) for n in ('65', '71'))
            self.assertEqual(left[:2], right[:2])
            self.assertEqual([left[2], right[2]], [x, y])
        self.assertTrue(all(model.score(self.series[n], 2)[2] for n in ('65', '71')))

    def test_four_results(self):
        self.assertEqual(model.score(self.series['2442'], 4)[2], ['q106'])

    def test_downloads(self):
        depths = list(csv.DictReader(StringIO(self.files[model.ROUTE + 'depths.csv'])))
        self.assertEqual(len(depths), 48)
        self.assertEqual({(d['edit'], int(d['cutoff'])) for d in depths},
                         {(n, i) for n in self.series for i in range(1, 17)})
        for d in depths:
            self.assertEqual(int(d['visible_after']) - int(d['visible_before']),
                             int(d['gained']) - int(d['lost']))
        example = list(csv.reader(StringIO(self.files[model.ROUTE + 'example.csv'])))
        self.assertEqual([(q, int(a), int(b)) for q, a, b in example[1:]], self.series['2442'])

    def test_offline_bundle(self):
        with ZipFile(BytesIO(self.files[model.ROUTE + model.KIT])) as z:
            self.assertIsNone(z.testzip())
            self.assertCountEqual(z.namelist(), ['example.csv', 'depths.csv'] +
                                  [f'Ranks-{lang}.html' for lang in model.LANG])
            for name in ('example.csv', 'depths.csv'):
                self.assertEqual(z.read(name).decode(), self.files[model.ROUTE + name])
            for lang in model.LANG:
                body = z.read(f'Ranks-{lang}.html').decode()
                self.assertIn(f'<html lang="{lang}"', body)
                script, = re.findall(r'<script>(.*?)</script>', body, re.DOTALL)
                sig = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
                self.assertIn("script-src 'sha256-" + sig + "'", body)
                self.assertIn("connect-src 'none'", body)
                self.assertNotRegex(body, r' (src|href|action)="|localStorage|sessionStorage|fetch\(')

    def test_linked_sources(self):
        for lang, prefix in model.LANG.items():
            body = self.files[prefix + model.ROUTE + 'index.html']
            self.assertIn(f'href="{model.SITE + prefix + model.ROUTE}"', body)
            self.assertIn(model.SOURCE + model.GUIDES[lang], body)
            self.assertIn(model.SOURCE + 'results/questions.csv', body)
            self.assertIn(model.SITE + model.ROUTE + model.KIT, body)
            self.assertEqual(body.count('<details>'), 2)
            self.assertNotIn('<script src=', body)


if __name__ == '__main__':
    unittest.main()
