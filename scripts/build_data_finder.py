"""Build the business AI data finder, the rates table and the standalone search tool."""
import argparse
from base64 import b64encode
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from urllib.parse import urljoin
from zipfile import ZipFile, ZipInfo

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/business-ai-data/'
START = 'tools/ai-pilot-checklist/'
KIT = 'Samadi-Data-Finder-1.2.zip'
RATES = 'confirmation-rates.csv'
SOURCE = 'datapackage-1.2.json'
GUIDE = 'https://github.com/ahmadreza-smdi/ahmadreza-smdi/blob/92818bc648714029ba2f477e48a63fadef9b1105/docs/reading/business-ai/data/'
PLAN = 'studies/ai-booking-confirmations/'
RULES = ('first', 'again', 'unique', 'receipt')
SECTIONS = (
    ('decisions', (11, 12, 18, 19, 20, 8, 9, 10)),
    ('documents', (4, 5, 7, 28, 29, 30, 31)),
    ('search', (13, 14, 15, 16, 17, 37, 38, 40, 21, 22, 23, 24)),
    ('costs', (25, 26, 42, 27, 41, 32, 33)),
    ('adoption', (0, 1, 2, 3, 6, 34, 35, 36, 39)),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(root, url):
    require(url.startswith(SITE), 'Review the source host')
    rel = url[len(SITE):]
    require(re.fullmatch(r'studies/[a-z0-9_/-]+\.csv', rel), 'Review the source location')
    path = root / rel
    require(path.resolve() == path, 'Use the reviewed CSV path')
    return path


def catalogue(root):
    blob = (root / ROUTE / SOURCE).read_bytes()
    require(sha256(blob).hexdigest() == 'f33d7f1f2ea350dd985293a982ee7a6e4d5f8b71f9a85a10f4f4f08ea80ba9a8',
            'Check the catalogue revision, language labels, group order and study sources')
    items = json.loads(blob)['resources']
    require(sorted(i for _, group in SECTIONS for i in group) == list(range(len(items))), 'Review grouping')
    editions = set()
    for item in items:
        data = local(root, item['path']).read_bytes()
        require(item['hash'] == 'sha256:' + sha256(data).hexdigest() and item['bytes'] == len(data),
                'Recheck the file and release a matching data guide for ' + item['name'])
        rows = csv.reader(io.StringIO(data.decode('utf-8'), newline=''), strict=True)
        names = [f['name'] for f in item['schema']['fields']]
        require(next(rows) == names and Counter(map(len, rows)) == {len(names): item['recordCount']},
                'Check columns and record count for ' + item['name'])
        for source in item['sources']:
            url = source['path']
            require(url.startswith(SITE) and re.fullmatch(r'(?:ar/|fa/)?studies/[a-z0-9-]+/', url[len(SITE):]),
                    'Review study URL')
            page = (root / url[len(SITE):] / 'index.html').read_text(encoding='utf-8')
            require(item['path'] in {urljoin(url, a.get('href')) for a in Document(page).tags('a')},
                    'Review source link on ' + url)
            editions.add(url)
    require(len(editions) == 50 and len({s.rstrip('/').split('/')[-1] for s in editions}) == 18,
            'Review study editions')
    verify_coverage(root, items, editions)
    return items


def verify_coverage(root, items, editions):
    """Report when a covered study links to a new on-site CSV or changes its CSV links."""
    listed = {(s['path'], r['path']) for r in items for s in r['sources']}
    linked = set()
    for url in sorted(editions):
        doc = Document((root / url[len(SITE):] / 'index.html').read_text(encoding='utf-8'))
        for a in doc.tags('a'):
            href = urljoin(url, a.get('href') or '').split('#')[0].split('?')[0]
            if href.startswith(SITE) and href.endswith('.csv'):
                linked.add((url, href))
    require(linked == listed, 'Review study CSV coverage ' + str(sorted(linked ^ listed)))


def reference(item, refs, label):
    """Plain text readers can select offline without opening the study."""
    lines = []
    for src in refs:
        lines.extend(['Ahmadreza Samadi · ' + src['title'], src['path']])
    lines.extend([item['path'], item['hash']])
    text = '<br>'.join('<bdi>' + escape(line) + '</bdi>' for line in lines)
    return f'<details class="source"><summary>{label}</summary><p>{text}</p></details>'



def rates(root):
    """Count runs, individual replies and positive replies with their own denominators."""
    def rows(name):
        with (root / PLAN / name).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f, strict=True))
    outcomes = rows('outcomes.csv')
    by_id = {(r['order'], r['rule']): r for r in outcomes}
    events = defaultdict(list)
    for r in rows('steps.csv'):
        events[r['order'], r['rule']].append(r)
    require(len(by_id) == len(outcomes) == 280 and set(by_id) == set(events), 'Review the booking keys')
    counts = {rule: Counter() for rule in RULES}
    for key, history in events.items():
        steps = sorted(history, key=lambda e: int(e['position']))
        require([int(e['position']) for e in steps] == list(range(1, 9)) and
                ''.join(e['viewer'] for e in steps) == key[0], 'Review event order')
        saved = set(steps[-1]['saved_after'])
        replies = [e for e in steps if e['step'] == 'reply']
        yes = {e['viewer'] for e in replies if e['result'] == 'yes'}
        wrong = yes - saved
        outcome = by_id[key]
        require(not outcome['initial'] and saved == set(outcome['saved']) and yes == set(outcome['confirmed'])
                and len(replies) == 2 and {e['viewer'] for e in replies} == {'A', 'B'}
                and all(e['result'] in ('yes', 'no') for e in replies)
                and int(outcome['unsupported_yes']) == bool(wrong), 'Check final state against the replies')
        counts[key[1]].update(runs=1, runs_affected=int(bool(wrong)), unsupported=len(wrong),
                              positive=len(yes), replies=len(replies), doubles=int(len(saved) > 1))
    out = io.StringIO()
    write = csv.writer(out, lineterminator='\n').writerow
    write(['rule', 'runs', 'runs_affected', 'positive_replies', 'replies', 'unsupported_replies',
           'double_bookings', 'affected_runs_pct', 'unsupported_of_positive_pct', 'unsupported_of_replies_pct'])
    results = {}
    for rule, c in counts.items():
        require(c['runs'] == 70 and c['positive'] > 0, 'Review booking denominators')
        percentages = [format(n * 100 / c[k], '.1f') for n, k in
                       [(c['runs_affected'], 'runs'), (c['unsupported'], 'positive'), (c['unsupported'], 'replies')]]
        write([rule, c['runs'], c['runs_affected'], c['positive'], c['replies'], c['unsupported'],
               c['doubles'], *percentages])
        results[rule] = (c, percentages)
    require(results['unique'] == (dict(runs=70, runs_affected=36, unsupported=36, positive=106,
                                      replies=140, doubles=0), ['51.4', '34.0', '25.7'])
            and counts['again']['doubles'] == 36 and not counts['again']['unsupported'],
            'Review the worked example before publication')
    return out.getvalue(), results


