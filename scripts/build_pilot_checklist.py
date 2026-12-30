"""Generate three editions of the buyer's meeting checklist with the seven checks and a review queue comparison."""
import argparse
import base64
import csv
from decimal import Decimal
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import re

from seo_document import Document, SITE
import pilot_outcomes as pilot

ROOT = Path(__file__).resolve().parents[1]
ROUTE = 'tools/ai-pilot-checklist/'
PACKAGE = 'Samadi-AI-Pilot-Checklist-1.0.zip'
BASE = 'tools/ai-support-retest/'
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
CHECKS = (
    ('orders', 'vendor-scorecard', 'template', 'case-coverage'),
    ('files', 'document-accuracy', 'decision', 'pass-rates'),
    ('search', 'multilingual-search-evaluation', 'question', 'same-total'),
    ('fixes', 'cost-per-resolution', 'decision', 'tickets'),
    ('retries', 'retry-cost', 'results', 'handoffs'),
    ('invoice', 'time-savings', 'results', 'schedules'),
    ('capacity', 'repeat-purchase', 'capacity', 'summary'),
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def facts(root, config):
    tables = {}
    for key, slug, _, stem in CHECKS:
        path = 'studies/ai-' + slug + '/' + stem + '.csv'
        raw = (root / path).read_bytes()
        require(sha256(raw).hexdigest() == config['inputs'][path], 'Recheck ' + path)
        tables[key] = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))

    def case(key, **params):
        row, = [r for r in tables[key] if all(r[k] == str(v) for k, v in params.items())]
        return row

    orders = case('orders', missing_a='B02', missing_b='N02')
    require(orders['graded_a'] == orders['graded_b'], 'Review equal coverage')
    files = case('files', configuration='docupipe_high', minimum_pct=95, required_share_pct=95)
    search = case('search', case='case-00')
    require(search['lost_id'] == 'q095', 'Review the lost answer')
    fixes = [r for r in tables['fixes'] if r['fixed_hour']]

    def lasting(plan):
        return sum(r['plan'] == plan and (not r['first_repeat_hour'] or
                   int(r['first_repeat_hour']) - int(r['fixed_hour']) > 7 * 24) for r in fixes)

    two = case('retries', high_fixes=2, low_fixes=8)
    three = case('retries', high_fixes=3, low_fixes=7)
    a = case('invoice', other_days_at_86=19, first_day=86, mode='day')
    b = case('invoice', other_days_at_87=19, first_day=67, mode='day')
    minutes = int(a['minutes_before']) - int(a['minutes_after'])
    require(minutes == int(b['minutes_before']) - int(b['minutes_after']), 'Review time saved')
    high = case('capacity', slots_per_period=100, slots_total=400)
    low = case('capacity', slots_per_period=50, slots_total=200)
    values = [
        [int(orders[k]) for k in ['graded_a', 'planned', 'graded_both']],
        [int(files[k]) for k in ['minimum_pct', 'passed', 'documents', 'passed_if_rounded']],
        [int(search['gains']), int(search['losses'])],
        [sum(r['plan'] == 'A' for r in fixes), lasting('A'), lasting('B')],
        [int(two['retry_fees_usd']), -int(two['saved_usd']), int(three['saved_usd'])],
        [minutes, Decimal(a['net_cents']) / 100, -Decimal(b['net_cents']) / 100],
        [Decimal(high['RFM']) - Decimal(high['RF']), Decimal(low['RF']) - Decimal(low['RFM'])],
    ]
    require(values == [[5, 6, 4], [95, 62, 72, 63], [4, 1], [9, 6, 9], [75, 11, 1],
                       [520, 150, 135], [6, 1]], 'Recheck the seven examples in all three languages')
    return [[int(n) for n in group] for group in values]


