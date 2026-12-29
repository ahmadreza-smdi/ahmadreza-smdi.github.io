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

    def test_web_and_local_edition(self):
        files = finder.outputs(finder.ROOT)
        tables = json.loads((finder.ROOT / finder.ROUTE / finder.SOURCE).read_bytes())['resources']
        addresses = [r['path'] for r in tables]
        self.assertEqual(len(set(addresses)), 40)
        self.assertEqual(sum(len(r['schema']['fields']) for r in tables), 440)
        with ZipFile(BytesIO(files[finder.ROUTE + finder.KIT])) as z:
            self.assertEqual(len(z.namelist()), 3)
            for lang, prefix in finder.LANG.items():
                page = Document(files[prefix + finder.ROUTE + 'index.html'].decode())
                desk = Document(z.read('Finder-' + lang + '.html').decode())
                self.assertEqual([a.get('href') for a in page.tags('a') if 'download' in a.attrs],
                                 [SITE + finder.ROUTE + finder.KIT])
                self.assertEqual(len(desk.tags('input')), 2)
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