def sources(item, lang):
    for choice in dict.fromkeys((lang, 'en', 'fa', 'ar')):
        found = [s for s in item['sources'] if s['path'].startswith(SITE + LANG[choice] + 'studies/')]
        if found:
            return choice, found
    raise ValueError('Missing source edition')


def citation_threshold(root, config, lang):
    """Count pairs where both replies meet the same minimum, under three rules."""
    raw = (root / 'scripts/fixtures/citation-answers.csv').read_bytes()
    require(sha256(raw).hexdigest() == config['citation_sha256'], 'Review citation answers')
    answers = list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))
    source = root / 'studies/ai-citation-stability/citations.csv'
    pairs = list(csv.DictReader(io.StringIO(source.read_text(encoding='utf-8'))))
    require(len(pairs) == 24 and len(answers) == 48, 'Review citation sample size')
    measures = ('appearances', 'urls', 'hosts')
    totals = Counter()
    for i, pair in enumerate(pairs):
        q = f'Q{i+1:02d}'
        require(pair['pair'] == q, 'Review citation order')
        replies = answers[2*i:2*i+2]
        for label, reply in zip(('A', 'B'), replies, strict=True):
            suffix = label.lower()
            require((reply['question'], reply['answer']) == (q, label)
                    and all(reply[k] == pair[k + '_' + suffix] for k in ('urls', 'hosts'))
                    and int(reply['appearances']) >= int(reply['urls']) >= int(reply['hosts']) >= 0,
                    'Review citation pair ' + q)
        for key in measures:
            totals[key] += all(int(r[key]) >= 3 for r in replies)
    require([totals[k] for k in measures] == [18, 10, 5], 'Review citation thresholds')
    table = str.maketrans('0123456789', config['digits'][lang])
    data = {k: str(v).translate(table) for k, v in dict(totals, questions=len(pairs)).items()}
    d = config['languages'][lang]
    text = escape(d['citation_rule'].format(**data), quote=False)
    label = escape(d['citation_guide'], quote=False)
    file = 'README.md' if lang == 'en' else 'README.' + lang + '.md'
    url = ('https://github.com/ahmadreza-smdi/ai-citation-stability/'
           'blob/citation-counts-v1.0.0/counts/' + file)
    return f'<p id="three-sources">{text} <a href="{url}">{label}</a></p>'


