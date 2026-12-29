"""Generate the three AI review capacity calculators and their offline editions."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import review_capacity as analysis
from review_capacity import require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-review-capacity/'
START = 'tools/ai-document-sample/'
KIT = 'Samadi-Review-Capacity-1.0.zip'
TRIAL = 'studies/ai-time-savings/'
TABLE = 'capacity.csv'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/'
RIS = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/citation.ris'
RELEASE = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0'
GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def render(root, config, results, lang, series, js, css, offline=False):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    values = {k: num(v) for k, v in results.items() if isinstance(v, int)}
    e = lambda k: escape(d[k].format(**values), quote=False)
    guide = SOURCE + GUIDES[lang]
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
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, RELEASE, here + TRIAL + '#review-time'],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    def numeric(key, value, lo, hi):
        return (f'<input type="text" inputmode="numeric" id="{key}" value="{num(value)}" '
                f'data-min="{lo}" data-max="{hi}" aria-describedby="range" autocomplete="off">')

    choices, loads, inputs = '', '', ''
    for i, (name, counts) in enumerate(series.items()):
        choices += (f'<option value="{i}" data-counts="{",".join(map(str, counts))}" '
                    f'lang="en" dir="ltr">{escape(name)}</option>')
    for i, v in enumerate(next(iter(series.values()))):
        key = 'volume' + str(i + 1)
        title = e('window') + ' ' + num(i + 1)
        inputs += (f'<div><label for="{key}">{title}</label>'
                   f'{numeric(key, v, 0, 9999)}</div>')
        loads += (f'<div id="load{i}" class="metric"><span>{title}</span>'
                  f'<b><bdi dir="ltr"></bdi></b><meter aria-label="{title}" min="0" max="1" value="0" '
                  f'aria-hidden="true"></meter><small></small></div>')
    fields = ''.join(f'<label for="{key}">{e(key)}</label>{numeric(key, *spec)}'
                     for key, spec in [('seconds', (60, 1, 3600)), ('minutes', (180, 0, 1440)),
                                       ('rate', (30, 0, 10000))])
    entries = ''.join(f'<div><dt>{e(key)}</dt><dd id="{key}"></dd></div>'
                      for key in ('total', 'peak', 'spare', 'extra', 'pooled', 'cost'))
    widget = f"""<div class="pair" id="capacity" hidden data-digits="{digits}" data-left="{e('left')}" data-excess="{e('excess')}" data-exact="{e('exact')}">
<section class="sheet"><h2>{e('setup')}</h2>
<p>{e('when')}</p>
<label for="model">{e('model')}</label>
<select id="model" autocomplete="off">{choices}<option value="custom">{e('custom')}</option></select>
<h3 id="counts">{e('requests')}</h3>
<div role="group" aria-labelledby="counts" class="windows">{inputs}</div>
{fields}
<small id="range" class="range note">{e('limits')}</small>
<button id="reset" type="button">{e('reset')}</button>
<p class="note">{e('privacy')}</p></section>
<section class="summary"><h2>{e('result')}</h2>
<div role="status" aria-live="polite" aria-atomic="true">
<p hidden id="error">{e('error')}<span id="error-field"></span></p>
<div id="calculation"><div class="ratio"><b id="over"></b><span>{e('of')}</span></div>
<p class="hint">{e('units')}</p>
{loads}
<dl>{entries}</dl></div></div></section>
</div>"""
    explanation = f"""<div class="explain">