def render(root, config, lang, values):
    prefix = LANG[lang]
    d = config['languages'][lang]
    e = lambda k: escape(d[k])
    here = SITE + prefix
    digits = str.maketrans('0123456789', config['digits'][lang])
    sections = []
    references = []
    require(len(d['items']) == len(CHECKS), 'Missing question')
    for pos, (key, slug, fragment, _) in enumerate(CHECKS):
        target = 'studies/ai-' + slug + '/'
        source = Document((root / prefix / target / 'index.html').read_text(encoding='utf-8'))
        require([node.get('href') for node in source.links('canonical')] == [here + target]
                and [node.get('lang') for node in source.tags('html')] == [lang]
                and len([n for n in source.tags('section') if n.get('id') == fragment]) == 1,
                'Review the destination for ' + key)
        href = here + target + '#' + fragment
        references.append(href)
        title, action, example, link = map(escape, d['items'][pos])
        example = example.format(*values[pos]).translate(digits)
        options = ''.join(f'<option value="{k}">{e(k)}</option>' for k in ('waiting', 'seen', 'skipCase'))
        sections.append(f"""<section class="question" id="{key}" aria-labelledby="{key}-title">
<h2 id="{key}-title">{title}</h2>
<p>{action}</p>
<p class="sample">{example} <a href="{href}">{link}</a></p>
<div class="choice" hidden><label id="{key}-label" for="{key}-status">{e('source')}</label>
<select id="{key}-status" aria-labelledby="{key}-title {key}-label" autocomplete="off">{options}</select></div>
</section>""")

    # Use the same personal identity, hreflang, policy and footer as the retest calculator.
    template = (root / prefix / BASE / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review tool layout')
    pre = pre.replace(BASE, ROUTE)
    doc = Document(pre)
    name, = doc.meta('author')
    title = escape(d['title'] + ' | ' + name)
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Check tool URL')
    pre = pre.replace(escape(tool['description']), e('description'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), title)
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    tool.update(name=d['title'], description=d['description'], dateCreated=config['created'],
                dateModified=config['modified'],
                citation=references + [TEAMS_STUDY + TEAMS_FILES[lang], TEAMS_STUDY + 'review-capacity.ipynb'],
                downloadUrl=SITE + ROUTE + PACKAGE, softwareVersion='1.0')
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)
    head = pre + script + json.dumps(meta, ensure_ascii=False, indent=2) + end + extra
    menu = ''.join(f'<div><dt>{e(k)}</dt><dd data-count="{k}"></dd></div>'
                   for k in ('waiting', 'seen', 'skipCase'))
    return head + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('lead')}</p><p>{e('how')}</p>
