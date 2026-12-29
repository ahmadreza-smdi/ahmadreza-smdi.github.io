"""Generate the three AI charge comparisons and the offline calculator."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import duplicate_charges as analysis
from duplicate_charges import require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-duplicate-charges/'
START = 'tools/ai-document-sample/'
KIT = 'Samadi-Duplicate-Charges-1.0.zip'
TRIAL = 'studies/ai-retry-cost/'
TABLE = 'checks.csv'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/otel-v1.0.0/otel/'
RULE = 'https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md#how-to-aggregate-token-usage'
RELEASE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/otel-v1.0.0'
GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def render(root, config, results, lang):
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
                dateModified=config['modified'], citation=[guide, RULE, here + TRIAL + '#review'],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    def block(k, a):
        return (f'<section class="sheet"><h2>{e(k)}</h2>'
                f'<p>{e("a")} · <strong>{values[a]}</strong> {e("per")}</p>'
                f'<p>{e("b")} · <strong>{values["b_unit"]}</strong> {e("per")}</p></section>')

    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('answer')}</p>
<p class="note">{byline}</p>
<p><a href="{here+ROUTE}#calculator">{e('calc')}</a> · <a href="{SITE + ROUTE + TABLE}">{e('csv')}</a></p>
</div>
<div class="pair">
{block('left', 'before')}
{block('right', 'after')}
</div>
<div class="explain">
<section id="record"><h2>{e('record')}</h2>
<p>{e('story')}</p><p>{e('calls')}</p>
<p>{e('scope')}</p>
<p><a href="{guide}">{e('origin')}</a> · <a href="{RULE}">{e('rule')}</a></p></section>
<section id="checks"><h2>{e('checks')}</h2>
<p>{e('gap')}</p><p>{e('test')}</p>
<details><summary>{e('proof')}</summary><p>{e('numbers')}</p></details>
<p>{e('result')} <a href="{SITE + ROUTE + TABLE}">{e('csv')}</a></p></section>
<section id="calculator"><h2>{e('calc')}</h2>
<p>{e('tryit')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('download')}</a></p>
<p>{e('run')}</p></section>
<section id="method"><h2>{e('how')}</h2>
<p>{e('method')}</p><p>{e('limit')}</p><p>{e('note')}</p>
<p><a href="{here}tools/ai-api-cost-calculator/">{e('usage')}</a></p>
<p><a href="{RELEASE}">{e('src')}</a> · <a href="{here + TRIAL}#review">{e('transfer')}</a></p></section>
</div>
</div>
""" + mark + tail


