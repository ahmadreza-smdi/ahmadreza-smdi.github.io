"""Build the stock allocation exercise, CSV and offline files."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from seo_document import Document, SITE
import stock_orders as stock

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-inventory-check/'
START = 'tools/ai-pilot-checklist/'
TOPIC = 'topics/business-systems-dubai.html'
KIT = 'Samadi-Two-Orders-1.0.zip'
TABLE = 'ledger.csv'


def require(valid, msg):
    if not valid:
        raise ValueError(msg)


def render(root, config, ledger, lang):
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
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[here + TOPIC, SITE + ROUTE + TABLE],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    attrs = ' '.join('data-' + k + '="' + escape(d[k]) + '"' for k in
                     ('pair', 'yes', 'no', 'deficit', 'safe', 'left', 'equal', 'switched'))

    def select(key, name, values, start):
        items = []
        for n in values:
            selected = ' selected' if n == start else ''
            items.append(f'<option value="{n}"{selected}>{num(n)}</option>')
        return f'<label for="{key}">{e(name)}</label><select id="{key}" autocomplete="off">{"".join(items)}</select>'

    lines = []
    for a in (5, 10, 15):
        for b in (5, 10, 15):
            levels = [r['free'] for r in ledger if r['first_units'] == a and r['second_units'] == b
                      and r['snapshot_shortfall']]
            require(levels == list(range(max(a, b), a+b)), 'Review the stock boundaries')
            line = e('row').format(a=num(a), b=num(b), lo=num(levels[0]), hi=num(levels[-1]))
            intervals = []
            for r in ledger:
                if r['first_units'] != a or r['second_units'] != b:
                    continue
                state = (r['first'], r['second'], bool(r['snapshot_shortfall']))
                if intervals and intervals[-1][2] == state:
                    intervals[-1][1] = r['free']
                else:
                    intervals.append([r['free'], r['free'], state])
            outcomes = []
            for low, high, (first, second, risk) in intervals:
                outcome = e('pair').format(first=e('yes' if first else 'no'),
                                           second=e('yes' if second else 'no'))
                stock_range = e('range').format(low=num(low), high=num(high))
                note = ' · ' + e('warning') if risk else ''
                outcomes.append(f'<li>{stock_range} · {outcome}{note}</li>')
            opened = ' open' if (a, b) == (10, 5) else ''
            details = f'<summary><strong>{line}</strong></summary><ul>{"".join(outcomes)}</ul>'
            lines.append(f'<details id="orders-{a}-{b}"{opened}>{details}</details>')

    content = f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('answer')}</p><p>{e('scope')}</p>
<p class="note">{byline}</p>
<p><a href="#rule">{e('decision')}</a> · <a href="#levels">{e('grid')}</a> · <a href="#files">{e('files')}</a></p>
</div>
<div class="pair" id="stock-demo" data-digits="{digits}" {attrs} hidden>
<section class="sheet"><h2>{e('demo')}</h2>
<p>{e('tryout')}</p>
{select('available', 'available', range(31), 12)}
{select('order-a', 'a', (5, 10, 15), 10)}
{select('order-b', 'b', (5, 10, 15), 5)}
</section>
<section class="summary" aria-live="polite" aria-atomic="true">
<h2>{e('results')}</h2>
<p>{e('read')}<br><strong id="together"></strong><br><span id="deficit"></span></p>
<p>{e('ordered')}<br><strong id="sequential"></strong><br><span id="remainder"></span></p>
<p>{e('reverse')}<br><strong id="opposite"></strong><br><span id="priority"></span></p>
<p class="hint">{e('case')} · <bdi dir="ltr" id="reference"></bdi></p>
</section>
</div>
<div class="explain">
<section id="rule"><h2>{e('decision')}</h2>
<p>{e('reply')}</p><p>{e('rule')}</p>
<p><a href="{here + TOPIC}">{e('guide')}</a></p></section>
<section id="levels"><h2>{e('why')}</h2>
<p>{e('interval')}</p>
<h2>{e('grid')}</h2><p>{e('gridintro')}</p>
<p>{e('lookup')}</p>\n{''.join(lines)}<p>{e('proof')}</p></section>
<section id="score"><h2>{e('score')}</h2>
<p>{e('grade')}</p><p>{e('method')}</p><p>{e('limit')}</p>
<p><a href="{here + START}">{e('pilot')}</a></p></section>
<section id="files"><h2>{e('files')}</h2>
<p>{e('instructions')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('package')}</a> · <a href="{SITE + ROUTE + TABLE}">{e('csv')}</a></p>
</section>
</div>
</div>
"""
    example = f"""<div class="pair">
<section class="sheet"><h2>{e('prompt')}</h2><p>{e('draft')}</p>
<p><a href="#orders-10-5">{e('why')}</a></p></section>
<section class="summary"><h2>{e('demo')}</h2><p>{e('tryout')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('trylink')}</a></p></section>
</div>
"""
    start = content.index('<div class="pair" id="stock-demo"')
    stop = content.index('<div class="explain">', start)
    article = content[:start] + example + content[stop:]
    # Keep the offline copy local. Expand the three overview links on the web.
    # A full URL on the short example link makes Readability drop that section.
    for fragment in ('rule', 'levels', 'files'):
        article = article.replace(f'href="#{fragment}"', f'href="{here + ROUTE}#{fragment}"')
    online = pre + script + graph + end + extra + article + mark + tail
    return online.encode(), content.replace(byline, escape(author) + ' · ' + e('credit'))


