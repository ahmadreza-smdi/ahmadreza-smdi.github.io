"""Verify the comparison against the archived Eurostat TSV independently of JSON-stat."""
from collections import Counter
import csv
from decimal import Decimal
import gzip
import io
import unittest
from zipfile import ZipFile

import build_firm_size as site
import firm_size as study


class FirmSizeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = site.sources(site.ROOT)
        cls.cells = study.extract(cls.raw)
        cls.rows = {r['geo']: r for r in study.compare(cls.cells)}
        cls.included = [r for r in cls.rows.values() if r['panel'] == 'included']

    def test_source(self):
        with ZipFile(site.ROOT / site.STUDY / 'reproduce.zip') as archive:
            data = gzip.decompress(archive.read('raw/isoc_e_aits.tsv.gz')).decode()
        tab = csv.reader(io.StringIO(data), delimiter='\t')
        years = list(map(int, next(tab)[1:]))
        values = {}
        for key, *columns in tab:
            freq, size, scope, tech, unit, geo = key.split(',')
            if (freq, scope, tech, unit) != ('A', 'C10-T951_X_L', 'ANY', 'PC_ENT'):
                continue
            if geo not in self.rows or size not in ('10-49', '50-249', 'GE250'):
                continue
            i = ('10-49', '50-249', 'GE250').index(size)
            for y, column in zip(years, columns, strict=True):
                if 2024 <= y <= 2026:
                    val, *flags = column.split()
                    values[geo, i, y] = (None if val == ':' else Decimal(val) * 10, ''.join(flags))
        self.assertEqual(len(values), 252)
        self.assertEqual(values, self.cells)

    def test_same_countries(self):
        self.assertEqual(len(self.rows), 28)
        self.assertEqual(len(self.included), 25)
        self.assertEqual({r['geo'] for r in self.included},
                         set(self.rows) - {'PT', 'NL', 'EU27_2020'})
        for r in self.included:
            self.assertGreater(r['large_2026_pct'], max(r['medium_2026_pct'], r['small_2026_pct']))

    def test_exclusions(self):
        for geo in ('PT', 'NL'):
            for y in (2025, 2026):
                self.assertEqual(self.rows[geo]['largest_gain_' + str(y)], '')
                self.assertIsNone(self.rows[geo][f'lead_{y}_pp'])
        self.assertIsNone(self.rows['PT']['medium_2026_pct'])
        self.assertIsNone(self.rows['PT']['medium_gain_2026_pp'])
        self.assertEqual(self.rows['PT']['medium_gain_2025_pp'], 28)
        self.assertEqual(self.rows['NL']['small_2025_flag'], 'b')
        for year in (2025, 2026):
            self.assertIsNone(self.rows['NL'][f'small_gain_{year}_pp'])

    def test_winners(self):
        for year, counts in [(2025, (1, 4, 20)), (2026, (2, 13, 10))]:
            self.assertEqual(Counter(r[f'largest_gain_{year}'] for r in self.included),
                             dict(zip(('small', 'medium', 'large'), counts)))
        self.assertEqual(sum(r['largest_gain_2025'] == 'large' and r['largest_gain_2026'] == 'medium'
                             for r in self.included), 11)

    def test_cutoffs(self):
        self.assertEqual({r['geo'] for r in self.included if r['lead_2026_pp'] <= 10}, {'FR', 'EL', 'PL'})
        self.assertEqual(Counter(r['largest_gain_2026'] for r in self.included if r['lead_2026_pp'] > 10),
                         {'medium': 12, 'large': 8, 'small': 2})
        self.assertEqual(min(r['lead_2026_pp'] for r in self.included), 3)

    def test_examples(self):
        self.assertEqual([self.rows['ES'][k] for k in ('large_2026_pct', 'medium_2025_pct',
                         'medium_2026_pct', 'medium_gain_2026_pp')], [744, 301, 489, 188])
        self.assertEqual([self.rows['EU27_2020'][s + '_gain_2026_pp'] for s in ('medium', 'large')], [160, 158])
        self.assertEqual(self.rows['SI']['small_gain_2025_pp'], -10)

    def test_source_change(self):
        with self.assertRaises(ValueError):
            study.extract(self.raw + b' ')
        for key, value in [(('PT', 1, 2026), (0, 'u')), (('NL', 0, 2025), (288, '')),
                           (('ES', 1, 2026), (1100, '')), (('FR', 0, 2025), (None, ''))]:
            with self.assertRaises(ValueError):
                study.compare({**self.cells, key: value})

    def test_ties(self):
        cells = dict(self.cells)
        cells['ES', 1, 2026] = (470, '')
        tied = next(r for r in study.compare(cells) if r['geo'] == 'ES')
        self.assertEqual((tied['largest_gain_2026'], tied['lead_2026_pp']), ('tie', 0))

    def test_reader(self):
        with ZipFile(site.ROOT / site.ROUTE / site.KIT) as z:
            self.assertEqual(z.read('isoc_e_aits.json'), self.raw)
            self.assertEqual(z.read('compare.py'), (site.ROOT / 'scripts/firm_size.py').read_bytes())
            self.assertEqual(z.read('ai-by-size.csv'), study.csv_bytes(list(self.rows.values())))
            self.assertEqual(z.read('ai-by-size.csv'), (site.ROOT / site.ROUTE / 'ai-by-size.csv').read_bytes())


    def test_published_combined_rates(self):
        combined, peers, crossed = site.combined_rates(self.raw, list(self.rows.values()))
        with ZipFile(site.ROOT / site.STUDY / 'reproduce.zip') as archive:
            data = gzip.decompress(archive.read('raw/isoc_e_aits.tsv.gz')).decode()
        table = csv.reader(io.StringIO(data), delimiter='\t')
        col = [k.strip() for k in next(table)].index('2026')
        expected = {}
        for r in table:
            stem, geo = r[0].rsplit(',', 1)
            if stem == 'A,10-249,C10-T951_X_L,ANY,PC_ENT' and geo in self.rows:
                expected[geo] = int(Decimal(r[col]) * 10)
        self.assertEqual(len(expected), 28)
        self.assertEqual(combined, expected)
        self.assertEqual((peers['BE'], combined['BE']), (672, 488))
        self.assertEqual((peers['CZ'], combined['CZ']), (500, 338))
        self.assertNotIn('CZ', crossed)
        self.assertIn('NL', peers)
        self.assertNotIn('PT', peers)
        self.assertEqual({g for g in peers if (peers[g] > 500) != (combined[g] > 500)}, set(crossed))

    def test_peer_sources(self):
        with self.assertRaises(ValueError):
            site.combined_rates(self.raw + b' ', list(self.rows.values()))
        with self.assertRaises(ValueError):
            site.combined_rates(self.raw, self.included)
        for prefix in site.LANG.values():
            text = (site.ROOT / prefix / site.ROUTE / 'index.html').read_text(encoding='utf-8')
            self.assertEqual(text.count('id="peers"'), 1)
            page_url = 'https://a-samadi.com/' + prefix + site.ROUTE
            self.assertEqual(text.count(f'href="{page_url}#peers"'), 1)
            self.assertNotIn('href="#peers"', text)
            self.assertEqual(text.count('firm-size-v1.0.0/'), 3)
            self.assertIn('Samadi-AI-Peers.html', text)
            self.assertIn('comparisons.csv', text)


    def test_growth_measures(self):
        results = site.growth_measures(self.rows.values())
        self.assertEqual(len(results), 25)
        self.assertFalse(set(results) & {'PT', 'NL', 'EU27_2020'})
        self.assertEqual(results['ES'], dict(share='large', points='medium', relative='small', percent=663))
        self.assertEqual(results['IE']['relative'], 'medium')
        self.assertEqual(results['BE']['points'], results['BE']['relative'])
        self.assertEqual(sum(r['points'] != r['relative'] for r in results.values()), 21)
        groups = [g for g, r in results.items() if len({r[k] for k in ('share', 'points', 'relative')}) == 3]
        self.assertEqual(sorted(groups), 'AT CY CZ EE EL ES FI IT LU SE SI'.split())
        for geo, result in results.items():
            row = self.rows[geo]
            rates = {k: Decimal(row[k + '_2026_pct']) / row[k + '_2025_pct'] - 1 for k in study.LABELS}
            winner = max(rates, key=rates.get)
            self.assertEqual(result['relative'], winner)
            self.assertEqual(result['percent'], int((rates[winner] * 1000).to_integral_value(rounding='ROUND_HALF_UP')))

    def test_growth_input_requires_review(self):
        for changed in [{'small_2025_pct': 0}, {'large_2026_pct': None}, {'large_2026_pct': 489},
                        {'largest_gain_2026': 'small'}, {'medium_2026_pct': 471},
                        {'small_2026_pct': 279}]:
            rows = {**self.rows, 'ES': {**self.rows['ES'], **changed}}
            with self.assertRaises(ValueError):
                site.growth_measures(rows.values())
        with self.assertRaises(ValueError):
            site.growth_measures(self.included[:-1])
        with self.assertRaises(ValueError):
            site.growth_measures(self.included + self.included[:1])

    def test_measure_links(self):
        for lang, prefix in site.LANG.items():
            page = (site.ROOT / prefix / site.ROUTE / 'index.html').read_text(encoding='utf-8')
            self.assertEqual(page.count('id="growth"'), 1)
            self.assertIn('href="https://a-samadi.com/' + prefix + site.ROUTE + '#growth"', page)
            self.assertEqual(page.count('citation-audit-v1.0.0/'), 4)
            self.assertEqual(page.count('Samadi-AI-Citation-Audit.html'), 1)
            self.assertIn('citation-audit-v1.0.0/audit.csv', page)


if __name__ == '__main__':
    unittest.main()
