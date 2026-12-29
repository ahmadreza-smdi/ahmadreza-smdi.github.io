"""Build the three EU AI use comparisons, table and offline reader from Eurostat data."""
import argparse
from base64 import b64encode
import gzip
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from firm_size import EU, LABELS, SOURCE, TABLE, YEARS, compare, csv_bytes, extract, require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-use-by-firm-size/'
START = 'tools/ai-pilot-checklist/'
KIT = 'Samadi-AI-by-Size-1.0.zip'
STUDY = 'studies/business-ai-adoption/'
PRIOR = 'studies/ai-adoption-gap/'
BY_COUNTRY = '&freq=A&nace_r2_1=C10-T951_X_L&ai_tech=ANY&unit=PC_ENT&sinceTimePeriod=2024&untilTimePeriod=2026&geo='


def combined_rates(raw, results):
    """Read the published 10–249 estimate. Never average small and medium rates."""
    from decimal import Decimal
    from firm_size import DIGEST

    require(sha256(raw).hexdigest() == DIGEST, 'Check the source used for the peer comparison')
    data = json.loads(raw, parse_float=Decimal)
    keys = ['freq', 'sizeclas', 'nace_r2_1', 'ai_tech', 'unit', 'geo', 'time']
    require(data['id'] == keys, 'Review peer dimensions')
    rates = {}
    for row in results:
        geo = row['geo']
        index = 0
        coord = ['A', '10-249', 'C10-T951_X_L', 'ANY', 'PC_ENT', geo, '2026']
        for dim, width, value in zip(keys, data['size'], coord, strict=True):
            index = index * width + data['dimension'][dim]['category']['index'][value]
        n = data['value'].get(str(index))
        require(n is not None and not data['status'].get(str(index)), 'Check combined survey rate')
        require(0 <= n <= 100 and n * 10 == int(n * 10), 'Check combined percentage')
        rates[geo] = int(n * 10)

    peers = {r['geo']: r['medium_2026_pct'] for r in results if r['geo'] != EU
             and r['medium_2026_pct'] is not None and not r['medium_2026_flag']}
    require(len(rates) == 28 and len(peers) == 26 and 'NL' in peers and 'PT' not in peers,
            'Check the single-year sample separately from the change panel')
    crossed = [g for g, v in peers.items() if rates[g] < 500 < v]
    require(set(crossed) == {'AT', 'BE', 'LU', 'SE', 'SI'}, 'Check majority changes')
    return rates, peers, crossed