def offline(root, content, lang, label, javascript):
    css = (root / 'tools/ai-support-retest/screen.css').read_text(encoding='utf-8')
    css = re.sub(r'^@font-face.*\n', '', css, flags=re.M)
    require('url(' not in css and '</script' not in javascript, 'Keep the offline reader self-contained')

    def pin(s):
        return "'sha256-" + b64encode(sha256(s.encode()).digest()).decode() + "'"

    policy = "default-src 'none'; script-src " + pin(javascript) + "; style-src " + pin(css) + "; base-uri 'none'; form-action 'none'"
    direction = 'ltr' if lang == 'en' else 'rtl'
    return f"""<!doctype html>
<html lang="{lang}" dir="{direction}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<title>{escape(label)} | Ahmadreza Samadi</title><style>{css}</style></head>
<body><main id="main"><div class="wrap">{content}</main><script>{javascript}</script></body></html>
""".encode()


def outputs(root):
    cfg = json.loads((root / 'locales/inventory-check.json').read_text(encoding='utf-8'))
    ledger = stock.ledgers()
    package = stock.files()
    require(len(ledger) == 279, 'Review case coverage')
    for key, counts in [('ordered', (279, 0, 0)), ('snapshot', (209, 70, 0)), ('reversed', (209, 0, 70))]:
        outcome, _ = stock.grade(package[key + '.csv'])
        require(tuple(outcome.values()) == (279, *counts), 'Check order decisions')
    for name in ['stock_orders.py', 'test_stock_orders.py', 'inventory/README.md']:
        package[Path(name).name] = (root / 'scripts' / name).read_bytes()
    js = (root / 'scripts/inventory/orders.js').read_text(encoding='utf-8')
    out = {ROUTE + TABLE: package[TABLE]}
    for lang, prefix in LANG.items():
        page, content = render(root, cfg, ledger, lang)
        out[prefix + ROUTE + 'index.html'] = page
        package['Orders-' + lang + '.html'] = offline(root, content, lang, cfg['languages'][lang]['off'], js)
    package['SHA256SUMS.txt'] = ''.join(sha256(v).hexdigest()+'  '+n+'\n'
                                       for n, v in sorted(package.items())).encode()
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
    print('Checked 279 order pairs, three languages and offline files.')
