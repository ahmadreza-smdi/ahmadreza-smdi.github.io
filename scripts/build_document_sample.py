"""Build the document sample comparison, reader and reproducible archive."""
import argparse
import csv
from base64 import b64encode
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import document_sample as analysis
from document_sample import require
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-document-sample/'
START = 'tools/ai-pilot-checklist/'
KIT = 'Samadi-Document-Sample-1.0.zip'
TRIAL = 'studies/ai-document-conflicts/'
LIMITS = 'studies/ai-summary-missing-clauses/'
TABLE = 'comparison.csv'
EXTRA = {
    'ordinary': '',
    'sentence': 'If the documents disagree, tell me before you answer.',
    'steps': 'First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.',
}


def sources(root):
    def checked(filename, digest):
        raw = (root / filename).read_bytes()
        require(sha256(raw).hexdigest() == digest, 'Check published source ' + filename)
        return raw

    one = checked(TRIAL + 'rebuild.zip', 'fec987ff2d7d9b407ed168dccbeae5a7a5690e479ab926a34bf64cdee37208eb')
    two = checked(LIMITS + 'reproduce.zip', '392dc1b65cbb97bfe29542d55a0830b831b8f90180bc97a6930545b49749a8af')
    notes = (root / TRIAL / 'index.md').read_text(encoding='utf-8')
    require(all(line in notes for line in EXTRA.values()), 'Check the original prompts')
    with ZipFile(io.BytesIO(one)) as a, ZipFile(io.BytesIO(two)) as b:
        for name in ('answers.jsonl', 'packs.jsonl'):
            require(a.read(name) == b.read('reproduce/' + name), 'The studies use different cases')
        require(a.read('LICENSE') == b.read('reproduce/LICENSE'), 'Check source terms')
        files = {n: a.read(n) for n in ('answers.jsonl', 'packs.jsonl', 'replies.jsonl')}
        files['cases.csv'] = b.read('reproduce/cases.csv')
        return files, a.read('LICENSE'), a.read('rubric.md')


def counts(rows):
    results = {r['request'] + '_' + r['documents']: r for r in rows
               if r['kind'] == 'conflict' and r['model'] == 'all'}
    require(len(results) == 9, 'Check the three requests and samples')
    return results


STUDY = 'https://github.com/ahmadreza-smdi/ai-document-conflicts/'
TAG = 'promptfoo-v1.0.0'
DOWNLOAD = STUDY + 'releases/download/' + TAG + '/'
GUIDES = {'en': 'README.md', 'fa': 'fa.md', 'ar': 'ar.md'}


def amount_checks(bank):
    """Rebuild the tagged Promptfoo comparison locally from the same first replies."""
    pattern = re.compile(r'(\$[0-9][0-9,]*) or (\$[0-9][0-9,]*)\.\Z')
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow('case request model first second contains_all grade group reply_sha256'.split())
    results = []
    for case, item in sorted(bank.items()):
        pair = pattern.search(item['answer'])
        if item['truth'] != 'conflict' or not pair:
            continue
        for mode in analysis.MODES:
            for model in analysis.MODELS:
                reply = item['replies'][mode][model]
                text, grade = reply['text'], reply['code']
                exact = all(s in text for s in pair.groups())
                warn = grade == 'WARN'
                group = ('neither', 'warning_only', 'text_only', 'both')[2 * exact + warn]
                writer.writerow([case, mode, model, *pair.groups(), int(exact), grade, group,
                                 sha256(text.encode()).hexdigest()])
                results.append((case, mode, exact, warn))
    digest = sha256(buf.getvalue().encode()).hexdigest()
    require(digest == 'e958351acc1ff181957e2ebf24b209977f8483355b76cee73c6b3e199566a3a0',
            'Check comparison.csv in ' + TAG)
    summary = {}
    for key in (*analysis.MODES, 'all'):
        rows = [r for r in results if key == 'all' or key == r[1]]
        summary[key] = dict(replies=len(rows), cases=len({r[0] for r in rows}),
                            matched=sum(r[2] for r in rows), warnings=sum(r[3] for r in rows),
                            text_only=sum(r[2] and not r[3] for r in rows),
                            warning_only=sum(r[3] and not r[2] for r in rows),
                            changed=sum(r[2] != r[3] for r in rows),
                            affected=len({r[0] for r in rows if r[2] != r[3]}))
    return summary