<section id="example"><h2>{e('why')}</h2>
<p>{e('example')}</p><p>{e('gap')}</p><p>{e('test')}</p>
<p><a href="{SITE + ROUTE + TABLE}">{e('data')}</a> · <a href="{guide}">{e('details')}</a></p></section>
<section id="method"><h2>{e('how')}</h2>
<p>{e('formula')}</p><p>{e('money')}</p>
<p>{e('scope')}</p><p>{e('limitNote')}</p>
<p><a href="{here + TRIAL}#review-time">{e('linkback')}</a> · <a href="{RELEASE}">{e('overview')}</a></p></section>
<section id="source"><h2>{e('source')}</h2>
<p><a href="{SITE + ROUTE + KIT}" download>{e('kit')}</a> · <a href="{RIS}">{e('creditLink')}</a></p></section>
</div>"""
    intro = f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('answer')}</p>
<p class="note">{byline}</p>
</div>"""
    fallback = f'<noscript><p>{e("noscript")}</p></noscript>'
    if offline:
        def fingerprint(code):
            return "'sha256-" + b64encode(sha256(code.encode()).digest()).decode() + "'"
        intro = intro.replace(byline, escape(author))
        explanation = re.sub(r'<p><a .*?</p>', '', explanation)
        policy = ("default-src 'none'; script-src " + fingerprint(js) + '; style-src ' +
                  fingerprint(css) + "; base-uri 'none'; form-action 'none'")
        direction = 'ltr' if lang == 'en' else 'rtl'
        return f"""<!doctype html>
<html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="author" content="{escape(author)}"><title>{e('title')} | {escape(author)}</title><style>{css}</style></head>
<body><main id="main"><div class="wrap">{intro}{fallback}{widget}{explanation.split('<section id="source">')[0]}
<p><a href="{here + ROUTE}">{e('overview')}</a></p></div></div></main><script>{js}</script></body></html>
"""
    pre = pre.replace("script-src 'none'", "script-src 'self'")
    js_path = ('../../../' if prefix else '../../') + ROUTE + 'capacity.js'
    js_hash = sha256(js.encode()).hexdigest()[:12]
    assets = (f'<link rel="stylesheet" href="/{ROUTE}capacity.css">\n'
              f'<script defer src="{js_path}?v={js_hash}"></script>\n')
    return (pre + assets + script + graph + end + extra + intro + '\n' + fallback + '\n' + widget +
            '\n' + explanation + '\n</div>\n' + mark + tail)


def outputs(root):
    folder = root / 'scripts/review-capacity'
    config = json.loads((root / 'locales/review-capacity.json').read_text(encoding='utf-8'))
    raw = root / 'scripts/fixtures/order-review-summary.csv'
    series, table = analysis.analyse(raw)
    a, b, c, d = next(iter(series.values()))
    measured = analysis.capacity([a, b, c, d])
    values = dict(a=a, b=b, c=c, d=d, total=measured['total']//60, over=measured['over'],
                  extra=measured['extra']//60, unused=measured['spare']//60,
                  limit=180, budget=4*180, two=b-180, three=c-180, net=measured['balance']//60,
                  near=b-1, peak=b, runs=16*114, size=114)
    require((a, b, c, d) == (175, 185, 181, 176), 'Check the translated example')
    js = (folder / 'capacity.js').read_text(encoding='utf-8')
    skin = (folder / 'capacity.css').read_text(encoding='utf-8')
    shared = (root / 'tools/ai-support-retest/screen.css').read_text(encoding='utf-8')
    css = '\n'.join(line for line in shared.splitlines() if not line.startswith('@font-face')) + '\n' + skin
    out = {ROUTE + TABLE: table, ROUTE + 'capacity.js': js.encode(), ROUTE + 'capacity.css': skin.encode()}
    package = {'capacity.py': (root / 'scripts/review_capacity.py').read_bytes(),
               'summary.csv': raw.read_bytes(), TABLE: table,
               'README.md': (folder / 'guide.md').read_bytes()}
    for lang, prefix in LANG.items():
        inputs = root, config, values, lang, series, js, css
        out[prefix + ROUTE + 'index.html'] = render(*inputs).encode()
        package['Review-' + lang + '.html'] = render(*inputs, offline=True).encode()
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
    print('Checked 16 trial counts, three review capacity pages and offline calculators.')