def render(root, config, results, lang, peer_data):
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
    base = SITE + ('' if lang == 'ar' else prefix)
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['modified'], citation=[SOURCE, base + PRIOR],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    def point(v):
        return num(f'{v / 10:.1f}').replace('.', '.' if lang == 'en' else '٫')

    def fraction(v):
        return e('missing') if v is None else point(v) + ('%' if lang == 'en' else '٪')

    rates, peers, crossed = peer_data
    peer = lambda key: escape(config['peers'][lang][key], quote=False)
    sample = peer('example').format(medium=fraction(peers['BE']), combined=fraction(rates['BE']))
    places = [escape(d['places'][code]) for code in crossed]
    sep, last = {'en': (', ', ' and '), 'fa': ('، ', ' و '), 'ar': (' و', ' و')}[lang]
    change = peer('result').format(count=num(len(crossed)), total=num(len(peers)),
                                    places=sep.join(places[:-1]) + last + places[-1])
    project = 'https://github.com/ahmadreza-smdi/ai-adoption-gap/'
    version = 'firm-size-v1.0.0'
    downloads = project + 'releases/download/' + version + '/'
    guide = project + 'blob/' + version + '/size/README' + ('' if lang == 'en' else '.' + lang) + '.md'

    def tally(year, style):
        items = []
        for label in LABELS:
            n = sum(r['panel'] == 'included' and r[f'largest_gain_{year}'] == label for r in results)
            items.append(f'<p>{e(label)} · <strong>{num(n)}</strong></p>')
        return f'<section class="{style}"><h2>{num(year-1)}–{num(year)}</h2>{"".join(items)}</section>'

    def card(r):
        name = escape(d['places'][r['geo']])
        body = []
        for k in LABELS:
            shares = ' · '.join(f'{num(y)} ({fraction(r[f"{k}_{y}_pct"])})' for y in YEARS)
            body.append(f'<li><strong>{e(k)}</strong><br>{shares}</li>')
        leader = r['largest_gain_2026']
        if r['panel'] == 'included':
            gain = point(r[leader + '_gain_2026_pp'])
            line = e('fast').format(group=e(leader + 'Firms'), gain=gain, lead=point(r['lead_2026_pp']))
            if r['lead_2026_pp'] <= 10:
                line += ' · ' + e('closeNote')
        else:
            line = e(r['panel'])
        return f"""<section id="{anchor(r)}"><h2>{name}</h2>
<p>{line}</p>
<ul>{''.join(body)}</ul>
<p>{peer('row').format(share=fraction(rates[r['geo']]))}</p>
<p class="note"><a href="{escape(SOURCE + BY_COUNTRY + r['geo'])}">{name} · {e('source')}</a> · <a href="{here + ROUTE}#countries">{e('countriesLink')}</a></p></section>"""

    def anchor(r):
        return 'country-' + ('eu' if r['geo'] == EU else r['geo'].lower())

    def jump(r):
        return f'<a href="{here + ROUTE}#{anchor(r)}">{escape(d["places"][r["geo"]])}</a>'

    menu = ' · '.join(map(jump, results))
    cards = '\n'.join(map(card, results))
    files = '\n'.join(f'<p><a href="{SITE + folder + filename}.csv" dir="ltr">{filename}.csv</a> · {e(key)}</p>'
                      for key, filename, folder in [('groups', 'groups', STUDY), ('flags', 'flags', STUDY),
                      ('dictionary', 'dictionary', STUDY), ('waves', 'country-waves', STUDY),
                      ('outer', 'countries', PRIOR)])
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('answer')}</p><p>{e('scope')}</p>
<p class="note">{byline}</p>
<p><a href="{here + ROUTE}#countries">{e('countries')}</a> · <a href="{here + ROUTE}#spain">{e('why')}</a> · <a href="{here + ROUTE}#peers">{peer('jump')}</a> · <a href="{here + ROUTE}#method">{e('method')}</a></p>
</div>
<h2>{e('tally')}</h2><p>{e('unit')}</p>
<div class="pair">
{tally(2025, 'sheet')}
{tally(2026, 'summary')}
</div>
<div class="explain">
<section id="sensitivity"><h2>{e('lead')}</h2>
<p>{e('close')}</p><p>{e('limit')}</p></section>
<section id="spain"><h2>{e('why')}</h2>
<p>{e('spain')}</p><p>{e('action')}</p>
<p><a href="{here + ROUTE}#country-es">{escape(d["places"]["ES"])}</a> · <a href="{here}tools/ai-pilot-checklist/">{e('pilot')}</a></p></section>
<section id="peers"><h2>{peer('title')}</h2>
<p>{sample}</p><p>{change}</p><p>{peer('limit')}</p>
<p><a href="{guide}">{peer('guide')}</a> · <a href="{downloads}Samadi-AI-Peers.html">{peer('reader')}</a> · <a href="{downloads}comparisons.csv">{peer('csv')}</a></p></section>
<section id="countries"><h2>{e('countries')}</h2>
<p>{e('navigation')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('download')}</a> · <a href="{SITE + ROUTE + TABLE}">{e('table')}</a></p>
<p>{menu}</p></section>
<section id="method"><h2>{e('method')}</h2>
<p>{e('how')}</p><p>{e('attribution')}</p>
<p><a href="{escape(SOURCE)}">{e('source')}</a> · <a href="https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm">{e('metadata')}</a> · <a href="{base + PRIOR}">{e('earlier')}</a></p></section>
{cards}
<section id="files"><h2>{e('files')}</h2>
{files}
<p><a href="{here}tools/business-ai-data/#adoption">{e('finder')}</a></p></section>
</div>
</div>
""" + mark + tail


def reader(root, bank, config):
    def fingerprint(text):
        return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode() + "'"

    folder = root / 'scripts/firm-size'
    css = (folder / 'reader.css').read_text(encoding='utf-8')
    js = (folder / 'reader.js').read_text(encoding='utf-8')
    text = json.dumps(dict(rows=bank, words=config['languages'], digits=config['digits']),
                      ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

    def word(key):
        return f'<span data-word="{key}">{escape(config["languages"]["en"][key])}</span>'

    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {fingerprint(js)}; style-src {fingerprint(css)}; base-uri 'none'; form-action 'none'">
<title>{escape(config['languages']['en']['title'])}</title><style>{css}</style></head>
<body><main><header><strong>{word('name')}</strong>
<select id="language" aria-label="Language · زبان · اللغة">
<option value="en" lang="en">English</option><option value="fa" lang="fa">فارسی</option><option value="ar" lang="ar">العربية</option></select></header>
<h1>{word('title')}</h1>
<noscript>Open ai-by-size.csv for the data. فایل داده‌ها را باز کنید. افتح ملف البيانات.</noscript>
<div hidden id="app">
<div class="options">
<label>{word('first')}<select id="left"></select></label>
<label>{word('second')}<select id="right"></select></label>
<label>{word('period')}<select id="period"></select></label></div>
<div id="result" aria-live="polite" aria-atomic="true"></div></div>
<p>{word('scope')}</p><p>{word('limit')}</p>
<footer>{word('credit')} · {word('attribution')}</footer></main>
<script type="application/json" id="data">{text}</script>
<script>{js}</script></body></html>
"""


def sources(root):
    with ZipFile(root / STUDY / 'reproduce.zip') as archive:
        return gzip.decompress(archive.read('raw/isoc_e_aits.json.gz'))


def outputs(root):
    config = json.loads((root / 'locales/firm-size.json').read_text(encoding='utf-8'))
    raw = sources(root)
    results = compare(extract(raw))
    table = csv_bytes(results)
    peer_data = combined_rates(raw, results)
    out = {ROUTE + TABLE: table}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, results, lang, peer_data).encode()
    package = {'Compare.html': reader(root, results, config).encode(), TABLE: table,
               'compare.py': (root / 'scripts/firm_size.py').read_bytes(),
               'isoc_e_aits.json': raw, 'README.md': (root / 'scripts/firm-size/guide.md').read_bytes()}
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
    print('Checked 28 geographies, three languages, the data table and offline comparison.')
