"""Compare two published bases for reported EU use of AI technologies in 2026."""
import argparse
import gzip
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from technology_use import EU, MEMBERS, QUERY, SOURCE, TABLE, TECH, compare, country_pairs, extract, require, table
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-use-by-technology/'
START = 'tools/ai-use-by-firm-size/'
KIT = 'Samadi-EU-AI-Technology-2026.zip'
PAIRS = 'country-pairs.csv'
STUDY = 'studies/business-ai-adoption/'
TABLE_URL = 'https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aits/default/table?lang=en'
SCOPE = 'https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261215-2'


def render(root, config, results, lang):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    template = (root / prefix / START / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Review title and author')
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Review canonical')
    pre = pre.replace(escape(tool['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), e('title') + ' | ' + escape(author))
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)

    def point(v):
        return num(f'{v / 10:.1f}').replace('.', '.' if lang == 'en' else '٫')

    def fraction(v):
        return e('missing') if v is None else point(v) + ('%' if lang == 'en' else '٪')

    values, crossing, pairs, share = results
    tool = {k: tool[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    page = here + ROUTE
    tool.update({'@type': 'WebPage', '@id': page + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['created'], 'breadcrumb': {'@id': crumb['@id']},
                 'citation': [TABLE_URL, SCOPE],
                 'mainEntity': {'@type': 'Dataset', '@id': page + '#comparison',
                                'name': d['title'], 'description': d['desc'], 'url': page,
                                'isPartOf': tool['isPartOf'], 'creator': tool['author'], 'temporalCoverage': '2026',
                                'datePublished': config['created'], 'inLanguage': lang,
                                'isBasedOn': TABLE_URL, 'isAccessibleForFree': True,
                                'distribution': [
                                    {'@type': 'DataDownload', 'encodingFormat': 'text/csv',
                                     'contentUrl': SITE + ROUTE + file} for file in (TABLE, PAIRS)]}})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    extra = extra.replace('</head>', '<link rel="stylesheet" href="/tools/ai-tool-error-rate/rates.css">\n</head>')
    def row(label, record, anchor):
        x, y = record
        return (f'<tr id="{anchor}"><th scope="row">{label}</th>'
                f'<td><bdi dir="ltr">{fraction(x)}</bdi></td><td><bdi dir="ltr">{fraction(y)}</bdi></td></tr>')

    def grid(key, caption, rows):
        return (f'<table><caption>{e(caption)}</caption><thead><tr><th scope="col">{e(key)}</th>'
                f'<th scope="col">{e("colA")}</th><th scope="col">{e("colB")}</th></tr></thead>\n'
                '<tbody>\n' + '\n'.join(rows) + '\n</tbody></table>')

    def link(g):
        return f'<a href="{escape(SOURCE + QUERY + g)}">{escape(d["places"][g])}</a>'

    headings = list(zip(TECH, d['types'], strict=True))
    by_type = grid('measure', 'group', [row(escape(name), values[EU, code], 'type-' + code.lower())
                                       for code, name in headings])
    by_place = grid('place', 'caption', [row(link(g), values[g, 'GE3'], 'country-' + g.lower())
                                         for g in MEMBERS] + [row(link(EU), values[EU, 'GE3'], 'country-eu')])
    countries = [escape(d['places'][g]) for g in crossing['GE3']]
    sep, last = {'en': (', ', ' and '), 'fa': ('، ', ' و '), 'ar': ('، ', ' و')}[lang]
    places = sep.join(countries[:-1]) + last + countries[-1]
    result = e('countries').format(places=places, count=num(len(countries)))
    half = e('half').format(sweden=fraction(values['SE', 'GE3'][1]))
    ro, de = values['RO', 'GE3'], values['DE', 'GE3']
    lead = e('lead').format(all=fraction(values[EU, 'GE3'][0]), users=fraction(values[EU, 'GE3'][1]))
    example = e('example').format(ro_all=fraction(ro[0]), ro_users=fraction(ro[1]),
                                  de_all=fraction(de[0]), de_users=fraction(de[1]))
    reverse = e('pairs').format(reversed=num(pairs['reversed']), same=num(pairs['same']),
                                ties=num(pairs['tied']), total=num(len(MEMBERS)*(len(MEMBERS)-1)//2))
    margin = e('sensitive').format(clear=num(pairs['clear']))
    rounded = e('round').format(ro_all=fraction(ro[0]), ro_users=fraction(ro[1]),
                                any_ro=fraction(share), derived=fraction((ro[0]*1000+share//2)//share))
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    menu = ' · '.join(f'<a href="{page}#{section}">{e(label)}</a>' for section, label in [
        ('countries', 'jump'), ('technology', 'typelink'), ('method', 'proof')])
    card = ''.join(f'<section class="{kind}"><h2>{e(key)}</h2>'
                   f'<p>{e("ro")} · <strong>{fraction(ro[i])}</strong></p>'
                   f'<p>{e("de")} · <strong>{fraction(de[i])}</strong></p></section>'
                   for i, (kind, key) in enumerate([('sheet', 'left'), ('summary', 'right')]))
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{lead}</p>
<p class="note">{byline}</p>
<p>{menu}</p>
<p>{e('prompt')}</p></div>
<div class="pair">{card}</div>
<div class="explain">
<section id="comparison"><h2>{e('compare')}</h2>
<p>{example}</p><p>{reverse}</p><p>{margin}</p>
<p><a href="{SITE+ROUTE+PAIRS}">{e('paircsv')}</a> · <a href="{page}#method">{e('audit')}</a></p></section>
<section id="technology"><h2>{e('technology')}</h2>
<p>{e('scope')}</p><p>{e('intro')}</p>
{by_type}
<p><a href="{SITE+ROUTE+TABLE}">{e('csv')}</a> · <a href="{escape(TABLE_URL)}">{e('official')}</a></p></section>
<section id="countries"><h2>{e('threshold')}</h2>
<p>{result}</p><p>{half}</p>
{by_place}
<p><a href="{here+START}">{e('sizes')}</a></p></section>
<section id="buyer"><h2>{e('story')}</h2>
<p>{e('case')}</p><p><a href="{here}tools/ai-pilot-checklist/">{e('test')}</a></p></section>
<section id="method"><h2>{e('audit')}</h2>
<p>{rounded}</p><p>{e('method')}</p>
<p><a href="{SITE+ROUTE+KIT}" download>{e('download')}</a> · <a href="{escape(SOURCE)}">{e('source')}</a> · <a href="{SCOPE}">{e('about')}</a></p></section>
<section id="cite"><h2>{e('sources')}</h2>
<p>{e('cite')}</p><p><a href="{SITE+ROUTE}samadi-ai-use-{lang}.ris" dir="ltr">RIS</a> · <a href="{escape(TABLE_URL)}">{e('official')}</a></p></section>
</div>
</div>
""" + mark + tail


def sources(root):
    with ZipFile(root / STUDY / 'reproduce.zip') as archive:
        return gzip.decompress(archive.read('raw/isoc_e_aits.json.gz'))


def outputs(root):
    config = json.loads((root / 'locales/technology-use.json').read_text(encoding='utf-8'))
    raw = sources(root)
    values = extract(raw)
    crossing, outcomes = compare(values)
    require(crossing['GE3'] == 'BE CZ DK FI HU LV NL RO SE SK'.split(), 'Review country names')
    require(outcomes == dict(reversed=134, same=213, tied=4, clear=109), 'Review pair comparison')
    require(values[EU, 'GE3'] == (152, 468) and values['RO', 'GE3'] == (74, 613)
            and values['DE', 'GE3'] == (160, 433), 'Review opening figures')
    dataset = json.loads(raw)
    i = 0
    for name, width, value in zip(dataset['id'], dataset['size'],
                                  ('A', 'GE10', 'C10-T951_X_L', 'ANY', 'PC_ENT', 'RO', '2026'), strict=True):
        i = i * width + dataset['dimension'][name]['category']['index'][value]
    require(dataset['value'][str(i)] == 12 and not dataset['status'].get(str(i)), 'Review Romanian coverage')
    results = values, crossing, outcomes, 120
    out = {ROUTE + TABLE: table(values), ROUTE + PAIRS: country_pairs(values)}
    package = {TABLE: out[ROUTE + TABLE], PAIRS: out[ROUTE + PAIRS], 'isoc_e_aits.json': raw,
               'technology_use.py': (root / 'scripts/technology_use.py').read_bytes(),
               'README.md': (root / 'scripts/technology-use/guide.md').read_bytes()}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, results, lang).encode()
        title = config['languages'][lang]['title']
        text = f"""TY  - DATA
AU  - Samadi, Ahmadreza
PY  - 2026
DA  - 2026/12/29
TI  - {title}
LA  - {lang}
UR  - {SITE + prefix + ROUTE}
N1  - Derived comparison of 2026 Eurostat isoc_e_aits estimates, not an official ranking.
ER  -
"""
        name = f'samadi-ai-use-{lang}.ris'
        out[ROUTE + name] = package[name] = text.encode()
    memory = io.BytesIO()
    with ZipFile(memory, 'w') as archive:
        for name, blob in sorted(package.items()):
            entry = ZipInfo(name, (2026, 12, 29, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, blob)
    out[ROUTE + KIT] = memory.getvalue()
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, blob in outputs(ROOT).items():
        target = ROOT / name
        if args.write:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(blob)
        elif not target.is_file() or target.read_bytes() != blob:
            raise SystemExit('Rebuild after reviewing ' + name)
    print('Checked 28 geographies, the three guides, 280 comparisons and 351 country pairs.')
