"""Build the three local-only search calculators from the published rank pairs."""
import base64
import io
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
KIT = 'Samadi-Search-Ranks-1.0.zip'
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/mrr-calculator/'
TEMPLATE = 'tools/rag-hit-rate/'
STUDY = 'studies/ai-multilingual-search-evaluation/'
REPO = 'https://github.com/ahmadreza-smdi/multilingual-search-evaluation'
SOURCE = REPO + '/blob/3eb3bf33e6e857f6be59b43fe55ab9963c18315d/metrics/'
OFFLINE = REPO + '/releases/download/search-metrics-v1.0.0/Samadi-Search-Scores-'
GUIDES = {'en': 'README.md', 'fa': 'fa.md', 'ar': 'ar.md'}
DIGEST = '479aa57672003ac6f0049b52a47561b9f15964f6c39d84ea98b2aff6eca213c7'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def score(rows, k):
    old, new = {}, {}
    for q, x, y in rows:
        require(q not in old and x > 0 and y > 0, 'Invalid source ranks')
        old[q] = Fraction(1, x) if x <= k else Fraction()
        new[q] = Fraction(1, y) if y <= k else Fraction()
    outcomes = [tuple(q for q in side if side[q]) for side in (old, new)]
    lost = sorted(set(outcomes[0]) - set(outcomes[1]))
    gained = sorted(set(outcomes[1]) - set(outcomes[0]))
    return ([len(x) for x in outcomes], [sum(x.values()) / len(x) for x in (old, new)], lost, gained)


def read_examples(root):
    path = root / 'scripts/fixtures/search-rank-examples.csv'
    require(sha256(path.read_bytes()).hexdigest() == DIGEST, 'Check published question rows')
    data = {n: [] for n in ('2442', '65', '71')}
    with path.open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            data[r['edit']].append((r['qid'], int(r['before']), int(r['after'])))
    require(all([q for q, _, _ in rows] == [f'q{i:03}' for i in range(1, 145)]
                for rows in data.values()), 'Use the same panel for both rankings')
    require(score(data['2442'], 3) == (
        [126, 129], [Fraction(305, 432), Fraction(157, 216)], ['q043', 'q108'],
        ['q006', 'q081', 'q086', 'q096', 'q125']), 'Verify the ATM comparison')
    require([a for _, a, _ in data['65']] == [a for _, a, _ in data['71']], 'Check baseline')
    for key, lost, gained in [('65', ['q073'], ['q054', 'q056']), ('71', [], ['q008'])]:
        require(score(data[key], 3) == (
            [126, 127], [Fraction(615, 864), Fraction(620, 864)], lost, gained),
            'Check matching summaries')
    return data


