"""Build a reference library from verified study downloads and the three earlier collections."""
import argparse
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
GUIDE = 'studies/business-ai/'
EARLY = GUIDE + 'research.zip'
LATER = 'assets/resources/Samadi-Score-Changes-1.0.zip'
PREVIOUS = GUIDE + 'Samadi-Business-AI-2026-12-29.zip'
EXPORT = GUIDE + 'Samadi-Business-AI-55.zip'
SIZES = {'en': (13, 15, 19, 20), 'fa': (13, 15, 19, 20), 'ar': (8, 10, 14, 15)}


def require(ok, what):
    if not ok:
        raise ValueError(what)


def parse(blob, lang):
    rows = {}
    prefix = '' if lang == 'en' else lang + '/'
    for record in blob.decode('utf-8-sig').strip().split('\n\n'):
        lines = record.splitlines()
        values = {line[:2]: line[6:] for line in lines[:-1]}
        require(len(lines) == 8 and lines[-1] == 'ER  -'
                and all(v[2:6] == '  - ' and v[6:].strip() for v in lines[:-1])
                and set(values) == {'TY','AU','TI','UR','PY','LA','N1'}, 'Unexpected RIS fields')
        url = values['UR']
        require(url not in rows and url.startswith(SITE + prefix)
                and re.fullmatch(r'(?:fa/|ar/)?(?:studies|tools)/[a-z0-9-]+/', url[len(SITE):])
                and values['LA'] == lang and values['TY'] == 'ELEC'
                and values['AU'] == 'Samadi, Ahmadreza' and values['PY'] == '2026',
                'Check the citation type, address, language, year and author')
        rows[url] = values
    return rows


def collection(root, lang):
    prefix = '' if lang == 'en' else lang + '/'
    name = f'sources-{lang}.ris'
    raw = (root / GUIDE / name).read_bytes()
    with ZipFile(root / EARLY) as z:
        require(z.read(name) == raw, 'Original collection changed')
    with ZipFile(root / LATER) as z:
        larger = parse(z.read(f'all-{lang}.ris'), lang)
    with ZipFile(root / PREVIOUS) as z:
        prior = parse(z.read(f'complete/samadi-{lang}.ris'), lang)
    early = parse(raw, lang)
    feed = ET.parse(root / prefix / GUIDE / 'feed.xml')
    complete = {}
    for entry in feed.findall('{*}entry'):
        url = entry.findtext('{*}id')
        link, = [v for v in entry.findall('{*}link') if v.get('rel') == 'related']
        source = link.get('href')
        require(source.startswith(SITE) and re.fullmatch(r'[a-z0-9/-]+\.ris', source[len(SITE):]),
                'Use a first-party citation')
        entries = parse((root / source[len(SITE):]).read_bytes(), lang)
        require(url in entries and url not in complete and link.get('hreflang') == lang,
                'Feed item needs one matching source')
        complete[url] = entries[url]
    # The older editions include the stand-alone cost calculator in English and Persian.
    if lang != 'ar':
        tool = SITE + prefix + 'tools/ai-agent-cost-calculator/'
        require(tool not in complete, 'Check the calculator in the feed')
        complete[tool] = early[tool]
    require(tuple(map(len, (early, larger, prior, complete))) == SIZES[lang], 'Review the edition counts')
    for older in (early, larger, prior):
        require(all(complete.get(url) == row for url, row in older.items()),
                'Changed citation in a prior collection')
    require(set(early) < set(larger) < set(prior) < set(complete), 'Earlier collections must be nested')
    for url, record in complete.items():
        doc = Document((root / url[len(SITE):] / 'index.html').read_text(encoding='utf-8'))
        title, = doc.tags('title')
        require(doc.indexable() and [v.get('href') for v in doc.links('canonical')] == [url]
                and [v.get('lang') for v in doc.tags('html')] == [lang]
                and title.text().split(' | ')[0] == record['TI'], 'Check title and address of ' + url)
    return {folder: [complete[u] for u in sorted(set(complete)-set(previous))]
            for folder, previous in [('complete', {}), ('after-34', early), ('after-40', larger),
                                     ('after-52', prior)]}


def key(row):
    return 'samadi-' + row['UR'].rstrip('/').split('/')[-1] + '-' + row['LA']


def formats(entries):
    ris = ''.join(''.join(f'{k}  - {r[k]}\n' for k in ('TY','AU','TI','PY','LA','UR','N1'))
                  + 'ER  -\n\n' for r in entries).rstrip() + '\n'
    csl = [{'id': key(r), 'type': 'webpage',
            'author': [{'family': 'Samadi', 'given': 'Ahmadreza'}],
            'title': r['TI'], 'issued': {'date-parts': [[int(r['PY'])]]},
            'language': r['LA'], 'URL': r['UR'], 'note': r['N1']} for r in entries]
    def bibtext(s):
        require(not re.search(r'[{}\\^~]', s), 'Review special characters in BibTeX')
        return re.sub(r'([&%$#_])', r'\\\1', s)
    bib = []
    for r in entries:
        fields = [('author', r['AU']), ('title', '{'+bibtext(r['TI'])+'}'),
                  ('year', r['PY']), ('language', r['LA']), ('url', r['UR']),
                  ('note', bibtext(r['N1']))]
        bib.append('@misc{' + key(r) + ',\n'
                   + ',\n'.join('  '+k+' = {'+v+'}' for k,v in fields) + '\n}')
    return {'ris': ris, 'json': json.dumps(csl, ensure_ascii=False, indent=2)+'\n',
            'bib': '\n\n'.join(bib)+'\n'}


def outputs(root):
    members = {'README.txt': (root/'locales/study-library.txt').read_text(encoding='utf-8')}
    out = {}
    for lang in SIZES:
        for folder, records in collection(root, lang).items():
            for ext, text in formats(records).items():
                members[f'{folder}/samadi-{lang}.{ext}'] = text
                if folder == 'complete' and ext == 'ris':
                    out[GUIDE+f'references-{lang}.ris'] = text.encode('utf-8')
    data = io.BytesIO()
    with ZipFile(data, 'w') as archive:
        for name, text in sorted(members.items()):
            item = ZipInfo(name, date_time=(2026,12,29,0,0,0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, text.encode('utf-8'))
    out[EXPORT] = data.getvalue()
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, payload in outputs(ROOT).items():
        target = ROOT / name
        require(target.resolve() == target, 'Unexpected symlink')
        if args.write:
            target.write_bytes(payload)
        else:
            require(target.read_bytes() == payload, 'Rebuild '+name)
    print('Verified 55 distinct addresses and additions to three previous collections.')