<p class="note"><a href="{here}about.html">{escape(name)}</a> · {e('credit')} {e('privacy')}</p>
</div>
<noscript><p>{e('noscript')}</p></noscript>
<section class="agenda" aria-labelledby="agenda-title" hidden>
<h2 id="agenda-title">{e('meeting')}</h2>
<div role="status" aria-live="polite" aria-atomic="true"><dl>{menu}</dl>
<p id="none" hidden>{e('empty')}</p></div>
<ol id="open"></ol><button type="button" id="print">{e('print')}</button>
</section>
<div class="questions">
""" + '\n'.join(sections) + f"""
</div>
<div class="limits"><p>{e('data')}</p><p>{e('rule')}</p></div>
</div>
""" + mark + tail


def offline(page, css, js):
    """Make one portable document. Only the exact bundled CSS and JS can execute."""
    def policy(text):
        value = base64.b64encode(sha256(text.encode()).digest()).decode('ascii')
        return "'sha256-" + value + "'"

    title = re.search('<title>.*?</title>', page).group()
    pre = page.split('<meta http-equiv=')[0]
    csp = ("default-src 'none'; script-src " + policy(js) + "; style-src " + policy(css) +
           "; base-uri 'none'; form-action 'none'")
    body = page[page.index('<body>'):page.index('<!-- follow-subscribe:start -->')]
    footer = page[page.index('</article></main>'):page.index('</body>')]
    head = f'<meta http-equiv="Content-Security-Policy" content="{csp}">{title}<style>{css}</style></head>\n'
    return pre + head + body + footer + f'<script>{js}</script></body></html>\n'


def document_example(root, config, lang):
    """Check the sample before showing which replies a two-file pilot would omit."""
    route = 'tools/ai-document-sample/'
    raw = (root / route / 'comparison.csv').read_bytes()
    require(sha256(raw).hexdigest() == config['sample_sha256'], 'Recheck the document sample')
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))

    def result(size, model='all'):
        row, = [r for r in rows if r['request'] == 'ordinary' and r['kind'] == 'conflict'
                and r['model'] == model and r['documents'] == size]
        return int(row['replies']), int(row['SILENT'])

    short, missed = result('two'), result('three_or_four')
    total, silent = result('all')
    require(short == (54, 4) and missed == (54, 9) and (total, silent) == (108, 13)
            and result('all', 'gpt-6-luna') == (36, silent), 'Recheck the example and model attribution')
    d = config['languages'][lang]
    text = d['sample'].format(total=total, silent=silent, missed=missed[1])
    text = text.translate(str.maketrans('0123456789', config['digits'][lang]))
    url = SITE + LANG[lang] + route + '#chairs'
    return f'<p>{escape(text)} <a href="{url}">{escape(d["chairs"])}</a></p>\n'


HANDOFF_DIR = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/handoff-audit-v1.0.0/examples/handoffs/'
HANDOFF_GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}
HANDOFF_DATA = 'scripts/fixtures/pilot-handoffs.csv'


def handoff_example(root, config, lang):
    """Use split 4 of the tagged comparisons.csv with one blind review per referred case."""
    raw = (root / HANDOFF_DATA).read_bytes()
    require(sha256(raw).hexdigest() == config['handoff_sha256'], 'Recheck the handoff data')
    rows = list(csv.DictReader(io.StringIO(raw.decode('ascii'))))
    row, = [r for r in rows if (r['fold'], r['subset'], r['target']) == ('3', 'all', '90')]
    n = {k: int(v) for k, v in row.items() if k != 'subset'}
    shared, only_a, only_b = n['shared'], n['a_only'], n['b_only']
    a, b = shared + only_a, shared + only_b
    for system, reviews in [('a', a), ('b', b)]:
        correct = n['auto_match_' + system]
        require(correct * 100 >= n['target'] * (n['total'] - reviews)
                and n['met_' + system] == 1 and correct + reviews == n['perfect_' + system],
                'Recheck automatic accuracy and matched cases')
    lead = n['perfect_a'] - n['perfect_b']
    mistakes = lead + 1
    require(0 < lead and mistakes == n['first_possible_reversal'] <= min(shared, only_a)
            and shared + only_a + only_b == n['review_cases'], 'Recheck the possible reversal')
    d = config['languages'][lang]
    text = d['handoff'].format(a=a, b=b, shared=shared, mistakes=mistakes, lead=lead, total=n['total'])
    text = text.translate(str.maketrans('0123456789', config['digits'][lang]))
    url = HANDOFF_DIR + HANDOFF_GUIDES[lang]
    return f'<p id="human-review">{escape(text)} <a href="{url}">{escape(d["handoffGuide"])}</a></p>\n'


TEAMS_REV = '436158909519560b79a4357596d560c01565b854'
TEAMS_REPO = 'ahmadreza-smdi/ai-decision-check/'
TEAMS_STUDY = 'https://github.com/' + TEAMS_REPO + 'blob/' + TEAMS_REV + '/approvals/teams/'
TEAMS_RAW = 'https://raw.githubusercontent.com/' + TEAMS_REPO + TEAMS_REV + '/'
TEAMS_FILES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def team_example(root, config):
    """Fit the four fixed queues without the third mini trial, then replay it."""
    raw = (root / 'scripts/fixtures/order-review-summary.csv').read_bytes()
    require(sha256(raw).hexdigest() == config['teamsInput'], 'Check the source of the team counts')
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8')))
    data = {}
    actions = ('cancel', 'exchange', 'return', 'address', 'items', 'payment')
    for row in rows:
        if row['trial'] == 'all' or row['result'] != 'all':
            continue
        key = (row['agent'], int(row['trial']))
        counts = {k: int(row[k]) for k in actions}
        require(key not in data and row['runs'] == '114' and min(counts.values()) >= 0
                and sum(counts.values()) == int(row['requests']), 'Check the six change types')
        data[key] = counts
    require(len(data) == 16 and sum(sum(x.values()) for x in data.values()) == 2757,
            'Check the 16 simulated batches')
    mini = 'gpt-4.1-mini-2025-04-14'
    held = (mini, 3)
    groups = (('cancel', 'items'), ('exchange', 'address'), ('return',), ('payment',))
    loads = {k: [sum(r[t] for t in queue) for queue in groups] for k, r in data.items()}
    plan = [max(values) for values in zip(*(v for k, v in loads.items() if k != held))]
    large = loads[mini, 2]
    small = loads[held]
    require((plan, large, small) == ([76, 64, 51, 2], [74, 63, 51, 2], [67, 72, 44, 1]),
            'Review both queues against the fixed plan')
    require(all(v <= c for v, c in zip(large, plan))
            and [i for i, (v, c) in enumerate(zip(small, plan)) if v > c] == [1],
            'Review which team ran short')
    result = dict(training=len(loads) - 1, total=sum(plan), big=sum(large), small=sum(small),
                  bigSwap=data[mini, 2]['exchange'], bigAddr=data[mini, 2]['address'],
                  smallSwap=data[held]['exchange'], smallAddr=data[held]['address'],
                  gap=small[1] - plan[1], net=sum(plan) - sum(small),
                  spare=sum(max(c - v, 0) for c, v in zip(plan, small)))
    for i, (c, a, b) in enumerate(zip(plan, large, small)):
        result.update({f'slots{i}': c, f'large{i}': a, f'test{i}': b})
    return result


def team_section(config, lang, result):
    d = config['languages'][lang]['teams']
    digits = str.maketrans('0123456789', config['digits'][lang])
    values = {k: str(v).translate(digits) for k, v in result.items()}
    text = lambda key: escape(d[key].format(**values), quote=False)
    guide = TEAMS_STUDY + TEAMS_FILES[lang]
    files = TEAMS_RAW + 'approvals/teams/'
    return f"""<section id="teams" aria-labelledby="team-question">
