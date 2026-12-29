"""Build the three RAG retrieval comparisons and the offline checker."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import retrieval_depth as analysis
from retrieval_depth import require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/rag-hit-rate/'
START = 'tools/ai-document-sample/'
KIT = 'Samadi-Retrieval-Depth-1.0.zip'
TRIAL = 'studies/ai-document-conflicts/'
TABLE = 'depth.csv'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-v1.0.0/retrieval/'
GUIDES = {'en': 'README.md', 'fa': 'fa.md', 'ar': 'ar.md'}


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
    base = SITE + ('' if lang == 'ar' else prefix)
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, base + TRIAL],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    def block(k, side):
        def stat(label, measure):
            return (f'<p>{e(label)} · <strong>{values[measure + "_" + side]}</strong> '
                    f'{e("out")} {values["questions"]}</p>')

        return (f'<section class="sheet"><h2>{e(k)}</h2>'
                + stat('hit', 'hits') + stat('full', 'complete') + '</section>')

    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('answer')}</p>
<p class="note">{byline}</p>
</div>
<div class="pair">
{block('small', 'before')}
{block('large', 'after')}
</div>
<div class="explain">
<section id="compare"><h2>{e('change')}</h2>
<p>{e('cost')}</p><p>{e('action')}</p>
<p><a href="{SITE + ROUTE + TABLE}">{e('csv')}</a> · <a href="#calculator">{e('use')}</a></p></section>
<section id="deposit"><h2>{e('price')}</h2>
<p>{e('bill')}</p>
<p><a href="{here + START}#amounts">{e('amount')}</a></p></section>
<section id="calculator"><h2>{e('tryit')}</h2>
<p>{e('steps')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('download')}</a></p></section>
<section id="method"><h2>{e('what')}</h2>
<p>{e('scope')}</p><p>{e('tie')}</p><p>{e('limits')}</p>
<p><a href="{guide}">{e('original')}</a> · <a href="{SOURCE}bm25.trec">{e('rank')}</a> · <a href="{base + TRIAL}">{e('first')}</a></p></section>
</div>
</div>
""" + mark + tail


def reader(folder, data, config, keys, ranks):
    def fingerprint(text):
        return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode() + "'"

    def corpus(name, digest):
        raw = (data / name).read_bytes()
        require(sha256(raw).hexdigest() == digest, 'Check published ' + name)
        return {r['_id']: r for r in map(json.loads, raw.splitlines())}

    questions = corpus('queries.jsonl', '8c5861e5dcb0db78c24199ce928513f9f157b956106295c13bb9fba7a2fcf0af')
    docs = corpus('corpus.jsonl', '4bdb23bb129052750002d092a9fabf317fc1ba3ea6c4aa7f686345b07716f059')
    titles = {k: v['title'] for k, v in docs.items()}
    urls = {l: SITE + p + ROUTE + '#method' for l, p in LANG.items()}
    require(set(questions) == set(keys) and set(titles) == set().union(*keys.values()), 'Check IDs')
    order = analysis.runs(ranks)
    sample = [dict(id=q, question=questions[q]['text'], need=keys[q], rank=order[q][:max(analysis.DEPTHS)])
              for q in sorted(keys)]
    text = json.dumps(dict(sample=sample, labels=config['reader'], urls=urls, titles=titles),
                      ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    css = (folder / 'compare.css').read_text(encoding='utf-8')
    js = (folder / 'compare.js').read_text(encoding='utf-8')
    options = ''.join(f'<option value="{k}">{k}</option>' for k in analysis.DEPTHS)

    def word(k):
        return f'<span data-t="{k}">{escape(config["reader"]["en"][k])}</span>'

    def choices(k, label, default):
        opts = options.replace(f'value="{default}"', f'value="{default}" selected')
        return f'<label>{word(label)}<select id="{k}">{opts}</select></label>'

    def stats(*fields):
        return ''.join(f'<div>{word(k)}<strong id="{k}" dir="ltr"></strong></div>' for k in fields)

    groups = ''.join(f'<option value="{k}" data-t="{k}">{escape(config["reader"]["en"][k])}</option>'
                     for k in ('gain', 'all', 'improved', 'same'))
    fields = ''.join(f'<div><dt>{word(label)}</dt><dd id="{k}"></dd></div>' for k, label in
                     [('need', 'need'), ('first', 'found'), ('more', 'more'), ('miss', 'miss'), ('wrong', 'foreign')])
    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Ahmadreza Samadi">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {fingerprint(js)}; style-src {fingerprint(css)}; base-uri 'none'; form-action 'none'">
<title>Compare search results | Ahmadreza Samadi</title><style>{css}</style></head>
<body><main><header><strong>{word('name')}</strong><label>{word('language')}<select id="lang">
<option lang="en" value="en">English</option><option lang="fa" value="fa">فارسی</option>
<option lang="ar" value="ar">العربية</option></select></label></header>
<h1>{word('title')}</h1><p>{word('lead')}</p>
<noscript>Open depth.csv to read the results. برای دیدن نتایج فایل depth.csv را باز کنید. لعرض النتائج افتح ملف depth.csv.</noscript>
<div id="app" hidden>
<section><div class="grid">{choices('a', 'start', 3)}{choices('b', 'end', 5)}</div>
<details><summary>{word('input')}</summary>
<p id="format">{word('format')}</p>
<p id="privacy">{word('privacy')}</p>
<label>{word('custom')}<textarea id="cap" dir="ltr" rows="4" autocomplete="off" spellcheck="false" aria-describedby="format privacy" placeholder="Q1 | A B | A C D E B"></textarea></label>
<div class="actions"><button id="apply">{word('apply')}</button><button id="demo">{word('demo')}</button></div>
</details><p><button id="reset">{word('reset')}</button></p><p id="error" role="alert"></p></section>
<div id="out">
<section aria-live="polite" aria-atomic="true"><h2 id="caption" tabindex="-1"></h2>
<div class="stats">{stats('hit','full','gain')}</div><div class="stats">{stats('extras','useful','other')}</div></section>
<section><h2>{word('audit')}</h2><div class="grid"><label>{word('group')}<select id="group">{groups}</select></label>
<label>{word('select')}<select id="pick" dir="ltr"></select></label></div>
<p id="total" role="status"></p><div id="detail" aria-live="polite"><p id="question" dir="ltr" lang="en"></p><dl>{fields}</dl></div></section>
</div></div>
<footer><p>{word('limit')}</p><a id="source" href="{urls['en']}">{word('source')}</a></footer>
</main><script type="application/json" id="data">{text}</script><script>{js}</script></body></html>
"""


def outputs(root):
    folder = root / 'scripts/retrieval-depth'
    data = folder / 'data'
    config = json.loads((root / 'locales/retrieval-depth.json').read_text(encoding='utf-8'))
    rows, table = analysis.outputs(data)
    keys, ranks = analysis.load(data)
    check, = [r for r in rows if (r['from_k'], r['to_k']) == (3, 5)]
    other = analysis.compare(keys, analysis.runs(ranks, reverse=True), 3, 5)
    check = dict(check, reverse=other['new_complete'])
    out = {ROUTE + TABLE: table}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, check, lang).encode()
    package = {'Compare.html': reader(folder, data, config, keys, ranks).encode(), TABLE: table,
               'compare.py': (root / 'scripts/retrieval_depth.py').read_bytes(),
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
    print('Checked 15 retrieval comparisons, three pages and the offline calculator.')
