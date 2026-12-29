"""Verify the comparison and its three language editions."""
import csv
import io
import unittest
from zipfile import ZipFile

import build_tool_rates as site
from tool_rates import analyse, percent


class ToolRateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = site.outputs(site.ROOT)
        cls.counts, cls.table = analyse(site.ROOT / 'scripts/fixtures/order-tool-runs.csv')

    def test_denominators(self):
        self.assertEqual(self.counts['all'], [2757, 280, 1607, 236, 131])
        self.assertEqual([percent(280, 2757), percent(236, 1607)], ['10.2', '14.7'])
        self.assertEqual(percent(1, 16), '6.3')
        self.assertEqual(percent(3, 18), '16.7')
        for n,d in ((1, 0), (2, 1), (-1, 3)):
            with self.assertRaises(ValueError):
                percent(n, d)

    def test_categories(self):
        self.assertEqual(self.counts['exchange'], [619, 113, 499, 107, 56])
        self.assertEqual(self.counts['payment'], [18, 2, 18, 2, 0])
        groups = [v for k, v in self.counts.items() if k != 'all']
        self.assertEqual(sum(r[1] for r in groups), 280)
        self.assertEqual(sum(r[3] for r in groups), 243)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(self.table.decode())))), 7)

    def test_public_and_offline(self):
        with ZipFile(io.BytesIO(self.out[site.ROUTE + site.KIT])) as z:
            self.assertEqual(self.table, z.read('rates.csv'))
            self.assertEqual(z.read('runs.csv'), (site.ROOT / 'scripts/fixtures/order-tool-runs.csv').read_bytes())
            self.assertIn(b'Sierra Research', z.read('Sierra-LICENSE.txt'))
            for lang, prefix in site.LANG.items():
                web = self.out[prefix + site.ROUTE + 'index.html'].decode()
                local = z.read('Rates-' + lang + '.html').decode()
                for s in (web, local):
                    self.assertIn('data-counts="2757,280,1607,236"', s)
                    self.assertEqual(s.count('<th scope="row">'), 7)
                    self.assertIn('data-markdown-table', s)
                    self.assertEqual(s.count('</bdi> <strong><bdi dir="ltr">('), 14)
                    self.assertIn('id="perRun"', s)
                    self.assertIn('id="perCall"', s)
                self.assertIn('#tool-errors', web)
                self.assertIn(site.SOURCE + site.GUIDES[lang], web)
                self.assertNotIn('<script src=', local)
                self.assertIn("default-src 'none'", local)


if __name__ == '__main__':
    unittest.main()