<h3 id="team-question">{text('question')}</h3>
<p>{text('answer')} <a href="{guide}">{text('study')}</a></p>
<p>{text('fit')} <a href="{files}batches.csv">{text('counts')}</a></p>
<p>{text('miss')} <a href="{files}omissions.csv">{text('audit')}</a></p>
<details><summary><strong>{text('compare')}</strong></summary>
<p>{text('first')}</p>
<p>{text('second')}</p>
<p>{text('last')}</p></details>
<p>{text('limit')}</p>
<p><a href="{files}Samadi-Review-Teams-1.0.zip">{text('zip')}</a> · <a href="{TEAMS_STUDY}review-capacity.ipynb">{text('book')}</a> · <a href="{TEAMS_RAW}references/by-result/teams.ris">{text('cite')}</a></p>
</section>
"""


DISTINCT_FILE = 'Samadi-Distinct-Requests-1.0.zip'
DISTINCT_SOURCE = 'studies/ai-retry-cost/'


def distinct_figures(root, config):
    """Check all ways to repeat one of ten rows. Conflicting work types need a source check."""
    raw = (root / ROUTE / DISTINCT_FILE).read_bytes()
    require(sha256(raw).hexdigest() == config['distinctSha256'], 'Review the request ID archive')
    with ZipFile(io.BytesIO(raw)) as z:
        require(sorted(z.namelist()) == ['README.txt', 'Requests.html', 'handoffs.csv', 'request-pairs.csv'],
                'Check the request files')
        require(z.read('handoffs.csv') == (root / DISTINCT_SOURCE / 'handoffs.csv').read_bytes(),
                'Check the original handoffs')
        trials = list(csv.DictReader(io.StringIO(z.read('request-pairs.csv').decode())))
    fees = json.loads((root / DISTINCT_SOURCE / 'verified-retries.json').read_bytes())['assumptions']
    require(fees == dict(plan_usd=16, photo_usd=4, retry_fees_usd=75, distinct_fixes=10),
            'Review the prices')
    plan, photo, bill = (fees[k] for k in ('plan_usd', 'photo_usd', 'retry_fees_usd'))
    base = ['R%02d' % i for i in range(1, 11)]
    pairs = [(None, None)] + [(i, j) for i in range(10) for j in range(i+1, 10)]
    require(len(trials) == len(pairs), 'Check the report count')
    for n, (r, (i, j)) in enumerate(zip(trials, pairs)):
        codes = base.copy()
        if n:
            codes[j] = codes[i]
        require(r['run'] == 'T%02d' % n and r['plan_ids'].split() == codes[:3]
                and r['photo_ids'].split() == codes[3:] and int(r['fee_usd']) == bill
                and int(r['submitted']) == 10 and int(r['distinct_codes']) == len(set(codes)),
                'Check each request in the report')
        if n and i < 3 <= j:
            require(r['outcome'] == 'clarify' and r['avoided_usd'] == r['saved_usd'] == '',
                    'Stop on conflicting work types')
        else:
            amount = len(set(codes[:3])) * plan + len(set(codes[3:])) * photo
            kind = 'all_distinct' if not n else 'repeat_photo' if j >= 3 else 'repeat_plan'
            require(r['outcome'] == kind and int(r['avoided_usd']) == amount
                    and int(r['saved_usd']) == amount - bill, 'Recalculate savings')
    gross = 3*plan + 7*photo
    return dict(plan=plan, photo=photo, bill=bill, gain=gross-bill, value=gross-photo,
                plan_loss=bill-gross+plan, photo_loss=bill-gross+photo)


def distinct_section(root, config, lang, figures):
    target = SITE + LANG[lang] + DISTINCT_SOURCE
    page = Document((root / LANG[lang] / DISTINCT_SOURCE / 'index.html').read_text(encoding='utf-8'))
    require(len([s for s in page.tags('section') if s.get('id') == 'verified']) == 1
            and [node.get('href') for node in page.links('canonical')] == [target],
            'Review the destination for distinct fixes')
    words = config['languages'][lang]['distinct']
    digits = str.maketrans('0123456789', config['digits'][lang])

    def text(key):
        return escape(words[key].format(**figures).translate(digits), quote=False)

    return f"""<section id="distinct" aria-labelledby="distinct-question">
