"""Verify the frozen Eurostat comparison and its three language editions."""
from collections import Counter
import csv
import io
import unittest
from zipfile import ZipFile

import build_technology_use as build
import technology_use as tech


class TechnologyUseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = build.sources(build.ROOT)
        cls.values = tech.extract(cls.raw)
        cls.files = build.outputs(build.ROOT)

    def test_cells(self):
        self.assertEqual(len(self.values), 280)
        self.assertEqual(self.values[tech.EU, 'GE3'], (152, 468))
        self.assertEqual(self.values['DE', 'GE3'], (160, 433))
        self.assertEqual(self.values['RO', 'GE3'], (74, 613))

    def test_require_review(self):
        with self.assertRaises(ValueError):
            tech.extract(self.raw + b' ')
        with self.assertRaises(ValueError):
            tech.compare(dict(list(self.values.items())[1:]))
        for bad in [(101, 100), (1, 1001), (False, 100), (-1, 20), (1000, 1000)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                tech.compare(self.values | {('RO', 'GE3'): bad})

    def test_pairs(self):
        cases = list(csv.DictReader(io.StringIO(tech.country_pairs(self.values).decode())))
        self.assertEqual(len(cases), 27 * 26 // 2)
        self.assertEqual(len({(r['geo_a'], r['geo_b']) for r in cases}), len(cases))
        counts = Counter()
        clear = 0
        for r in cases:
            a, b = r['geo_a'], r['geo_b']
            self.assertTrue(a in tech.MEMBERS and b in tech.MEMBERS and a < b)
            x, y = self.values[a, 'GE3']
            u, v = self.values[b, 'GE3']
            counts[r['order']] += 1
            if r['order'] == 'reversed':
                self.assertNotEqual(x > u, y > v)
                clear += min(abs(x-u), abs(y-v)) > 10
            if r['order'] == 'tie':
                self.assertTrue(x == u or y == v)
        self.assertEqual(counts, dict(same=213, reversed=134, tie=4))
        self.assertEqual(clear, 109)

    def test_threshold(self):
        groups, _ = tech.compare(self.values)
        self.assertEqual(len(groups['GE3']), 10)
        self.assertIn('SE', groups['GE3'])
        groups, _ = tech.compare(self.values | {('SE', 'GE3'): (100, 500)})
        self.assertNotIn('SE', groups['GE3'])

    def test_editions(self):
        for lang, prefix in build.LANG.items():
            body = self.files[prefix + build.ROUTE + 'index.html'].decode()
            self.assertEqual(body.count('scope="row"'), 38)
            self.assertIn(build.TABLE_URL.replace('&', '&amp;'), body)
            self.assertIn('samadi-ai-use-' + lang + '.ris', body)
            self.assertIn(build.KIT, body)
            self.assertIn(build.PAIRS, body)
            self.assertIn(build.SITE + prefix + build.ROUTE, body)

    def test_links_stay_with_their_explanations(self):
        for lang, prefix in build.LANG.items():
            doc = build.Document(self.files[prefix + build.ROUTE + 'index.html'].decode())
            for resource, section in [(tech.TABLE, 'technology'), (build.PAIRS, 'comparison'),
                                      (f'samadi-ai-use-{lang}.ris', 'cite')]:
                with self.subTest(lang=lang, resource=resource):
                    target = build.SITE + build.ROUTE + resource
                    links = [a for a in doc.tags('a') if a.get('href') == target]
                    self.assertEqual(len(links), 1)
                    paragraph = links[0].parent
                    self.assertEqual(paragraph.tag, 'p')
                    self.assertEqual(paragraph.parent.get('id'), section)
                    self.assertTrue(any(isinstance(t, str) and any(c.isalpha() for c in t)
                                        for t in paragraph.children))

    def test_offline_copy(self):
        with ZipFile(io.BytesIO(self.files[build.ROUTE + build.KIT])) as archive:
            self.assertEqual(archive.read('isoc_e_aits.json'), self.raw)
            for item in (tech.TABLE, build.PAIRS, *(f'samadi-ai-use-{l}.ris' for l in build.LANG)):
                self.assertEqual(archive.read(item), self.files[build.ROUTE + item])


if __name__ == '__main__':
    unittest.main()
