"""Build the three business AI tool guides with locally verified destinations."""
import argparse
import csv
import hashlib
import io
from zipfile import ZipFile
from xml.etree import ElementTree
from html import escape
import json
from pathlib import Path
import re
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/'
TEMPLATE = 'tools/ai-document-sample/'


def require(test, message):
    if not test:
        raise ValueError(message)


def offer(record, per_minute, requests):
    """Use whole cents throughout the printed example."""
    tries, price, minutes, accepted = record
    require(all(type(v) is int and v > 0 for v in [*record, per_minute, requests])
            and accepted <= requests <= tries, 'Invalid example counts')
    total = tries * price + minutes * per_minute
    unit, remainder = divmod(total, accepted)
    require(not remainder, 'This example quotes exact whole cents')
    return dict(tries=tries, price=price, minutes=minutes, ok=accepted, total=total, unit=unit)


def entries(root, config, lang):
    rows = []
    labels = config['languages'][lang]['items']
    expected = sum(map(len, config['groups'].values()))
    require(len(labels) == expected, 'Provide one label and question per destination')
    items = iter(labels)
    for area, names in config['groups'].items():
        for key in names:
            parent = 'studies/' if key == 'ai-document-accuracy' else 'tools/'
            slug = config['exceptions'].get(lang, {}).get(key, key)
            path = LANG[lang] + parent + slug + '/'
            url = SITE + path
            file = root / path / 'index.html'
            require(file.is_file() and file.resolve().is_relative_to(root), path)
            doc = Document(file.read_text(encoding='utf-8'))
            links = [node.get('href') for node in doc.tags('link') if node.get('rel') == 'canonical']
            require(links == [url] and doc.tags('html')[0].get('lang') == lang, url)
            label, hint = next(items)
            rows.append((area, url, label, hint))
    require(len(rows) == len({row[1] for row in rows}) == expected,
            'Each question needs a distinct destination')
    return rows


def example(config, lang):
    d = config['languages'][lang]
    case = config['case']
    a, b = [offer(v, case['minuteCents'], case['requests']) for v in case['offers']]
    require(a['price'] < b['price'] and a['unit'] > b['unit'] and a['ok'] == b['ok'] + 1,
            'Review the trade-off in the copy')
    table = str.maketrans('0123456789', config['digits'][lang])

    def line(key, **kwargs):
        return escape(d[key].format(**kwargs).translate(table), quote=False)

    parts = [line('lead', minute=case['minuteCents'], count=case['requests'])]
    for name, result in zip({'en': 'AB', 'fa': ['الف', 'ب'], 'ar': 'أب'}[lang], [a, b]):
        parts.append(line('offer', plan=name, **result))
    parts.append(line('answer', a=a['unit'], b=b['unit']))
    return ''.join(f'<p>{part}</p>\n' for part in parts)


def finish_bounds(case, low, high):
    """Price A minus B after finishing the same requests, for every feasible overlap."""
    require(type(low) is int and type(high) is int and 0 <= low <= high, 'Invalid finishing prices')
    total = case['requests']
    a, b = [offer(v, case['minuteCents'], total) for v in case['offers']]
    lower = max(0, a['ok'] + b['ok'] - total)
    upper = min(a['ok'], b['ok'])
    difference = a['total'] - b['total']
    for shared in range(upper, lower - 1, -1):
        extra_a, extra_b = b['ok'] - shared, a['ok'] - shared
        yield (shared, extra_b, extra_a, total - shared - extra_a - extra_b,
               difference + extra_a * low - extra_b * high,
               difference + extra_a * high - extra_b * low)