def render(root, config, items, results, lang):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    cc, percentages = results['unique']
    num = lambda n: str(n).translate(str.maketrans('0123456789.', digits + ('.' if lang == 'en' else '٫')))
    values = dict(bad=num(cc['unsupported']), yes=num(cc['positive']), positive=num(percentages[1]),
                  runs=num(cc['runs']), double=num(results['again'][0]['doubles']))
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
    directory = []
    cards = []
    menu = []
    citations = {}
    labels = {
        'en': {'fa': 'Study in Persian', 'ar': 'Study in Arabic'},
        'fa': {'en': 'پژوهش به انگلیسی', 'ar': 'پژوهش به عربی'},
        'ar': {'en': 'الدراسة بالإنجليزية', 'fa': 'الدراسة بالفارسية'},
    }[lang]
    for (anchor, group), title in zip(SECTIONS, d['sections'], strict=True):
        menu.append(f'<li><a href="#{anchor}">{escape(title)}</a></li>')
        directory.append(f'<section id="{anchor}"><h2>{escape(title)}</h2>')
        if anchor == 'adoption':
            directory.append(f'<p><a href="{here}tools/ai-use-by-firm-size/#countries">{e("firmSize")}</a></p>')
        if anchor == 'documents':
            directory.append(f'<p><a href="{here}tools/ai-document-sample/#chairs">{e("sample")}</a></p>')
        for i in group:
            item = items[i]
            name = escape(item['path'].rsplit('/', 1)[1])
            unit = escape(item['rowMeaning'][lang])
            language, refs = sources(item, lang)
            links = []
            for j, src in enumerate(refs, 1):
                url = src['path']
                citations[url] = None
                label = e('study') if language == lang else labels[language]
                if len(refs) > 1:
                    label += ' ' + num(j)
                links.append(f'<a href="{url}" hreflang="{language}" aria-label="{label} · {unit}">{label}</a>')
            filename = f'<a href="{item["path"]}" aria-label="{name} · {unit}"><bdi dir="ltr">{name}</bdi></a>'
            links = ' · '.join(links)
            counts = num(item['recordCount']) + ' ' + e('rows')
            anchor_id = item['name']
            start = f'<p id="{anchor_id}">'
            if anchor_id == 'eu-ai-share-checks':
                # Text readers may drop the entire paragraph when its ID contains "share".
                # Keep the existing fragment at the start of the row.
                start = f'<p><span id="{anchor_id}"></span>'
            directory.append(f'{start}{unit} · {counts} · {filename} · {links}</p>')
            if item['name'] == 'ai-citation-stability-citations':
                directory.append(citation_threshold(root, config, lang))
            topics = [src['path'].rstrip('/').split('/')[-1] for src in item['sources']]
            terms = [*(config['keywords'][slug] for slug in sorted(set(topics))), item['name'], *item['rowMeaning'].values(), *(src['title'] for src in item['sources'])]
            fields = [f['name'] for f in item['schema']['fields']]
            content = ' · '.join('<code>' + escape(key) + '</code>' for key in fields)
            cards.append(f"""<article data-hash="{item['hash'][7:]}" data-bytes="{item['bytes']}" data-terms="{escape(' '.join(terms))}">
<h2>{unit}</h2>
<p class="sub">{escape(title)} · {counts}</p>
<p>{filename} · {links}</p>
<details><summary>{e('columns')} ({num(len(fields))})</summary>
<p dir="ltr">{content}</p></details>
{reference(item, refs, e("cite"))}
</article>""")
        directory.append('</section>')
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['modified'], citation=list(citations), downloadUrl=SITE + ROUTE + KIT,
                softwareVersion='1.2')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    entries = []
    for label, key, pct in zip(d['lines'], ('runs', 'positive', 'replies'), percentages, strict=True):
        numerator = cc['runs_affected'] if key == 'runs' else cc['unsupported']
        value = num(pct) + ('%' if lang == 'en' else '٪')
        entries.append(f'<li>{escape(label)} · <bdi dir="ltr">{num(numerator)}/{num(cc[key])}</bdi> · <strong>{value}</strong></li>')
    guide = GUIDE + ('README.md' if lang == 'en' else 'README.' + lang + '.md')
    online = pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('how')}</p>
