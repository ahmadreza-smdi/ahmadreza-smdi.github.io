"""Keep standalone page captures and reader downloads consistent."""
import json
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from build_study_library import GUIDE, SIZES, EXPORT, ROOT, SITE, collection, key, parse
from study_citations import with_citation, without_citation


# These page templates include publication metadata. Other pages can be cited
# through their RIS records, including the original guide and calculators.
ENRICHED = {
    'ai-document-accuracy',
    'ai-cost-per-resolution', 'ai-property-id-search', 'ai-retry-cost',
    'ai-construction-eu', 'ai-real-estate-eu', 'ai-transport-storage-eu',
    'ai-time-savings', 'ai-repeat-purchase', 'ai-vendor-scorecard',
    'ai-multilingual-search-evaluation', 'ai-adoption-gap',
}


class CitationChecks(unittest.TestCase):
    def test_feeds_and_archives(self):
        editions = set()
        works = set()
        with ZipFile(ROOT / EXPORT) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 37)
            for lang in SIZES:
                channel = ('' if lang == 'en' else lang + '/') + GUIDE
                feed = ET.parse(ROOT / channel / 'feed.xml')
                attached, = [v for v in feed.findall('{*}link') if v.get('rel') == 'related']
                direct = GUIDE + f'references-{lang}.ris'
                self.assertEqual(attached.get('href'), SITE + direct)
                self.assertEqual(attached.get('hreflang'), lang)
                self.assertEqual((ROOT / direct).read_bytes(), z.read(f'complete/samadi-{lang}.ris'))
                sets = collection(ROOT, lang)
                for folder, entries in sets.items():
                    base = f'{folder}/samadi-{lang}'
                    index = parse(z.read(base+'.ris'), lang)
                    csl = json.loads(z.read(base+'.json'))
                    self.assertEqual(list(index.values()), entries)
                    self.assertEqual([x['id'] for x in csl], [key(r) for r in entries])
                    bib = z.read(base+'.bib').decode('utf-8')
                    for row, item in zip(entries, csl):
                        self.assertEqual((item['title'], item['URL'], item['language'], item['note']),
                                         (row['TI'], row['UR'], lang, row['N1']))
                        self.assertEqual(item['author'], [{'family':'Samadi', 'given':'Ahmadreza'}])
                        self.assertEqual(item['issued'], {'date-parts': [[int(row['PY'])]]})
                        self.assertEqual(bib.count('@misc{'+item['id']+','), 1)
                        self.assertEqual(bib.count('url = {'+item['URL']+'}'), 1)
                for r in sets['complete']:
                    editions.add(r['UR'])
                    works.add(r['UR'].split('/')[-2])
        self.assertEqual((len(works), len(editions)), (20, 55))

    def test_page_citations(self):
        count = 0
        for lang in SIZES:
            for row in collection(ROOT, lang)['complete']:
                slug = row['UR'].split('/')[-2]
                if slug not in ENRICHED:
                    continue
                count += 1
                directory = ROOT / row['UR'][len(SITE):]
                page = (directory / 'index.html').read_text(encoding='utf-8')
                filename = key(row) + '.ris'
                ris = (directory / filename).read_text(encoding='utf-8')
                self.assertEqual(page, with_citation(page, filename, ris))
                self.assertEqual(without_citation(page).split('</head>')[1], page.split('</head>')[1])
                name = {'en': 'Ahmadreza Samadi', 'fa': 'احمدرضا صمدی', 'ar': 'أحمدرضا صمدي'}[lang]
                self.assertIn(f'<meta name="DC.creator" content="{name}">', page)
                self.assertIn('AU  - Samadi, Ahmadreza', ris.splitlines())
                meta = f'<meta name="author" content="{name}">'
                prefix = '' if lang == 'en' else lang + '/'
                visible = f'<p class="by"><a href="{SITE}{prefix}about.html">{name}</a>'
                for wrong in (page.replace(meta, ''), page.replace(meta, meta + meta),
                              page.replace(meta, meta.replace(name, 'Another Author')),
                              page.replace(visible, visible.replace(name, 'Another Author'))):
                    with self.assertRaises(ValueError):
                        with_citation(wrong, filename, ris)
                self.assertEqual(page.count('name="DC.creator"'), 1)
                self.assertEqual(page.count('rel="describedby"'), 1)
        self.assertEqual(count, 35)

    def test_wrong_credit_and_date(self):
        path = ROOT / 'studies/ai-retry-cost'
        page = (path/'index.html').read_text(encoding='utf-8')
        filename = 'samadi-ai-retry-cost-en.ris'
        citation = (path/filename).read_text(encoding='utf-8')
        for old, new in [('Samadi, Ahmadreza', 'Another Author'), ('LA  - en', 'LA  - fa'),
                         ('PY  - 2026', 'PY  - 2025'), ('TI  - ', 'TI  - Typo '),
                         ('/ai-retry-cost/', '/ai-time-savings/'), ('TY  - ELEC', 'TY  - JOUR')]:
            with self.assertRaises(ValueError):
                with_citation(page, filename, citation.replace(old, new))
        with self.assertRaises(ValueError):
            parse((citation.strip() + '\n\n' + citation).encode(), 'en')


if __name__ == '__main__':
    unittest.main()