def completion(root, config, lang):
    spec = config['finish']
    files = root / ROUTE / spec['archive']
    require(files.resolve().parent == root / ROUTE and
            hashlib.sha256(files.read_bytes()).hexdigest() == spec['sha256'],
            'Verify the completion calculator and all three translations')
    bounds = list(finish_bounds(config['case'], spec['floorCents'], spec['ceilingCents']))
    require(len(bounds) == 25 and bounds[:2] == [(75, 1, 0, 24, -120, -20), (74, 2, 1, 23, -220, 80)]
            and bounds[-1] == (51, 25, 24, 0, -2520, 2380), 'Review completion cost copy')
    with ZipFile(files) as bundle:
        require(set(bundle.namelist()) == {'English.html', 'فارسی.html', 'العربية.html',
                                           'completion.py', 'test_completion.py', 'overlap.csv'},
                'Check the completion download')
        rows = csv.DictReader(io.StringIO(bundle.read('overlap.csv').decode('ascii')))
        keys = ('shared_at_bounds', 'only_a', 'only_b', 'neither',
                'min_a_minus_b_cents', 'max_a_minus_b_cents')
        require([tuple(int(row[k]) for k in keys) for row in rows] == bounds,
                'Reconcile the 25 finishing costs before publishing')
    d = config['languages'][lang]
    e = lambda name: escape(d[name], quote=False)
    link = lambda name, url: f'<a href="{escape(url)}">{e(name)}</a>'
    retry = SITE + LANG[lang] + 'studies/ai-retry-cost/#routing'
    return f'''<section id="finish"><h2>{e('finish')}</h2>
<p>{e('scenario')}</p>
<p>{e('nested')}</p>
<p>{e('mixed')}</p>
<p>{e('missing')}</p>
<p>{e('action')}</p>
<p>{link('download', SITE + ROUTE + spec['archive'])}</p>
<p class="note">{e('unpack')}</p>
<p>{link('route', retry)} · {link('caseLink', spec['guides'][lang])}</p></section>'''


def same_score(rows):
    """Enumerate all possible sets of replacement misses with the same score."""
    from itertools import combinations
    require(len(rows) == 12 and [r[0] for r in rows] == list(range(1, 13)), 'Expected 12 unique case IDs in order')
    require(all(all(type(v) is int for v in row) and len(row) == 4 and
                row[1] in (0, 1) and row[2] in (0, 1) and row[3] >= 0 for row in rows), 'Invalid example')
    first = {n for n, a, b, cost in rows if not a}
    second = {n for n, a, b, cost in rows if not b}
    require(len(first) == len(second) == 3, 'Use two models with three errors each')
    prices = {n: cost for n, a, b, cost in rows}

    def bill(missed):
        return sum(prices[n] for n in missed)

    a, b = bill(first), bill(second)
    outcomes = [bill(ids) for ids in combinations(prices, len(second))]
    return dict(correct=len(rows) - len(first), total=len(rows), accuracy=100 * (len(rows) - len(first)) // len(rows),
                fixed=len(first - second), lost=len(second - first), first=a, second=b, extra=b - a,
                possibilities=len(outcomes), cheaper=sum(v < a for v in outcomes), tied=outcomes.count(a),
                dearer=sum(v > a for v in outcomes))


def score_section(root, config, lang):
    spec = config['sameScore']
    path = root / ROUTE / spec['cases']
    require(path.resolve().parent == root / ROUTE and hashlib.sha256(path.read_bytes()).hexdigest() == spec['digest'],
            'Review the case costs before publishing')
    data = csv.reader(io.StringIO(path.read_text(encoding='utf-8')))
    require(next(data) == ['case_id', 'first_correct', 'replacement_correct', 'correction_usd'], 'Review case columns')
    values = same_score([list(map(int, row)) for row in data])
    require(values == dict(correct=9, total=12, accuracy=75, fixed=2, lost=2, first=16, second=90, extra=74,
                           possibilities=220, cheaper=84, tied=36, dearer=100), 'Check the tied-score example')
    copy = config['languages'][lang]['sameScore']
    digits = str.maketrans('0123456789', config['digits'][lang])

    def line(key):
        return escape(copy[key].format(**values).translate(digits), quote=False)

    targets = [SITE + ROUTE + spec['cases'], SITE + LANG[lang] + 'studies/ai-vendor-scorecard/#score-changes',
               spec['download']]
    links = [f'<a href="{escape(url)}">{line(label)}</a>' for url, label in
             zip(targets, ['data', 'trial', 'finder'], strict=True)]
    return (f'<section id="same-score"><h2>{line("title")}</h2>\n'
            f'<p>{line("answer")}</p>\n<p>{line("cases")}</p>\n<p>{line("counts")}</p>\n'
            f'<p>{line("action")}</p>\n<p>{links[0]} · {links[1]}</p>\n'
            f'<p class="note">{links[2]} · {line("use")}</p></section>\n')