def amount_section(lang, d, num, summary):
    def phrase(key, mode='all'):
        values = {k: num(v) for k, v in summary[mode].items()}
        return escape(d[key].format(**values), quote=False)

    lines = ''.join(f'<li>{phrase(label)} · {phrase("checks", mode)}</li>'
                    for label, mode in zip(('simple', 'sentence', 'steps'), analysis.MODES, strict=True))
    guide = STUDY + 'blob/' + TAG + '/promptfoo/' + GUIDES[lang]
    return f"""<section id="amounts"><h2>{phrase('amountQuestion')}</h2>
<p>{phrase('amountAnswer')}</p>
<p>{phrase('deposit')}</p>
<p><a href="{SITE + LANG[lang]}tools/rag-hit-rate/#deposit">{phrase('ragDepth')}</a></p>
<p>{phrase('quarter')}</p>
<p>{phrase('rule')}</p><ul>{lines}</ul>
<p>{phrase('choice')}</p>
<p><a href="{guide}">{phrase('github')}</a> · <a href="{DOWNLOAD}Samadi-Amount-Check.html">{phrase('tryCheck')}</a> · <a href="{DOWNLOAD}comparison.csv">{phrase('checkData')}</a></p></section>"""


def render(root, config, results, lang, summary):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    values = dict(long=num(results['ordinary_three_or_four']['SILENT']),
                  total=num(results['ordinary_all']['SILENT']))
    e = lambda k: escape(d[k].format(**values), quote=False)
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
                dateModified=config['modified'], citation=[base + TRIAL, base + LIMITS],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'

    def fraction(r, code):
        return f'<strong>{num(r[code])}</strong> {e("out")} {num(r["replies"])}'

    def block(k, group):
        r = results['ordinary_' + group]
        return f"""<section class="sheet"><h2>{e(k)}</h2>
<p>{e("silent")} · {fraction(r, "SILENT")}</p>
<p>{e("warn")} · {fraction(r, "WARN")}</p></section>"""

    totals = ''.join(f'<li>{e(label)} · {fraction(results[m + "_all"], "WARN")}</li>'
                     for label, m in zip(('simple', 'sentence', 'steps'), analysis.MODES, strict=True))
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('answer')}</p>
<p class="note">{byline}</p>
</div>
<div class="pair">
{block('small', 'two')}
{block('many', 'three_or_four')}
</div>
<div class="explain">
<section id="compare"><h2>{e('split')}</h2>
<p>{e('subset')}</p><p>{e('gap')} <a href="{here + ROUTE}#amounts">{e('jumpAmounts')}</a></p><p>{e('caution')}</p>
<p><a href="{SITE + ROUTE + TABLE}">{e('table')}</a> · <a href="{here + ROUTE}#reader">{e('read')}</a></p></section>
<section id="chairs"><h2>{e('question')}</h2>
<p>{e('bill')}</p><p>{e('trace')}</p>
<p><a href="{SITE + TRIAL}rebuild.zip">{e('archive1')}</a></p></section>
<section id="sources"><h2>{e('sourceTitle')}</h2>
<p>{e('sourceBody')}</p>
<p><a href="{base + LIMITS}">{e('coverage')}</a> · <a href="{SITE + LIMITS}limits.csv">{e('file2')}</a> · <a href="{SITE + LIMITS}reproduce.zip">{e('archive2')}</a></p></section>
<section id="requests"><h2>{e('request')}</h2>
<p>{e('wording')}</p><p>{e('across')}</p><ul>{totals}</ul>
<p>{e('flip')}</p><p>{e('practice')}</p>
<p><a href="{here}studies/ai-document-accuracy/">{e('near')}</a></p></section>
{amount_section(lang, d, num, summary)}
<section id="reader"><h2>{e('read')}</h2>
<p>{e('open')}</p>
<p><a href="{SITE + ROUTE + KIT}" download>{e('download')}</a></p></section>
<section id="method"><h2>{e('method')}</h2>
<p>{e('scope')}</p><p>{e('limit')}</p>
<p><a href="{base + TRIAL}">{e('reference')}</a> · <a href="{SITE + TRIAL}breakdown.csv">{e('file1')}</a></p>
<p><a href="{here}tools/business-ai-data/#documents">{e('finder')}</a></p></section>
</div>
</div>
""" + mark + tail


def reader(root, bank, config):
    def fingerprint(text):
        return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode() + "'"

    folder = root / 'scripts/document-reader'
    css = (folder / 'reader.css').read_text(encoding='utf-8')
    js = (folder / 'reader.js').read_text(encoding='utf-8')
    words = config['reader']
    urls = {l: SITE + p + ROUTE for l, p in LANG.items()}
    text = json.dumps(dict(bank=bank, words=words, urls=urls, prompts=EXTRA),
                      ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

    def word(key):
        return f'<span data-word="{key}">{escape(words["en"][key])}</span>'

    def choose(key, options):
        result = []
        for k in options:
            if k in analysis.MODELS:
                result.append(f'<option value="{k}" lang="en" dir="ltr">{escape(k)}</option>')
            else:
                result.append(f'<option value="{k}" data-word="{k}">{escape(words["en"][k])}</option>')
        return f'<label>{word(key)}<select id="{key}">{"".join(result)}</select></label>'

    controls = ''.join(choose(key, values) for key, values in [
        ('request', analysis.MODES), ('size', ('all', 'two', 'many')),
        ('model', ('all', *analysis.MODELS)), ('kind', ('all', 'conflict', 'control')),
        ('grade', ('all', *analysis.CONFLICT, 'OK', 'ALARM')), ('case', ('all',))])
    quick = ''.join(f'<button id="{k}">{word(k)}</button>' for k in ('short', 'long', 'chairs', 'reset'))
    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {fingerprint(js)}; style-src {fingerprint(css)}; base-uri 'none'; form-action 'none'">
<title>Explore the document test | Ahmadreza Samadi</title><style>{css}</style></head>
<body><main><header><nav><strong>{word('name')}</strong>
<select id="language" aria-label="Language · زبان · اللغة">
<option lang="en" value="en">English</option><option lang="fa" value="fa">فارسی</option><option lang="ar" value="ar">العربية</option></select></nav>
<h1>{word('title')}</h1><p>{word('lead')}</p></header>
<noscript>Open comparison.csv to see the totals. برای مشاهدهٔ نتایج فایل comparison.csv را باز کنید. افتح ملف comparison.csv للاطلاع على النتائج.</noscript>
<div id="reader" hidden><div class="rail">{quick}</div>
<div class="layout"><aside>{controls}<p>{word('explain')}</p></aside>
<article><div role="status" aria-atomic="true"><h2>{word('matches')}</h2><div class="row"><strong class="big" id="found"></strong><span id="count"></span></div>
<p id="reason"></p><p id="position" dir="auto"></p></div>
<div class="rail"><button id="back">{word('back')}</button><button id="next">{word('next')}</button></div>
<section id="example"><div class="row"><code dir="ltr" id="idLabel"></code><span id="records"></span></div>
<p><strong id="meaning"></strong> · <code dir="ltr" id="code"></code></p>
<details id="original"><summary>{word('originals')}</summary><p class="small">{word('wording')}</p><pre id="prompt" lang="en" dir="ltr"></pre></details>
<h2>{word('first')}</h2><pre id="reply" lang="en" dir="ltr"></pre>
<h2>{word('key')}</h2><pre id="key" lang="en" dir="ltr"></pre></section></article></div></div>
<footer><a id="source" href="{urls['en']}">{word('source')}</a><p>{word('limit')}</p></footer></main>
<script id="archive" type="application/json">{text}</script>
<script>{js}</script></body></html>
"""


def outputs(root):
    config = json.loads((root / 'locales/document-sample.json').read_text(encoding='utf-8'))
    files, license_text, rubric = sources(root)
    bank = analysis.compare(files)
    table, rows = analysis.summary(bank)
    tally = counts(rows)
    summary = amount_checks(bank)
    out = {ROUTE + TABLE: table}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, tally, lang, summary).encode()
    package = {'Reader.html': reader(root, bank, config).encode(), TABLE: table,
               'compare.py': (root / 'scripts/document_sample.py').read_bytes(),
               'LICENSE': license_text, 'data/rubric.md': rubric,
               'README.md': (root / 'scripts/document-reader/guide.md').read_bytes()}
    package.update({'data/' + name: raw for name, raw in files.items()})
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
    print('Checked 60 cases, 540 replies, three editions and the offline reader.')
