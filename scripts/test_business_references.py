"""Validate the public business AI bibliography offline against the original pages."""
from csv import DictReader
from io import StringIO
import json
from pathlib import Path
import unittest
from urllib.parse import urljoin
from zipfile import ZipFile

from seo_document import Document, SITE, nodes

ROOT = Path(__file__).resolve().parents[1]
GUIDE = 'studies/business-ai/'
CODES = {'en': ('', 13), 'fa': ('fa/', 13), 'ar': ('ar/', 8)}


def references(text):
    items = []
    record = {}
    for line in text.splitlines():
        if not line and not record:
            continue
        if line == 'ER  -':
            if set(record) != {'TY', 'TI', 'AU', 'UR', 'PY', 'LA', 'N1'}:
                raise ValueError('Incomplete reference')
            items.append(record)
            record = {}
            continue
        tag, sep, value = line.partition('  - ')
        if not sep or not value.strip() or tag in record or (not record and tag != 'TY'):
            raise ValueError('Invalid or repeated RIS field')
        record[tag] = value
    if record:
        raise ValueError('Missing end marker')
    return items


class BusinessReferences(unittest.TestCase):
    def test_downloads(self):
        ids = set()
        with ZipFile(ROOT / GUIDE / 'research.zip') as archive:
            expected = {'README.txt', 'راهنما.txt', 'اقرأني.txt', 'reproduce.py',
                        'review-limits.csv', 'sources.csv'}
            expected.update(f'sources-{lang}.{ext}' for lang in CODES for ext in ('ris', 'json'))
            self.assertCountEqual(archive.namelist(), expected)
            sources = list(DictReader(StringIO(archive.read('sources.csv').decode('utf-8-sig'))))
            self.assertEqual(34, len(sources))
            self.assertEqual(34, len({row['url'] for row in sources}))
            for language, (prefix, count) in CODES.items():
                name = f'sources-{language}.ris'
                data = archive.read(name)
                self.assertEqual(data, (ROOT / GUIDE / name).read_bytes())
                rows = [row for row in sources if row['language'] == language]
                ris = references(data.decode())
                csl = json.loads(archive.read(f'sources-{language}.json'))
                self.assertEqual([count] * 3, list(map(len, (rows, ris, csl))))
                for slug in ('ai-booking-confirmations', 'ai-property-id-search', 'ai-real-estate-eu', 'ai-construction-eu', 'ai-transport-storage-eu'):
                    study = f'studies/{slug}/'
                    filename = f'samadi-{slug}-{language}.ris'
                    single = references((ROOT / prefix / study / filename).read_text())
                    self.assertEqual(1, len(single))
                    self.assertEqual([r for r in ris if r['UR'] == SITE + prefix + study], single)
                for row, item, entry in zip(rows, ris, csl):
                    with self.subTest(url=row['url']):
                        url = row['url']
                        self.assertTrue(url.startswith(SITE + prefix) and url.endswith('/'))
                        page = Document((ROOT / url[len(SITE):] / 'index.html').read_text())
                        self.assertEqual(language, page.tags('html')[0].get('lang'))
                        self.assertEqual([url], [a.get('href') for a in page.tags('link')
                                                 if a.get('rel') == 'canonical'])
                        self.assertEqual(row['title'], page.tags('title')[0].text())
                        dates = {node['dateModified'][:10]
                                 for block in page.blocks() for node in nodes(json.loads(block))
                                 if node.get('dateModified')}
                        self.assertEqual(dates, {row['updated']} if row['updated'] else set())
                        title = row['title'].split(' | ')[0]
                        self.assertEqual('Ahmadreza Samadi', row['author'])
                        self.assertEqual(item, dict(TY='ELEC', AU='Samadi, Ahmadreza', PY='2026',
                                                    TI=title, UR=url, LA=language, N1=entry['note']))
                        self.assertEqual(entry['type'], 'webpage')
                        self.assertEqual(entry['author'], [{'family': 'Samadi', 'given': 'Ahmadreza'}])
                        self.assertEqual(entry['issued'], {'date-parts': [[2026]]})
                        self.assertEqual((entry['title'], entry['language'], entry['URL']),
                                         (title, language, url))
                        ids.add(entry['id'])
        self.assertEqual(len(ids), 34)

    def test_reader_links(self):
        for lang, (prefix, _) in CODES.items():
            for path in [prefix + GUIDE + 'index.html'] + (['press.html'] if lang == 'en' else []):
                page = Document((ROOT / path).read_text())
                target = SITE + GUIDE + f'sources-{lang}.ris'
                self.assertEqual(1, sum('download' in a.attrs and bool(a.text()) and
                                       urljoin(SITE + path, a.get('href')) == target
                                       for a in page.tags('a')))
                self.assertIn(target, (ROOT / path).with_suffix('.md').read_text())

    def test_reject_corrupt_records(self):
        for broken in ('TY  - ELEC\nTY  - ELEC', 'AU  - Wrong order', 'TY  - ELEC\nER  -',
                       'TY  - ELEC\nTI  - ', 'TY  - ELEC\nTI  - Truncated'):
            with self.assertRaises(ValueError):
                references(broken)


if __name__ == '__main__':
    unittest.main()