<p class="note">{byline}</p>
</div>
<div class="pair">
<div class="sheet"><h2>{e('index')}</h2><ol>{''.join(menu)}</ol>
<p><a href="#rates">{e('question')}</a></p>
<p><a href="{here}tools/">{e('toolsLink')}</a></p></div>
<section class="summary"><h2>{e('desktop')}</h2>
<p>{e('open')}</p>
<p><a href="{SITE+ROUTE+KIT}" download>{e('download')}</a></p>
<p>{e('local')}</p>
<p><a href="{SITE+ROUTE}Samadi-Data-Finder-1.1.zip">{e('olderFinder')}</a> · <a href="{SITE+ROUTE}datapackage.json">{e('olderData')}</a></p>
<p><a href="{SITE+ROUTE}Samadi-Data-Finder-1.0.zip">{e('archive')}</a></p></section></div>
<div class="explain">
<section id="rates"><h2>{e('question')}</h2>
<p>{e('answer')}</p><p>{e('reason')}</p>
<ul>{''.join(entries)}</ul>
<p>{e('decision')}</p><p>{e('compare')}</p><p>{e('limit')}</p>
<p><a href="{SITE+ROUTE+RATES}">{e('rates')}</a> · <a href="{here+PLAN}">{e('source')}</a> · <a href="{guide}">{e('guide')}</a></p></section>
<section id="review-time"><h2>{e('chooseTable')}</h2>
<p>{e('contrast')}</p>
<p><a href="#ai-property-id-search-review-lookup">{e('toLookup')}</a> · <a href="#ai-retry-cost-review-minutes">{e('toMinutes')}</a></p></section>
<section id="read"><h2>{e('scope')}</h2>
<p>{e('fine')}</p><p>{e('caution')}</p>
<p><a href="{SITE+ROUTE+SOURCE}">{e('package')}</a> · <a href="{here+START}">{e('pilot')}</a></p></section>
""" + '\n'.join(directory) + '\n</div>\n</div>\n' + mark + tail
    return online, standalone(root, lang, d, cards, digits, byline)


def standalone(root, lang, d, cards, digits, byline):
    def policy(text):
        return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode('ascii') + "'"
    assets = root / 'scripts/finder'
    css, js = [(assets / name).read_text(encoding='utf-8') for name in ('finder.css', 'finder.js')]
    require('</script' not in js and '</style' not in css, 'Check embedded content')
    messages = json.dumps(dict(digits=digits, **{k: d[k] for k in
                          ('found', 'none', 'wait', 'unavailable', 'match', 'unmatched')}), ensure_ascii=False)
    require('<' not in messages, 'Review labels')
    e = lambda k: escape(d[k])
    return f"""<!doctype html>
<html lang="{lang}" dir="{'ltr' if lang == 'en' else 'rtl'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {policy(js)}; style-src {policy(css)}; base-uri 'none'; form-action 'none'; connect-src 'none'">
<meta name="referrer" content="no-referrer">
<title>{e('title')} | {e('name')}</title><style>{css}</style></head>
<body><main><header><h1>{e('title')}</h1><p>{byline}</p>
<p>{e('local')}</p><p>{e('identity')}</p><p class="sub">{e('caution')}</p></header>
<noscript><p>{e('disabled')}</p></noscript>
<section id="controls" hidden>
<div class="fields">
<label for="query">{e('search')}<input type="search" dir="auto" id="query" placeholder="unsupported_yes" autocomplete="off" spellcheck="false"></label>
<label for="file">{e('choose')}<input type="file" id="file"></label></div>
<div class="line"><p id="status" role="status" aria-live="polite" aria-atomic="true"></p><button id="reset" type="button">{e('clear')}</button></div></section>
<div id="results">{''.join(cards)}</div></main>
<script type="application/json" id="labels">{messages}</script>
<script>{js}</script></body></html>
"""


def outputs(root):
    config = json.loads((root / 'locales/business-ai-data.json').read_text(encoding='utf-8'))
    items = catalogue(root)
    csv_text, results = rates(root)
    result = {ROUTE + RATES: csv_text.encode()}
    memory = io.BytesIO()
    with ZipFile(memory, 'w') as archive:
        for lang, prefix in LANG.items():
            raw, desk = render(root, config, items, results, lang)
            result[prefix + ROUTE + 'index.html'] = raw.encode()
            entry = ZipInfo('Finder-' + lang + '.html', (2026, 12, 30, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, desk.encode())
    result[ROUTE + KIT] = memory.getvalue()
    return result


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
    print('Checked three data finders, 43 CSVs and four booking rules.')
