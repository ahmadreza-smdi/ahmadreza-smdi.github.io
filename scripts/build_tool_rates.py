"""Generate the three AI tool error rate calculators and their offline editions."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import tool_rates as analysis
from tool_rates import require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-tool-error-rate/'
START = 'tools/ai-document-sample/'
KIT = 'Samadi-Tool-Rates-1.0.zip'
TRIAL = 'studies/ai-time-savings/'
TABLE = 'rates.csv'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/tool-errors-v1.0.0/tool-errors/'
RIS = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors.ris'
RELEASE = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0'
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
    require(mark and pre.endswith('<div class="wrap">\n'), 'Calculator template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Calculator title and author')
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Calculator canonical')
    pre = pre.replace(escape(tool['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), e('title') + ' | ' + escape(author))
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, RELEASE, here + TRIAL + '#tool-errors'],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    point, sign = ('.', '%') if lang == 'en' else ('٫', '٪')
    messages = ' '.join(f'data-{key}="{escape(d[key])}"' for key in
                        ('invalid', 'too-many', 'too-few', 'impossible', 'missing'))
    choices = ''.join(f'<option value="{k}" data-counts="{",".join(map(str,v[:4]))}">{e(k)}</option>'
                      for k,v in series.items())
    fields = ''.join(f'<label id="label-{k}" for="{k}">{e(k)}</label>'
                     f'<input id="{k}" value="{num(v)}" type="text" inputmode="numeric" '
                     'aria-describedby="limits message" autocomplete="off">'
                     for k,v in zip(('calls','errors','active','affected'), series['all']))
    rates = ''.join(f'<div class="metric"><span>{e(k)}</span><b dir="ltr" id="{k}"></b>'
                    f'<meter min="0" max="1" value="0" aria-hidden="true" aria-label="{e(k)}" id="{k}Bar"></meter>'
                    f'<small><bdi dir="ltr" id="{k}Count"></bdi></small></div>'
                    for k in ('perCall', 'perRun'))
    widget = f"""<div class="pair" id="rates" hidden data-digits="{digits}" data-point="{point}" data-sign="{sign}" {messages}>
<section class="sheet"><h2>{e('setup')}</h2>
<label for="preset">{e('choose')}</label>
<select id="preset" autocomplete="off">{choices}<option value="custom">{e('custom')}</option></select>
{fields}
<small id="limits" class="note">{e('limits')}</small>
<button type="button" id="reset">{e('reset')}</button>
<p class="note">{e('privacy')}</p></section>
<section class="summary"><h2>{e('result')}</h2>
<div role="status" aria-live="polite" aria-atomic="true">
<p id="message" hidden></p>
<div id="result">{rates}
<dl><div><dt>{e('extra')}</dt><dd id="extra"></dd></div>
<div><dt>{e('review')}</dt><dd id="review"></dd></div></dl></div></div>
<p class="hint">{e('advice')}</p></section></div>"""

    def cell(n, total):
        rate = num(analysis.percent(n, total)).replace('.', point)
        return (f'<td><bdi dir="ltr">{num(n)} / {num(total)}</bdi> '
                f'<strong><bdi dir="ltr">({rate}{sign})</bdi></strong></td>')

    rows = ''
    for key in (*analysis.KINDS[1:], 'all'):
        calls, errors, active, flagged, _ = series[key]
        rows += (f'<tr><th scope="row">{e(key)}</th>'
                 f'{cell(errors, calls)}{cell(flagged, active)}</tr>\n')
    explanation = f"""<div class="explain">
<section id="example"><h2 id="examples">{e('why')}</h2>
<p>{e('note')}</p>
<table data-markdown-table aria-labelledby="examples">
<thead><tr><th scope="col">{e('colA')}</th><th scope="col">{e('colB')}</th><th scope="col">{e('colC')}</th></tr></thead>
<tbody>{rows}</tbody></table>
<p>{e('sample')}</p>
<p><a href="{SITE + ROUTE + TABLE}">{e('data')}</a> · <a href="{guide}">{e('guide')}</a></p></section>
<section id="method"><h2>{e('how')}</h2>
<p>{e('formula')}</p><p>{e('scope')}</p>
<p><a href="{here + TRIAL}#tool-errors">{e('budget')}</a> · <a href="{RELEASE}">{e('overview')}</a></p></section>
<section id="source"><h2>{e('source')}</h2>
<p><a href="{SITE + ROUTE + KIT}" download>{e('kit')}</a> · <a href="{RIS}">{e('cite')}</a></p></section>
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
<p><a href="{here + ROUTE}">{e('title')}</a></p></div></div></main><script>{js}</script></body></html>
"""
    pre = pre.replace("script-src 'none'", "script-src 'self'")
    js_path = ('../../../' if prefix else '../../') + ROUTE + 'rates.js'
    js_hash = sha256(js.encode()).hexdigest()[:12]
    assets = (f'<link rel="stylesheet" href="/{ROUTE}rates.css">\n'
              f'<script defer src="{js_path}?v={js_hash}"></script>\n')
    return (pre + assets + script + graph + end + extra + intro + '\n' + fallback + '\n' + widget +
            '\n' + explanation + '\n</div>\n' + mark + tail)


def outputs(root):
    folder = root / 'scripts/tool-rates'
    config = json.loads((root / 'locales/tool-rates.json').read_text(encoding='utf-8'))
    raw = root / 'scripts/fixtures/order-tool-runs.csv'
    series, table = analysis.analyse(raw)
    values = {}
    js = (folder / 'rates.js').read_text(encoding='utf-8')
    skin = (folder / 'rates.css').read_text(encoding='utf-8')
    shared = (root / 'tools/ai-support-retest/screen.css').read_text(encoding='utf-8')
    css = '\n'.join(line for line in shared.splitlines() if not line.startswith('@font-face')) + '\n' + skin
    out = {ROUTE + TABLE: table, ROUTE + 'rates.js': js.encode(), ROUTE + 'rates.css': skin.encode()}
    package = {'tool_rates.py': (root / 'scripts/tool_rates.py').read_bytes(),
               'runs.csv': raw.read_bytes(), TABLE: table,
               'Sierra-LICENSE.txt': (folder / 'Sierra-LICENSE.txt').read_bytes(),
               'README.md': (folder / 'guide.md').read_bytes()}
    for lang, prefix in LANG.items():
        inputs = root, config, values, lang, series, js, css
        out[prefix + ROUTE + 'index.html'] = render(*inputs).encode()
        package['Rates-' + lang + '.html'] = render(*inputs, offline=True).encode()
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
    print('Checked six actions, overall rates, three calculator pages and offline calculators.')