<h3 id="distinct-question">{text('heading')}</h3>
<p>{text('answer')}</p>
<p>{text('ask')}</p>
<details><summary>{text('reveal')}</summary>
<p>{text('proof')}</p></details>
<p>{text('rule')}</p>
<p><a href="{target}#verified">{text('link')}</a> · <a href="{SITE + ROUTE + DISTINCT_FILE}">{text('kit')}</a></p>
</section>
"""


def online(page, lang, config, example, handoff, teams, distinct):
    d = config['languages'][lang]
    path = SITE + ROUTE + PACKAGE
    download = f'<a href="{path}" download>{escape(d["download"])}</a>'
    page = page.replace('/' + ROUTE + 'screen.css', '/' + BASE + 'screen.css')
    page = re.sub(r'<script defer src="[^"]*screen\.js"></script>\n', '', page)
    page = page.replace("script-src 'self'", "script-src 'none'")
    start, body = page.split('<noscript>')
    start = start.replace(' ' + escape(d['privacy']), '')
    items = body.split('<div class="questions">')[1]
    items = re.sub(r'<div class="choice" hidden>.*?</div>\n', '', items, flags=re.S)
    require(items.lstrip().startswith('<section class="question" id="orders"'), 'Review question order')
    result = SITE + LANG[lang] + pilot.ROUTE + '#missing-results'
    more = (f'<p>{escape(d["bridge"])} <a href="{result}">{escape(d["link"])}</a> · '
            f'<a href="{pilot.CHECKER}">{escape(d["checker"])}</a></p>\n')
    market = SITE + LANG[lang] + 'tools/ai-use-by-technology/'
    more += f'<p><a href="{market}">{escape(d["technology"])}</a></p>\n'
    join_check = SITE + LANG[lang] + 'tools/ai-sql-join-check/'
    more += f'<p><a href="{join_check}">{escape(d["sqlCheck"])}</a></p>\n'
    items = items.replace('</section>', more + '</section>', 1)
    file_start = items.index('<section class="question" id="files"')
    file_end = items.index('</section>', file_start)
    items = items[:file_end] + example + items[file_end:]
    capacity = items.index('<section class="question" id="capacity"')
    pos = items.index('</section>', capacity)
    capacity_url = SITE + LANG[lang] + 'tools/ai-review-capacity/#example'
    handoff += f'<p><a href="{capacity_url}">{escape(d["reviewCapacity"])}</a></p>\n'
    budget = SITE + LANG[lang] + 'tools/ai-agent-review-budget/'
    handoff += f'<p>{escape(d["budgetIntro"])} <a href="{budget}">{escape(d["taskBudget"])}</a></p>\n'
    rates_url = SITE + LANG[lang] + 'tools/ai-tool-error-rate/'
    handoff += f'<p><a href="{rates_url}">{escape(d["toolRates"])}</a></p>\n'
    items = items[:pos] + handoff + team_section(config, lang, teams) + items[pos:]
    retry = items.index('<section class="question" id="retries"')
    pos = items.index('</section>', retry)
    items = items[:pos] + distinct + items[pos:]
    invoice = items.index('<section class="question" id="invoice"')
    pos = items.index('</section>', invoice)
    calculator = SITE + LANG[lang] + 'tools/ai-api-cost-calculator/'
    items = items[:pos] + f'<p><a href="{calculator}">{escape(d["monthlyFee"])}</a></p>\n' + items[pos:]
    supplier = d['supplier']
    compare = SITE + LANG[lang] + 'tools/compare-ai-models/#supplier'
    switch = (f'<p>{escape(supplier["teaser"])} '
              f'<a href="{compare}">{escape(supplier["link"])}</a></p>')
    search = items.index('<section class="question" id="search"')
    pos = items.index('</section>', search)
    depth = SITE + LANG[lang] + 'tools/rag-hit-rate/#calculator'
    items = items[:pos] + f'<p><a href="{depth}">{escape(d["ragDepth"])}</a></p>\n{switch}\n' + items[pos:]
    menu = ''.join(f'<li><a href="#{key}">{escape(d["items"][n][0])}</a></li>'
                   for n, (key, _, _, _) in enumerate(CHECKS))
    require('screen.js' not in start and '<select' not in items, 'Review static checklist')
    return start + f"""<div class="pair">