def cost_by_task(rows, configuration):
    """Check all four-run orders, then return the example in its recorded order."""
    from decimal import Decimal, ROUND_HALF_UP
    from itertools import permutations

    def unit(n, d):
        return str((Decimal(n) / d).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

    orders = {'-'.join(p) for p in permutations('1234')}
    groups = {}
    for row in rows:
        key, order = row['configuration'], row['run_order']
        group = groups.setdefault(key, {})
        require(order in orders and order not in group, 'Unknown or duplicate run order')
        total, passes, distinct, missed = (int(row[k]) for k in (
            'tasks', 'successful_runs', 'tasks_ever_passed', 'tasks_never_passed'))
        steps = [int(row[f'first_pass_step{j}']) for j in range(1, 5)]
        require(total == 114 and min(steps) >= 0 and 0 < distinct == sum(steps) <= total
                and missed == total - distinct and distinct <= passes <= distinct * 4,
                'Review the task and run counts')
        runs = total * 4
        stop = sum(i * n for i, n in enumerate(steps, 1)) + 4 * missed
        require(int(row['all_runs']) == runs and int(row['stop_at_first_pass_runs']) == stop
                and row['unit_cost_usd'] == '1', 'Count every attempt up to the stopping point')
        require(row['all_runs_usd_per_successful_run'] == unit(runs, passes)
                and row['all_runs_usd_per_task_ever_passed'] == unit(runs, distinct)
                and row['stop_at_first_pass_usd_per_task_ever_passed'] == unit(stop, distinct),
                'Review the unit prices')
        group[order] = (passes, distinct, stop)
    require(len(groups) == 4 and configuration in groups, 'Review configurations')
    for group in groups.values():
        require(set(group) == orders and len({v[:2] for v in group.values()}) == 1,
                'Every order should cover the same tasks and scores')
    sample = groups[configuration]
    successes, distinct, paid = sample['1-2-3-4']
    totals = [v[2] for v in sample.values()]
    return dict(passes=successes, tasks=distinct, missed=114 - distinct, paid=paid, runs=456, low=min(totals), high=max(totals),
                perRun=unit(456, successes), perTask=unit(456, distinct), perStop=unit(paid, distinct),
                orders=len(totals), attempts=len(rows))


def repeat_section(root, config, lang):
    spec = config['repeatCost']
    path = root / ROUTE / spec['file']
    require(path.name == 'ai-repeat-cost.csv' and path.resolve().parent == root / ROUTE
            and hashlib.sha256(path.read_bytes()).hexdigest() == spec['digest'],
            'Review the replay evidence before publication')
    with path.open(encoding='utf-8', newline='') as handle:
        summary = cost_by_task(list(csv.DictReader(handle)), spec['configuration'])
    require(summary == dict(passes=156, tasks=57, missed=57, paid=311, runs=456, low=310, high=321,
                            perRun='2.92', perTask='8.00', perStop='5.46', orders=24, attempts=96),
            'Review the selected configuration and accompanying explanation')
    copy = config['languages'][lang]['repeatCost']
    digits = str.maketrans('0123456789.', config['digits'][lang] + ('.' if lang == 'en' else '٫'))
    values = {k: str(v).translate(digits) for k, v in summary.items()}

    def line(key):
        return escape(copy[key].format(**values), quote=False)

    targets = [SITE + ROUTE + spec['file'], spec['patterns'], spec['paper'],
               spec['guide'] + ('README.md' if lang == 'en' else f'README.{lang}.md'),
               SITE + LANG[lang] + 'studies/business-ai/#cost']
    links = [f'<a href="{escape(href)}">{line(key)}</a>' for key, href in
             zip(('data', 'source', 'credit', 'guide', 'review'), targets, strict=True)]
    return (f'<section id="cost-per-task"><h2>{line("title")}</h2>\n'
            f'<p>{line("answer")}</p>\n<p>{line("example")}</p>\n'
            f'<p>{line("stop")}</p>\n<p>{line("limit")}</p>\n'
            f'<p>{links[0]} · {links[1]} · {links[2]}</p>\n'
            f'<p>{links[3]} · {links[4]}</p></section>\n')


def render(root, config, lang):
    here = SITE + LANG[lang]
    url = here + ROUTE
    d = config['languages'][lang]
    e = lambda key: escape(d[key], quote=False)
    rows = entries(root, config, lang)
    template = (root / LANG[lang] / TEMPLATE / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review the guide template')
    pre = pre.replace(TEMPLATE, ROUTE)
    author, = Document(pre).meta('author')
    title = d['title'] + ' | ' + author
    require(author == d['name'] and len(title) <= 60 and 120 <= len(d['desc']) <= 160, title)
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    old, crumb = meta['@graph']
    require(old['url'] == url, 'Guide canonical')
    pre = pre.replace(escape(old['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), escape(title))
    last = crumb['itemListElement'][-1]
    extra = extra.replace(escape(last['name']), e('short'))
    last['name'] = d['short']
    page = {k: old[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    page.update({'@type': 'CollectionPage', '@id': url + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['modified'], 'breadcrumb': {'@id': crumb['@id']},
                 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows),
                                'itemListElement': [
                                    {'@type': 'ListItem', 'position': i, 'url': href, 'name': label}
                                    for i, (_, href, label, _) in enumerate(rows, 1)]}})
    if lang == 'en':
        page['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        page['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = page
    graph = json.dumps(meta, indent=2, ensure_ascii=False).replace('<', r'\u003c')
    sections, menu = [], []
    for key, label in zip(config['groups'], d['headings'], strict=True):
        menu.append(f'<li><a href="#{key}">{escape(label)}</a></li>')
        parts = [f'<section id="{key}"><h2>{escape(label)}</h2>']
        for area, href, name, hint in rows:
            if area == key:
                parts.append(f'<p><strong><a href="{href}">{escape(name)}</a></strong> · {escape(hint)}</p>')
                if href == here + 'tools/ai-support-retest/':
                    study = here + 'studies/ai-vendor-scorecard/#fourth-check'
                    parts.append(f'<p><a href="{study}">{e("fourthLink")}</a></p>')
        if key == 'trial':
            checks = d['teams']
            checklist = here + 'tools/ai-pilot-checklist/'
            parts.append(f'<p>{escape(checks["route"])} · '
                         f'<a href="{checklist}#orders">{escape(checks["missing"])}</a> · '
                         f'<a href="{checklist}#teams">{escape(checks["queues"])}</a></p>')
        if key == 'cost':
            parts.append(f'<p class="note">{e("method")}</p>')
            overtime = d['overtime']
            parts.append(f'<p>{escape(overtime["teaser"])} '
                         f'<a href="{here}studies/ai-time-savings/#overtime">{escape(overtime["link"])}</a></p>')
        sections.append('\n'.join(parts) + '</section>\n')
        if key == 'cost':
            sections.append(repeat_section(root, config, lang))
            sections.append(completion(root, config, lang))
    menu.append(f'<li><a href="#same-score">{escape(d["sameScore"]["jump"])}</a></li>')
    menu.append(f'<li><a href="#cost-per-task">{escape(d["repeatCost"]["jump"])}</a></li>')
    sections.insert(0, score_section(root, config, lang))
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('intro')}</p>
<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e('credit')}</p>
</div>
<div class="pair">
<section class="sheet"><h2>{e('menu')}</h2>
<ol>{''.join(menu)}</ol>
<p><a href="{rows[0][1]}">{e('tryit')}</a></p></section>
<section class="summary" id="example"><h2>{e('case')}</h2>
{example(config, lang)}<p><a href="#finish">{e('jump')}</a></p></section></div>
<div class="explain">
{''.join(sections)}</div>
</div>
""" + mark + tail


def check_coverage(root, config):
    """Check shared public tool directories without linking drafts or guessing translations."""
    sitemap = ElementTree.parse(root / 'sitemap.xml')
    published = {entry.text for entry in sitemap.findall('{*}url/{*}loc') if entry.text}
    coverage = []
    for lang, prefix in LANG.items():
        localized = config['exceptions'].get(lang, {})
        mapping = {alias: key for key, alias in localized.items()}
        require(len(mapping) == len(localized), 'Ambiguous translated tool slug')
        start = SITE + prefix + 'tools/'
        available = set()
        for path in published:
            if not path.startswith(start) or not path.endswith('/'):
                continue
            slug = path[len(start):-1]
            if not slug or '/' in slug:
                continue
            available.add(mapping.get(slug, slug))
        require(available, 'Missing tool routes for ' + lang)
        coverage.append(available)
    common = set.intersection(*coverage)
    listed = {key for group in config['groups'].values() for key in group}
    missing = common - listed
    require(not missing, 'Review unlisted shared tools: ' + ', '.join(sorted(missing)))


def outputs(root):
    config = json.loads((root / 'locales/evaluation-tools.json').read_text(encoding='utf-8'))
    check_coverage(root, config)
    return {p + ROUTE + 'index.html': render(root, config, lang) for lang, p in LANG.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    guides = outputs(ROOT)
    count = 0
    for path, content in guides.items():
        page = json.loads(Document(content).tags('script')[0].content())['@graph'][0]
        count += page['mainEntity']['numberOfItems']
        if args.write:
            (ROOT / path).write_text(content, encoding='utf-8')
        else:
            require((ROOT / path).read_bytes() == content.encode(), 'Stale guide ' + path)
    print(f'Checked {count} localized destinations across {len(guides)} guides.')
