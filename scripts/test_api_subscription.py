"""Verify the frozen seven-case source and the visible calculation examples."""
from hashlib import sha256
import json
import unittest

import build_api_subscription as build
from seo_document import Document


class QuoteLimit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (build.ROOT / 'scripts/fixtures/monthly-usage.csv').read_bytes()
        cls.pages = build.outputs(build.ROOT)

    def test_examples(self):
        rows, csv = build.fee_table(self.raw)
        self.assertEqual(len(rows), 7)
        self.assertEqual([r[-1] for r in rows],
                         ['200.00', '187.50', '175.00', '162.50', '150.00', '137.50', '125.00'])
        for i, excess, annual, price in rows:
            self.assertEqual(excess, 500*i)
            self.assertEqual(annual, 1800 + 150*i)
            self.assertEqual(12*int(price.replace('.', '')) + 30*excess, 240000)
        self.assertEqual(csv, self.pages[build.ROUTE + build.TABLE])

    def test_new_source_needs_review(self):
        with self.assertRaises(ValueError):
            build.fee_table(self.raw.replace(b'12000', b'12001'))

    def test_rollover(self):
        raw = (build.ROOT / 'scripts/fixtures/api-rollover-orders.csv').read_bytes()
        rows, csv = build.order_limits(raw)
        self.assertEqual(len(csv.splitlines()), 925)
        self.assertEqual(self.pages[build.ROUTE + build.LIMITS], csv)
        self.assertEqual(rows, [
            ('busy', '50.00', '50.00'), ('low', '0.00', ''),
            ('high', '', ''), ('pairs', '50.00', '12.50')])
        with self.assertRaises(ValueError):
            build.order_limits(raw.replace(b'1800.00', b'1800.01'))
        for lang, prefix in build.LANG.items():
            raw = self.pages[prefix + build.ROUTE + 'index.html'].decode()
            page = Document(raw)
            self.assertIn(build.CARRY_SOURCE + build.GUIDES[lang], raw)
            self.assertIn(build.CARRY_ZIP, raw)
            self.assertIn(build.SITE + build.ROUTE + build.LIMITS, raw)
            self.assertEqual(len(page.tags('table')), 2)
            self.assertEqual(len(page.tags('option')), 7)
            self.assertIn('id="addon"', raw)

    def test_editions(self):
        script = (build.ROOT / build.ROUTE / 'bill.js').read_bytes()
        for lang, prefix in build.LANG.items():
            raw = self.pages[prefix + build.ROUTE + 'index.html'].decode()
            page = Document(raw)
            url = build.SITE + prefix + build.ROUTE
            self.assertEqual([x.get('href') for x in page.tags('link') if x.get('rel') == 'canonical'], [url])
            self.assertEqual(len(page.tags('input')), 17)
            self.assertEqual(len(page.tags('tr')), 13)
            self.assertIn('bill.js?v=' + sha256(script).hexdigest()[:12], raw)
            self.assertIn(build.SOURCE + build.GUIDES[lang], raw)
            self.assertIn(build.DOWNLOAD, raw)
            self.assertFalse(page.tags('form'))
            graph = json.loads(next(n.content() for n in page.tags('script')
                                    if n.get('type') == 'application/ld+json'))['@graph'][0]
            self.assertEqual(graph['author']['@id'], build.SITE + '#person')
            self.assertEqual(graph['@type'], 'WebApplication')
            self.assertEqual(graph['url'], url)
            self.assertEqual(graph['inLanguage'], lang)


if __name__ == '__main__':
    unittest.main()