<div class="sheet"><h2>{escape(d['short'])}</h2><ol>{menu}</ol>
<p><a href="#teams">{escape(d['teams']['jump'])}</a></p></div>
<section class="summary"><h2>{escape(d['meeting'])}</h2>
<p>{escape(d['instructions'])}</p><p>{download}</p>\n<p><a href="{SITE + LANG[lang] + 'tools/business-ai-data/'}">{escape(d['finder'])}</a></p>
<p><a href="{SITE + LANG[lang] + 'tools/'}">{escape(d['toolsLink'])}</a></p>\n<p><a href="{SITE + LANG[lang] + 'tools/ai-inventory-check/'}">{escape(d['stock'])}</a></p></section>
</div>
<div class="explain">
""" + items


def outputs(root):
    config = json.loads((root / 'locales/pilot-checklist.json').read_text(encoding='utf-8'))
    values = facts(root, config)
    teams = team_example(root, config)
    figures = distinct_figures(root, config)
    assets = root / 'scripts/pilot'
    css = (assets / 'agenda.css').read_text(encoding='utf-8')
    js = (assets / 'agenda.js').read_text(encoding='utf-8')
    result = {}
    memory = io.BytesIO()
    with ZipFile(memory, 'w') as archive:
        for lang, prefix in LANG.items():
            raw = render(root, config, lang, values)
            item = ZipInfo('Checklist-' + lang + '.html', (2026, 12, 29, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            # This addition only changes the website. Retain the original offline meeting agenda.
            agenda = render(root, dict(config, modified=config['packageModified']), lang, values)
            archive.writestr(item, offline(agenda, css, js).encode('utf-8'))
            result[prefix + ROUTE + 'index.html'] = online(
                raw, lang, config, document_example(root, config, lang), handoff_example(root, config, lang), teams,
                distinct_section(root, config, lang, figures)
            ).encode('utf-8')
    result[ROUTE + PACKAGE] = memory.getvalue()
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
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
        else:
            require(dest.read_bytes() == content, 'Stale pilot checklist ' + path)
    print('Checked three pilot checklists, seven study tables and the review team comparison.')