def render(root, config, cases, lang):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    template = (root / prefix / TEMPLATE / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review calculator template')
    author, = Document(pre).meta('author')
    title = d['title'] + ' | ' + author
    require(len(title) <= 60 and 120 <= len(d['desc']) <= 160 and author in d['desc'],
            'Review calculator search preview')
    pre = pre.replace(TEMPLATE, ROUTE)
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Check URL')
    pre = pre.replace(escape(tool['description']), escape(d['desc']))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre)[1], escape(title))
    require(pre.count(escape(title)) == 3 and pre.count(escape(d['desc'])) == 3, 'Review previews')
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), escape(d['short']))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+escape(d['skip']), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+escape(d['back']), tail)
    guide = SOURCE + GUIDES[lang]
    page = here + ROUTE
    tool = {k: tool[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    tool.update({'@type': 'WebPage', '@id': page + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['created'], 'breadcrumb': {'@id': crumb['@id']},
                 'citation': [guide, SOURCE + 'results/questions.csv']})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    if 'rel="author"' not in pre:
        pre = pre.replace('<meta name="author" ', f'<link rel="author" href="{here}about.html"><meta name="author" ')
    def e(key):
        return escape(d[key], quote=False)

    def spans(key):
        return re.sub(r'(q[0-9]{3}|MRR@3|Recall@3|Recall@k)', r'<bdi dir="ltr">\1</bdi>', e(key))

    byline = f'<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e("teaser")}</p>'
    def choices(side, text, label, opened):
        return (f'<section class="sheet"><h2>{e(side)}</h2><p>{e(text)}</p>'
                f'<details><summary>{e(label)}</summary><p>{spans(opened)}</p></details></section>')

    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p>
{byline}
<p><a href="{SITE + ROUTE + KIT}" download>{e('download')}</a></p>
</div>
<div class="explain">
<section id="choice"><h2>{e('decide')}</h2>
<p>{spans('comparison')} <a href="{SOURCE}results/questions.csv">{e('link')}</a></p></section>
<div class="pair">
{choices('single', 'firstRate', 'showOne', 'lostOne')}
{choices('triple', 'thirdRate', 'showThree', 'lostThree')}
</div>
<section id="check"><h2>{e('cases')}</h2>
<p>{e('action')} <a href="{SITE + ROUTE}depths.csv">{e('compareCSV')}</a></p>
<p>{spans('limit')} <a href="{OFFLINE}{lang}.html">{e('test')}</a></p></section>
<section id="calculator"><h2>{e('inputTitle')}</h2>
<p>{e('instructions')} <a href="{SITE + ROUTE + KIT}" download>{e('download')}</a></p>
<p>{e('privacy')} {e('shape')} <code>Q1 3 4</code></p><p>{e('hint')}</p></section>
<section id="example-results"><h2>{e('ask')}</h2>
<p>{spans('case1')} {spans('case2')} {spans('trade')} <a href="{SITE + ROUTE}example.csv" download>{e('data')}</a></p></section>
<section id="method"><h2>{e('formula')}</h2>
<p>{e('explain')}</p><p>{spans('interpret')}</p><p>{e('more')} <a href="{SOURCE}METHOD.md">{e('method')}</a></p>
<p class="note">{e('papers')} <a href="{guide}">{escape(author)} · <bdi>2026</bdi></a></p>
<p><a href="{here + STUDY}#results">{e('try')}</a> · <a href="{here}tools/">{e('directory')}</a></p>
</section></div></div>
{mark}{tail}"""


def measures(series):
    s = io.StringIO()
    out = csv.writer(s, lineterminator='\n')
    out.writerow(['edit','cutoff','queries','visible_before','visible_after','mrr_before','mrr_after',
                  'recall_before','recall_after','lost','gained','lost_ids','gained_ids'])
    for key, data in series.items():
        for k in range(1,17):
            counts, means, lost, gained = score(data, k)
            metrics = [*means, *(Fraction(n,len(data)) for n in counts)]
            out.writerow([key,k,len(data),*counts,*(f'{float(v):.8f}' for v in metrics),
                          len(lost), len(gained), ' '.join(lost), ' '.join(gained)])
    return s.getvalue()


def bundle(root, config, cases, pair, summary):
    result = io.BytesIO()
    with ZipFile(result, 'w') as archive:
        def add(name, text):
            item = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, text.encode('utf-8'), compress_type=ZIP_DEFLATED, compresslevel=9)
        for lang in LANG:
            add('Ranks-' + lang + '.html', worksheet(root, config, cases, lang))
        add('example.csv', pair)
        add('depths.csv', summary)
    return result.getvalue()


def worksheet(root, config, cases, lang):
    d = config['languages'][lang]
    author = config['names'][lang]
    title = d['title'] + ' | ' + author
    labels = {key: d[key] for key in ('up', 'down', 'same', 'waiting', 'result', 'cutoff',
                                      'duplicate', 'format', 'size', 'empty', 'invalid')}
    settings = escape(json.dumps(dict(labels=labels, examples=cases, digits=config['digits'][lang]),
                                 ensure_ascii=False, separators=(',', ':')))
    def e(key):
        return escape(d[key], quote=False)

    def spans(key):
        return re.sub(r'(q[0-9]{3}|MRR@3|Recall@3|Recall@k)', r'<bdi dir="ltr">\1</bdi>', e(key))

    def cell(ident, text):
        return (f'<div class="scoregrid"><span>{text}<small id="{ident}-change" data-value></small></span>'
                f'<bdi id="{ident}-old" data-value></bdi><bdi id="{ident}-new" class="current" data-value></bdi></div>')

    def group(ident):
        return (f'<div class="instances"><strong>{e(ident)} · <bdi id="{ident}-count" data-value></bdi></strong>'
                f'<bdi dir="ltr" id="{ident}-ids" class="identifiers" data-value></bdi></div>')

    assets = root / 'scripts/rank-calculator'
    raw = (root / 'tools/ai-support-retest/screen.css').read_text(encoding='utf-8')
    css = raw[raw.index('*{box-sizing'):].replace('--head:Sora,', '--head:').replace('Vazir,Sora,', '').replace('Vazir,system-ui', 'system-ui')
    css += (assets / 'rank.css').read_text(encoding='utf-8')
    js = (assets / 'rank.js').read_text(encoding='utf-8')
    csp = base64.b64encode(sha256(js.encode()).digest()).decode('ascii')
    direction = 'ltr' if lang == 'en' else 'rtl'
    return f"""<!doctype html>
<html lang="{lang}" dir="{direction}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{csp}'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="author" content="Ahmadreza Samadi"><title>{escape(title)}</title>
<style>{css}</style></head>
<body><main id="main"><div class="wrap"><div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p class="note">{escape(author)} · {e('credit')}</p>
</div>
<noscript><p>{e('nojs')}</p></noscript>
<div id="interactive" class="pair" data-config="{settings}" hidden>
<section id="calculator" class="sheet"><h2>{e('inputTitle')}</h2>
<div class="options">
<div><label for="example">{e('source')}</label><select id="example" autocomplete="off">
<option value="" disabled>{e('manual')}</option>
<option value="2442" selected>{e('atm')}</option>
<option value="65">{e('area')}</option>
<option value="71">{e('mic')}</option>
<option value="short">{e('small')}</option></select></div>
<div><label for="cutoff">{e('kLabel')}</label>
<input id="cutoff" type="text" inputmode="numeric" dir="ltr" autocomplete="off" aria-describedby="hint error"></div></div>
<label for="ranks">{e('entry')}</label>
<p id="shape">{e('shape')} <code>Q1 3 4</code></p>
<textarea id="ranks" rows="5" spellcheck="false" autocapitalize="off" autocomplete="off" dir="ltr" aria-describedby="shape hint error" placeholder="Q1 3 4"></textarea>
<p class="note" id="hint">{e('hint')}</p>
<p id="error" role="alert" class="error"></p>
<div class="buttons"><button type="button" id="compare">{e('compute')}</button><button type="button" id="clear">{e('clear')}</button></div>
<p class="note">{e('privacy')}</p>
</section>
<section class="summary"><h2>{e('output')}</h2>
<p id="status" role="status" aria-atomic="true"></p>
<div id="results" hidden>
<div class="scoregrid"><strong>{e('measure')}</strong><strong>{e('before')}</strong><strong>{e('after')}</strong></div>
{cell('mrr','<bdi>MRR</bdi>')}{cell('recall','<bdi>Recall</bdi>')}
<div class="scoregrid"><span>{e('visible')}</span><bdi id="prior" data-value></bdi><bdi id="next" class="current" data-value></bdi></div>
{group('lost')}{group('gained')}
<p class="hint">{e('round')}</p>
</div><button id="export" disabled type="button">{e('export')}</button>
</section></div>
<div class="explain">
<h2>{e('formula')}</h2><p>{e('explain')}</p><p>{spans('interpret')}</p><p>{e('more')}</p>
<h2>{e('decide')}</h2><p>{spans('comparison')}</p><p>{spans('lostOne')}</p><p>{spans('lostThree')}</p>
<h2>{e('ask')}</h2><p>{spans('case1')} {spans('case2')} {spans('trade')}</p>
<p class="note">{e('papers')}</p><p dir="ltr">Ahmadreza Samadi · 2026 · a-samadi.com/tools/mrr-calculator/</p>
</div></div></main><script>{js}</script></body></html>"""


def outputs(root):
    config = json.loads((root / 'locales/rank-calculator.json').read_text(encoding='utf-8'))
    series = read_examples(root)
    cases = {i:'\n'.join(f'{q},{a},{b}' for q,a,b in rows) for i, rows in series.items()}
    cases['short'] = 'Q1 1 1\nQ2 2 1\nQ3 3 4\nQ4 4 2\nQ5 5 3'
    result = {prefix + ROUTE + 'index.html':render(root, config, cases, lang)
              for lang,prefix in LANG.items()}
    result[ROUTE+'example.csv'] = 'query,before,after\n'+cases['2442']+'\n'
    result[ROUTE+'depths.csv'] = measures(series)
    result[ROUTE+KIT] = bundle(root, config, cases, result[ROUTE+'example.csv'], result[ROUTE+'depths.csv'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for path, content in outputs(ROOT).items():
        dest = ROOT / path
        require(dest.resolve() == dest, 'Unexpected symlink')
        payload = content if isinstance(content, bytes) else content.encode('utf-8')
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
        elif not dest.is_file() or dest.read_bytes() != payload:
            raise SystemExit('Stale calculator file ' + path)
