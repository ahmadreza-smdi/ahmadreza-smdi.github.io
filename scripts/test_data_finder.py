"""Check the published rates, source keys and offline package without the network."""
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import build_data_finder as finder
from seo_document import Document, SITE


class FinderTest(unittest.TestCase):
    def test_citation_pairs(self):
        config = json.loads((finder.ROOT / 'locales/business-ai-data.json').read_bytes())
        for lang in finder.LANG:
            section = finder.citation_threshold(finder.ROOT, config, lang)
            self.assertIn('id="three-sources"', section)
            self.assertIn('citation-counts-v1.0.0/counts/', section)
            self.assertIn(config['languages'][lang]['citation_guide'], section)
            for value in (18, 24, 10, 5):
                self.assertIn(str(value).translate(str.maketrans('0123456789', config['digits'][lang])), section)

    def test_citation_checks(self):
        config = json.loads((finder.ROOT / 'locales/business-ai-data.json').read_bytes())
        with tempfile.TemporaryDirectory() as td:
            fixture = Path(td) / 'scripts/fixtures/citation-answers.csv'
            source = Path(td) / 'studies/ai-citation-stability/citations.csv'
            for path in (fixture, source):
                path.parent.mkdir(parents=True)
                path.write_bytes((finder.ROOT / path.relative_to(td)).read_bytes())
            raw = fixture.read_bytes()
            fixture.write_bytes(raw + b'\n')
            with self.assertRaisesRegex(ValueError, 'citation answers'):
                finder.citation_threshold(Path(td), config, 'en')
            for before, after, issue in (
                    (b'Q01,A', b'Q01,B', 'citation pair'),
                    (b'Q01,A,2,1,1', b'Q01,A,2,2,1', 'citation pair'),
                    (b'Q01,A,2,1,1', b'Q01,A,0,1,1', 'citation pair'),
                    (b'Q12,A,6,3,1', b'Q12,A,2,3,1', 'citation pair')):
                modified = raw.replace(before, after)
                self.assertNotEqual(modified, raw)
                fixture.write_bytes(modified)
                config['citation_sha256'] = finder.sha256(modified).hexdigest()
                with self.assertRaisesRegex(ValueError, issue):
                    finder.citation_threshold(Path(td), config, 'en')

    def test_booking_denominators(self):
        raw, _ = finder.rates(finder.ROOT)
        result = {r['rule']: r for r in csv.DictReader(StringIO(raw))}
        self.assertEqual(list(result), ['first', 'again', 'unique', 'receipt'])
        self.assertEqual(list(result['unique'].values())[1:],
                         ['70', '36', '106', '140', '36', '0', '51.4', '34.0', '25.7'])
        self.assertEqual([r['double_bookings'] for r in result.values()], ['60', '36', '0', '0'])

    def test_missing_event(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / finder.PLAN
            out.mkdir(parents=True)
            for filename in ['steps.csv', 'outcomes.csv']:
                lines = (finder.ROOT / finder.PLAN / filename).read_bytes().splitlines(keepends=True)
                (out / filename).write_bytes(b''.join(lines[:-1] if filename == 'steps.csv' else lines))
            with self.assertRaisesRegex(ValueError, 'event order'):
                finder.rates(Path(td))

    def test_unreviewed_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / finder.ROUTE
            out.mkdir(parents=True)
            (out / finder.SOURCE).write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'catalogue revision'):
                finder.catalogue(Path(td))

    def test_missing_table_or_study_edition(self):
        tables = finder.catalogue(finder.ROOT)
        editions = {s['path'] for t in tables for s in t['sources']}
        with self.assertRaisesRegex(ValueError, 'study CSV coverage'):
            finder.verify_coverage(finder.ROOT, tables[:-1], editions)
        changed = dict(tables[-1], sources=tables[-1]['sources'][1:])
        with self.assertRaisesRegex(ValueError, 'study CSV coverage'):
            finder.verify_coverage(finder.ROOT, tables[:-1] + [changed], editions)

    def test_overtime_edition(self):
        path = finder.ROOT / finder.ROUTE
        earlier = json.loads((path / 'datapackage.json').read_bytes())['resources']
        tables = finder.catalogue(finder.ROOT)
        self.assertEqual(tables[:-1], earlier)
        added = tables[-1]
        self.assertEqual(added['path'], SITE + 'studies/ai-time-savings/overtime.csv')
        self.assertEqual(added['recordCount'], 7)
        self.assertEqual(len(added['schema']['fields']), 12)
        self.assertEqual(len(added['sources']), 3)
        self.assertEqual(set(added['rowMeaning']), set(finder.LANG))

    def test_web_and_local_edition(self):
        files = finder.outputs(finder.ROOT)
        tables = json.loads((finder.ROOT / finder.ROUTE / finder.SOURCE).read_bytes())['resources']
        addresses = [r['path'] for r in tables]
        self.assertEqual(len(set(addresses)), 43)
        self.assertEqual(sum(len(r['schema']['fields']) for r in tables), 474)
        with ZipFile(BytesIO(files[finder.ROUTE + finder.KIT])) as z:
            self.assertEqual(len(z.namelist()), 3)
            for lang, prefix in finder.LANG.items():
                raw = files[prefix + finder.ROUTE + 'index.html'].decode()
                marker = 'id="eu-ai-share-checks"'
                self.assertEqual(raw.count(marker), 1)
                self.assertIn(f'<p><span {marker}></span>', raw)
                page = Document(raw)
                desk = Document(z.read('Finder-' + lang + '.html').decode())
                self.assertEqual([a.get('href') for a in page.tags('a') if 'download' in a.attrs],
                                 [SITE + finder.ROUTE + finder.KIT])
                self.assertEqual(len(desk.tags('input')), 2)
                self.assertEqual(len([s for s in desk.tags('details') if s.get('class') == 'source']), len(tables))
                self.assertFalse(desk.tags('link'))
                self.assertTrue(all(not s.get('src') for s in desk.tags('script')))
                self.assertCountEqual([el.get('data-hash') for el in desk.tags('article')],
                                      [t['hash'][7:] for t in tables])
                for doc in (page, desk):
                    self.assertEqual([e.get('lang') for e in doc.tags('html')], [lang])
                    self.assertCountEqual([a.get('href') for a in doc.tags('a') if a.get('href') in addresses],
                                          addresses)


if __name__ == '__main__':
    unittest.main()
