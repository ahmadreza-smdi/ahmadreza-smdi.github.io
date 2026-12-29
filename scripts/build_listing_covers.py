"""Regenerate the fictional cover test without changing the property ID model results."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from itertools import permutations
import json
from pathlib import Path
import re
from zipfile import ZipFile

from build_sector_briefs import table

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://a-samadi.com/'
ROUTE = 'studies/ai-property-id-search/'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/photo-files-v1.0.0/property/files/'
LOCALES = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
CSV = 'listing-covers.csv'
ZIP = 'Samadi-Listing-Covers-1.0.zip'
START = '<!-- listing-covers:start -->'
END = '<!-- listing-covers:end -->'


def check(ok, text):
    if not ok:
        raise ValueError(text)


def layouts(root, meta):
    folder = root / ROUTE
    for name in (ZIP, CSV):
        check(sha256((folder / name).read_bytes()).hexdigest() == meta['hashes'][name],
              'Verify cover files and examples')
    raw = (folder / CSV).read_bytes()
    with ZipFile(folder / ZIP) as z:
        check(sorted(z.namelist()) == sorted(meta['files']) and z.testzip() is None,
              'Review the cover package')
        for name, digest in meta['files'].items():
            check(sha256(z.read(name)).hexdigest() == digest, 'Check ' + name)
        check(z.read(CSV) == raw, 'Rebuild cover downloads together')
        expected_files = {'approved.csv': ['lobby', 'kitchen', 'lobby', 'balcony'],
                          'covers.csv': ['kitchen', 'lobby', 'balcony', 'lobby'],
                          'swapped.csv': ['lobby', 'balcony', 'lobby', 'kitchen']}
        for name, photos in expected_files.items():
            lines = z.read(name).decode().splitlines()
            check(lines == ['listing,position,photo'] + [
                k + ',' + photo for k, photo in zip(['304,1', '304,2', '403,1', '403,2'], photos)
            ], 'Review ' + name)
    expected = [['cover_304', 'second_304', 'cover_403', 'second_403',
                 'photos_match_by_listing', 'covers_match', 'full_order_matches']]
    counts = Counter()
    approved = tuple(expected_files['approved.csv'])
    for row in sorted(set(permutations(approved))):
        assigned = (sorted(row[:2]) == sorted(approved[:2]) and
                    sorted(row[2:]) == sorted(approved[2:]))
        covers = row[::2] == approved[::2]
        counts[assigned, covers] += 1
        expected.append([*row, str(int(assigned)), str(int(covers)), str(int(row == approved))])
    check(list(csv.reader(StringIO(raw.decode('ascii')))) == expected, 'Recompute cover arrangements')
    check(counts == {(True, True): 1, (True, False): 3, (False, True): 1, (False, False): 7},
          'Review the visible totals')
    return counts


def section(lang, d, counts):
    digits = {'en': '0123456789', 'fa': '۰۱۲۳۴۵۶۷۸۹', 'ar': '٠١٢٣٤٥٦٧٨٩'}[lang]
    rows = [('allCases', (True, True)), ('photosCases', (True, False)),
            ('coverCases', (False, True)), ('noneCases', (False, False))]
    grid = table(d['captionCases'], d['headsCases'].split('~'),
                 [(d[key], digits[counts[pair]]) for key, pair in rows])
    guide = SOURCE + {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[lang]
    text = lambda key: escape(d[key], quote=False)
    link = lambda name, key: '<a href="' + name + '">' + text(key) + '</a>'
    return f"""{START}
<section class="block" id="covers"><div><h2>{text('headingCases')}</h2>
<p>{text('answerCases')}</p>
<p>{text('taskCases')}</p></div>
<figure>{grid}<p>{text('limitCases')}</p></figure></section>
<div class="narrow">
<p>{text('stepCases')}</p>
<p>{link(HOST+ROUTE+ZIP,'getCases')} · {link(HOST+ROUTE+CSV,'csvCases')}</p>
<p>{text('useCases')} {link(guide,'sourceCases')}</p></div>
{END}"""


def generate(root):
    meta = json.loads((root / 'locales/listing-covers.json').read_text(encoding='utf-8'))
    counts = layouts(root, meta)
    for lang, prefix in LOCALES.items():
        path = root / prefix / ROUTE / 'index.html'
        data = path.read_text(encoding='utf-8')
        d = meta['languages'][lang]
        check(data.count(START) == data.count(END) == 1 and data.index(START) < data.index(END),
              'Review section markers')
        old = data[data.index(START):data.index(END)+len(END)]
        html = data.replace(old, section(lang, d, counts))
        graph = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1].strip()
        structured = json.loads(graph)
        page = structured['@graph'][0]
        anchor = HOST + prefix + ROUTE + '#covers'
        check(page['url'] + '#covers' == anchor and
              page.get('hasPart', {}).get('@id', anchor) == anchor, 'Check the page and companion')
        page['hasPart'] = {
            '@type': 'CreativeWork', '@id': anchor, 'url': anchor, 'inLanguage': lang,
            'name': d['headingCases'], 'description': d['answerCases'],
            'author': {'@id': HOST + '#person'}, 'isBasedOn': SOURCE + 'References.csv',
            'encoding': [{'@type': 'MediaObject', 'name': d[key], 'contentUrl': HOST + ROUTE + name,
                          'encodingFormat': mime} for key, name, mime in
                         [('getCases', ZIP, 'application/zip'), ('csvCases', CSV, 'text/csv')]]}
        html = html.replace(graph, json.dumps(structured, ensure_ascii=False, indent=2))
        check(html.count('id="covers"') == 1 and
              '<a href="#covers">' + escape(d['jumpCases']) + '</a>' in html, 'Check cover links')
        yield path, data, html


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for path, before, after in list(generate(ROOT)):
        if before == after:
            continue
        if args.check:
            raise SystemExit('Rebuild ' + str(path.relative_to(ROOT)))
        check(path.resolve() == path and path.read_text(encoding='utf-8') == before,
              'Preserve concurrent edits')
        path.write_text(after, encoding='utf-8')
    print('Checked 12 arrangements and three cover tests.')