def reader(folder, config, results):
    def fingerprint(text):
        return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode() + "'"

    amounts = list(results['charges'].values())
    require(len(amounts) == 5, 'Check example length')
    urls = {l: SITE + p + ROUTE + '#method' for l, p in LANG.items()}
    text = json.dumps(dict(words=config['reader'], urls=urls, amounts=amounts, reported=results['reported'],
                           fixed=results['fixed'], accepted=results['accepted']),
                      ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    css = (folder / 'check.css').read_text(encoding='utf-8')
    js = (folder / 'check.js').read_text(encoding='utf-8')

    def word(k):
        return f'<span data-t="{k}">{escape(config["reader"]["en"][k])}</span>'

    def choices(*keys):
        return ''.join(f'<button type="button" id="{k}">{word(k)}</button>' for k in keys)

    def inputs(k, values):
        body = ''
        for key, value in zip(['total', 'tasks', 'confirmed', 'pending'], values, strict=True):
            body += (f'<label>{word(key)}<input type="text" inputmode="decimal" dir="ltr" '
                     f'autocomplete="off" id="{k+key}" value="{value}"></label>')
        return f'<fieldset><legend>{k}</legend>{body}</fieldset>'

    def panel(k):
        return (f'<section class="row"><h3>{k}</h3><strong dir="ltr" id="{k}unit"></strong>'
                f'<p>{word("amount")} <bdi dir="ltr" id="{k}batch"></bdi></p>'
                f'<p>{word("accepted")} <bdi dir="ltr" id="{k}done"></bdi></p></section>')

    entries = ''
    for i, (name, value) in enumerate(results['charges'].items()):
        result_id, status = name.split('-')
        cost = '$' + analysis.cash(value)
        entries += (f'<label><input id="line{i}" type="checkbox" autocomplete="off">'
                    f'<span><bdi dir="ltr">{escape(result_id)}</bdi> · {word(status)}</span>'
                    f'<bdi dir="ltr">{cost}</bdi></label>')
    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Ahmadreza Samadi"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {fingerprint(js)} {fingerprint(text)}; style-src {fingerprint(css)}; base-uri 'none'; form-action 'none'">
<title>Which AI plan is cheaper? | Ahmadreza Samadi</title><style>{css}</style></head>
<body><main><header><b lang="en">Ahmadreza Samadi</b>
<select id="lang" aria-label="Language · زبان · اللغة">
<option value="en" lang="en">English</option><option value="fa" lang="fa">فارسی</option>
<option value="ar" lang="ar">العربية</option></select></header>
<h1>{word('title')}</h1><p class="intro">{word('intro')}</p>
<noscript>Read checks.csv for all 32 cases. برای بررسی ۳۲ حالت فایل checks.csv را باز کنید. افتح checks.csv لمراجعة الحالات الـ٣٢.</noscript>
<div hidden id="app">
<nav>{choices('demo','custom')}</nav>
<div class="grid"><div class="card"><section id="demoPanel">
<h2>{word('pick')}</h2><p>{word('note')}</p>
{entries}
<div class="actions">{choices('remove','one','two','all')}</div>
</section>
<section hidden id="customPanel">
<h2>{word('fields')}</h2><p>{word('currency')}</p>
{inputs('A', [analysis.cash(results['reported']), results['accepted'], '0', analysis.cash(results['possible'])])}
{inputs('B', [analysis.cash(results['fixed']), results['accepted'], '0', '0'])}
<div class="actions"><button id="compare" type="button">{word('calc')}</button>{choices('reset')}</div></section>
</div>
<div aria-live="polite" aria-atomic="true">
<p id="message"></p><section id="result" class="result" hidden><h2 id="answer"></h2>
<p>{word('bounds')} <span id="currency">· {word('kind')}</span></p>
{panel('A')}{panel('B')}
<div id="summary"><p>{word('count')} <bdi dir="ltr" id="paid"></bdi></p>
<p>{word('left')} <bdi dir="ltr" id="left"></bdi></p></div><small>{word('exact')}</small></section></div></div></div>
<footer><p>{word('how')}</p><a id="source" href="{urls['en']}">{word('source')}</a></footer>
</main><script type="application/json" id="data">{text}</script><script>{js}</script></body></html>
"""


def outputs(root):
    folder = root / 'scripts/duplicate-charges'
    data = folder / 'data'
    config = json.loads((root / 'locales/duplicate-charges.json').read_text(encoding='utf-8'))
    results, table = analysis.outputs(data)
    nums = dict(results, gap=results['gap'] // 10000)
    for code, key in [('before', 'reported'), ('after', 'clean'), ('b_unit', 'fixed')]:
        unit, remainder = divmod(results[key], 10000 * results['accepted'])
        require(remainder == 0, 'Check cents per result')
        nums[code] = unit
    out = {ROUTE + TABLE: table}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, nums, lang).encode()
    package = {'Compare.html': reader(folder, config, results).encode(), TABLE: table,
               'compare.py': (root / 'scripts/duplicate_charges.py').read_bytes(),
               'LICENSE': (folder / 'LICENSE').read_bytes(), 'README.md': (folder / 'guide.md').read_bytes()}
    package.update({'data/' + name: (data / name).read_bytes() for name in analysis.FILES})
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
    print('Checked 32 cost comparisons, three pages and the offline calculator.')
