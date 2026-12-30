"""Rebuild three AI time savings pages and references from the verified billing examples."""
import argparse
import csv
import hashlib
from html import escape, unescape
import json
from pathlib import Path
from study_citations import with_citation, without_citation
import re
from build_sector_briefs import table

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://a-samadi.com/'
LOCALES = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ORIGINAL = 'studies/ai-property-id-search/'
SLUG = 'ai-time-savings'
ROUTE = 'studies/' + SLUG + '/'
REPORT = 'https://www.gov.uk/government/publications/microsoft-365-copilot-experiment-cross-government-findings-report/microsoft-365-copilot-experiment-cross-government-findings-report-html#time-savings'
FRAMEWORK = 'https://www.gov.uk/government/publications/the-government-efficiency-framework/the-government-efficiency-framework--2#efficiency-categories'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def counts(root, meta):
    from io import StringIO
    from zipfile import ZipFile

    summary = root / ROUTE / 'schedules.csv'
    archive = root / ROUTE / 'Samadi-AI-Invoices-1.0.zip'
    for path in (summary, archive):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == meta['hashes'][path.name],
                'Recheck the schedules, prices and calculator before revising the results')
    with ZipFile(archive) as z:
        require(z.read(summary.name) == summary.read_bytes(), 'Two different schedules')
    rows = list(csv.DictReader(StringIO(summary.read_text(encoding='utf-8'))))
    require(len(rows) == 20, 'One month per possible daily charge reduction')
    for k, row in enumerate(rows, 1):
        times = [int(row['first_day'])] + [86] * int(row['other_days_at_86']) + [87] * int(row['other_days_at_87'])
        require(times == [66 + k] + [86] * (k - 1) + [87] * (20 - k), 'Recheck days')
        after = [x - 26 for x in times]
        blocks = lambda minute: (minute + 29) // 30
        before_count = sum(map(blocks, times))
        after_count = sum(map(blocks, after))
        net = (before_count - after_count) * 1500 - 15000
        pooled = (blocks(sum(times)) - blocks(sum(after))) * 1500 - 15000
        expected = dict(mode='day', days=20, minutes_before=1720, minutes_after=1200,
                        blocks_before=60, blocks_after=60 - k, blocks_removed=k,
                        bill_before_cents=90000, bill_after_cents=after_count * 1500,
                        monthly_cents=15000, net_cents=net, setup_cents=30000,
                        first_month_cents=net - 30000,
                        recovery_months=(30000 + net - 1) // net if net > 0 else '',
                        pooled_net_cents=12000, pooled_months=3)
        require((sum(times), sum(after), before_count, after_count, pooled)
                == (1720, 1200, 60, 60 - k, 12000), 'Recheck invoice arithmetic')
        require(all(row[key] == str(value) for key, value in expected.items()), 'Recheck exports')
    return rows




def review_batches(root, meta):
    """Check all paired totals and all four trials of each archived configuration."""
    from io import StringIO

    raw = (root / 'scripts/fixtures/order-review-summary.csv').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == meta['review_sha256'], 'Review workload source')
    items = list(csv.DictReader(StringIO(raw.decode('utf-8'))))
    agents = sorted({r['agent'] for r in items})
    require(len(agents) == 4 and len(items) == 60, 'Review workload sample')
    data = {(r['agent'], r['trial'], r['result']): r for r in items}
    trials = ('1', '2', '3', '4')
    scores = ('all', 'pass', 'fail')
    expected = {(a, t, s) for a in agents for t in ('all', *trials) for s in scores}
    require(set(data) == expected, 'Review workload groups')
    columns = ('runs', 'active', 'orders', 'order_actions', 'requests')
    values = []
    for agent in agents:
        for score in scores:
            for column in columns:
                total = int(data[agent, 'all', score][column])
                require(total == sum(int(data[agent, t, score][column]) for t in trials),
                        'Review trial sums')
        for trial in trials:
            all_runs, passed, failed = (data[agent, trial, k] for k in scores)
            for column in columns:
                require(int(all_runs[column]) == int(passed[column]) + int(failed[column]),
                        'Review outcome sums')
            for row in (all_runs, passed, failed):
                size, active, orders, kinds, requests = (int(row[k]) for k in columns)
                require(0 <= active <= size and active <= orders <= kinds <= requests,
                        'Review workload units')
            require(int(all_runs['runs']) == 114, 'Review retail batch size')
            values.append([int(r[key]) for r, key in (
                (all_runs, 'active'), (all_runs, 'orders'), (all_runs, 'requests'),
                (passed, 'requests'))])
    result = [(min(group), max(group), sum(n <= 120 for n in group))
              for group in zip(*values, strict=True)]
    require(result == [(95, 106, 16), (136, 159, 0), (152, 190, 0), (104, 139, 8)],
            'Recheck the two-hour example before publication')
    return result


def review_example(root, meta, lang):
    data = review_batches(root, meta)
    d = meta['languages'][lang]['reviews']
    digits = str.maketrans('0123456789', meta['digits'][lang])
    fmt = lambda n: str(n).translate(digits)
    values = dict(batches=fmt(data[0][2]), runs=fmt(114), passed=fmt(data[3][2]))
    separator = {'en': '–', 'fa': ' تا ', 'ar': ' إلى '}[lang]
    rows = [(label, fmt(lo) + separator + fmt(hi), fmt(n))
            for label, (lo, hi, n) in zip(d['labels'], data, strict=True)]
    grid = table(d['title'], d['headings'], rows)
    suffix = 'README.md' if lang == 'en' else 'README.' + lang + '.md'
    guide = ('https://github.com/ahmadreza-smdi/ai-decision-check/'
             'blob/approval-workload-v1.0.0/approvals/' + suffix)
    study = ('https://github.com/sierra-research/tau2-bench/tree/'
             '9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final')
    check = HOST + LOCALES[lang] + 'tools/ai-review-capacity/#example'
    link = escape(meta['languages'][lang]['reviewCapacity'])
    return (f'<section class="narrow" id="review-time"><h2>{escape(d["question"])}</h2>\n'
            f'<p>{escape(d["lead"].format(**values), quote=False)}</p>\n{grid}\n'
            f'<p>{escape(d["explanation"].format(**values), quote=False)}</p>\n'
            f'<p><a href="{guide}">{escape(d["guide"])}</a> · '
            f'<a href="{study}">{escape(d["source"])}</a></p>\n'
            f'<p><a href="{check}">{link}</a></p></section>')


def order_audit(count, failed, flagged, overlap):
    """Count each run once when the failure and error queues overlap."""
    require(all(type(v) is int and v >= 0 for v in (count, failed, flagged, overlap)),
            'Review counts must be nonnegative integers')
    require(overlap <= min(failed, flagged) and failed + flagged - overlap <= count,
            'Inconsistent review overlap')
    return dict(total=count, fail=failed, flags=flagged, both=overlap,
                union=failed + flagged - overlap, missed=flagged - overlap)


def error_budget(root, meta):
    """Use only the three pooled rows. Model and round subtotals overlap."""
    from io import StringIO
    raw = (root / 'scripts/fixtures/order-tool-errors.csv').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == meta['error_sha256'], 'Order error source changed')
    rows = [r for r in csv.DictReader(StringIO(raw.decode('utf-8')))
            if r['agent'] == r['trial'] == 'all']
    require(sorted(r['result'] for r in rows) == ['all', 'fail', 'pass'],
            'Expected one pooled row per result')
    pairs = {r['result']: (int(r['runs']), int(r['with_errors'])) for r in rows}
    require(all(a + b == t for a, b, t in zip(pairs['pass'], pairs['fail'], pairs['all'])),
            'Recheck the pass and failure counts')
    n, flags = pairs['all']
    failed, overlap = pairs['fail']
    return order_audit(n, failed, flags, overlap)


def error_example(root, meta, lang):
    data = error_budget(root, meta)
    d = meta['languages'][lang]['errors']
    digits = str.maketrans('0123456789', meta['digits'][lang])
    fmt = lambda n: str(n).translate(digits)
    values = {k: fmt(v) for k, v in data.items()}
    text = lambda k: escape(d[k].format(**values), quote=False)
    grid = table(d['title'].format(**values), d['headings'],
                 [(label, values[a], values[b]) for label, (a, b) in zip(
                     d['labels'], [('fail', 'both'), ('flags', 'flags'), ('union', 'flags')],
                     strict=True)])
    suffix = 'README.md' if lang == 'en' else 'README.' + lang + '.md'
    repo = 'https://github.com/ahmadreza-smdi/ai-decision-check/'
    guide = repo + 'blob/tool-errors-v1.0.0/tool-errors/' + suffix
    source = repo + 'releases/tag/tool-errors-v1.0.0'
    rates = HOST + LOCALES[lang] + 'tools/ai-tool-error-rate/'
    return (f'<section class="narrow" id="tool-errors"><h2>{text("question")}</h2>\n'
            f'<p>{text("lead")}</p>\n{grid}\n<p>{text("explanation")}</p>\n'
            f'<p><a href="{guide}">{text("guide")}</a> · '
            f'<a href="{source}">{text("source")}</a></p>\n'
            f'<p><a href="{rates}">{text("rates")}</a></p></section>')


def overtime_rows(root, meta):
    """Compare equal amounts of work with separate deadlines and unchanged salaries."""
    from io import StringIO
    from zipfile import ZipFile

    source = root / ROUTE / 'overtime.csv'
    archive = root / ROUTE / 'Samadi-AI-Overtime-1.0.zip'
    for f in (source, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Recheck the overtime package')
    with ZipFile(archive) as kit:
        require(sorted(kit.namelist()) == ['Samadi-AI-Overtime.html', source.name]
                and kit.testzip() is None and kit.read(source.name) == source.read_bytes(),
                'Check the bundled overtime example')
    rows = list(csv.DictReader(StringIO(source.read_text(encoding='utf-8'))))
    require(len(rows) == 7, 'Expected seven two-day examples')
    result = []
    for first, row in enumerate(rows, 5):
        second = 16 - first
        hours = sum(max(0, day - 8) for day in (first, second))
        total = hours * 40 + 30
        expected = dict(day_1_hours=first, day_2_hours=second, covered_hours_per_day=8,
                        before_day_1_hours=9, before_day_2_hours=9, extra_hour_usd=40,
                        ai_fee_usd=30, overtime_hours_before=2, overtime_hours_after=hours,
                        cost_before_usd=80, cost_after_usd=total, saved_usd=80 - total)
        require(row == {k: str(v) for k, v in expected.items()}, 'Check overtime arithmetic')
        result.append((first, second, hours, total))
    return result


def overtime_example(root, meta, lang):
    d = meta['languages'][lang]['overtime']
    e = lambda k: escape(d[k], quote=False)
    digits = str.maketrans('0123456789', meta['digits'][lang])
    data = [(str(i).translate(digits) for i in row) for row in overtime_rows(root, meta)[:4]]
    grid = table(d['caption'], d['columns'].split('~'), data)
    return (f'<section class="narrow" id="overtime"><h2>{e("question")}</h2>\n'
            f'<p>{e("answer")}</p>\n<p>{e("terms")}</p>\n{grid}\n'
            f'<p>{e("compare")}</p>\n<p>{e("rule")}</p>\n<p>{e("limit")}</p>\n'
            f'<p><a href="{HOST + ROUTE}overtime.csv">{e("data")}</a> · '
            f'<a href="{HOST + ROUTE}Samadi-AI-Overtime-1.0.zip">{e("kit")}</a></p>\n'
            f'<p>{e("open")}</p></section>')


def render(root, meta, lang, rows):
    here = HOST + LOCALES[lang]
    url = here + ROUTE
    d = meta['languages'][lang]
    number = lambda n: str(n).translate(str.maketrans('0123456789', meta['digits'][lang]))
    template = (root / LOCALES[lang] / ORIGINAL / 'index.html').read_text(encoding='utf8')
    template = without_citation(template)
    pre = template.split('<main id="main">', 1)[0]
    end = template[template.index('<!-- follow-subscribe:start -->'):]
    byline = template.split('<p class="by">', 1)[1].split('</p>', 1)[0]
    old = re.search(r'<title>(.*?)</title>', pre)[1]
    description = re.search(r'<meta name="description" content="([^"]+)">', pre)[1]
    author = unescape(old.split(' | ')[-1])
    title = d['title'] + ' | ' + author
    require(len(title) <= 60 and 120 <= len(d['desc']) <= 160 and author in d['desc'],
            'Review search preview for ' + lang)
    graphs = re.findall(r'<script type="application/ld\+json">(.*?)</script>', pre, re.S)
    graph = json.loads(graphs[0].replace(ORIGINAL, ROUTE))
    page, dataset, trail = graph['@graph']
    page.pop('hasPart', None)  # Companion work belongs to the source study only.
    page.update(name=title, description=d['desc'], datePublished=meta['published'],
                dateModified=meta['modified'])
    trail['itemListElement'][-1].update(name=d['name'])
    downloads = [dict({'@type': 'DataDownload'}, name=d[label],
                      contentUrl=HOST + ROUTE + file, encodingFormat=mime)
                 for label, file, mime in [('data', 'schedules.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-AI-Invoices-1.0.zip', 'application/zip')]]
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[REPORT],
                   distribution=downloads)
    pre = pre.replace(graphs[0], json.dumps(graph, indent=2, ensure_ascii=False)).replace(ORIGINAL, ROUTE)
    require(pre.count(old) == pre.count(description) == 3, 'Review the share previews')
    pre = pre.replace(old, escape(title)).replace(description, escape(d['desc']))
    pre = re.sub(r'<span aria-current="page">[^<]+</span>', '<span aria-current="page">' +
                 escape(d['name']) + '</span>', pre)
    profile = here + 'about.html'
    if '<link rel="author"' not in pre:
        mark = '<meta name="author" content="' + escape(author) + '">'
        pre = pre.replace(mark, mark + '<link rel="author" href="' + profile +
                          '" hreflang="' + lang + '" title="' + escape(author) + '">')
    require(profile in byline and pre.count('<link rel="author"') == 1 and
            '<link rel="author" href="' + profile + '"' in pre and ORIGINAL not in pre,
            'Verify the author, template and canonical')
    e = lambda key: escape(d[key], quote=False)
    link = lambda address, label: '<a href="' + escape(address) + '">' + escape(d[label]) + '</a>'
    anchors = ' '.join(link('#' + target, label) for target, label in
                       [('results', 'cta'), ('next', 'try'), ('cite', 'cite')])

    anchors += ' <a href="#overtime">' + escape(d['overtime']['jump']) + '</a>'
    pair = [rows[-1], rows[0]]
    def money(amount):
        require(int(amount) % 100 == 0, 'Review whole dollar display')
        return number(int(amount) // 100)
    preview = table(d['caption'], d['labels'].split('~'), [
        (d[name], money(r['bill_before_cents']),
         money(int(r['bill_after_cents']) + int(r['monthly_cents'])))
        for name, r in zip(('a', 'b'), pair)])
    notes = d['items'].split('~')
    fields = ['minutes_before', 'minutes_after', 'blocks_before', 'blocks_after',
              'bill_after_cents', 'monthly_cents']
    require(len(notes) == len(fields), 'Recheck invoice labels')
    results = table(d['total'], d['columns'].split('~'), [
        (label, *((money if key.endswith('_cents') else number)(r[key]) for r in pair))
        for label, key in zip(notes, fields)])
    recovery = table(d['strip'], d['keys'].split('~'), [
        (number(r['blocks_removed']), money(r['net_cents']),
         number(r['recovery_months']) if r['recovery_months'] else d['never'])
        for r in (rows[9], rows[10], rows[-1])])
    calculator = 'compare-ai-offers/' if lang == 'ar' else 'ai-agent-cost-calculator/'


    filename = 'samadi-' + SLUG + '-' + lang + '.ris'
    article = f"""<main id="main"><article>
<div class="hero"><div class="wrap">
<div><div class="eyebrow">{e('kicker')}</div>
<h1>{e('head')}</h1>
<p class="intro">{e('lead')}</p>
<div class="actions">{anchors}</div>
<p class="by">{byline}</p></div>
<figure>{preview}
<p>{e('hint')}</p></figure></div></div>
<div class="wrap">
<section class="block" id="results"><div><h2>{e('first')}</h2>
<p>{e('body')}</p>
<p>{e('schedule')}</p>
</div><figure>{results}<p>{e('read')}</p></figure></section>
<section class="narrow" id="recovery"><h2>{e('how')}</h2>
<p>{e('explain')}</p>
{recovery}
<p>{e('loss')}</p>
<h3>{e('pooled')}</h3>
<p>{e('pool')}</p></section>
<section class="narrow" id="next"><h2>{e('decision')}</h2>
<p>{e('advice')}</p>
<p>{e('limit')}</p>
<p>{link(HOST+ROUTE+'Samadi-AI-Invoices-1.0.zip','rebuild')}</p>
<p>{e('unzip')}</p></section>
{overtime_example(root, meta, lang)}
{review_example(root, meta, lang)}
{error_example(root, meta, lang)}
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'schedules.csv', 'data')}</p>
<details><summary>{e('why')}</summary>
<p>{e('proof')}</p>
<p>{e('formula')}</p></details>
<p>{e('basis')} {link(REPORT,'src')}</p>
<p>{e('cash')} {link(FRAMEWORK,'terms')}.</p>


<p>{e('warning')}</p>
<h3 id="cite">{e('cite')}</h3>
<p>{escape(author)} ({number(2026)}). {link(url,'title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{e('finishPrompt')} {link(here+'studies/ai-cost-per-resolution/#finish','finishLink')}</p>
<p>{link(here+'tools/'+calculator,'cost')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/time-savings.json').read_text(encoding='utf-8'))
    rows = counts(root, meta)
    out = {}
    for lang, prefix in LOCALES.items():
        page, name, reference = render(root, meta, lang, rows)
        out[prefix + ROUTE + 'index.html'] = page
        out[prefix + ROUTE + name] = reference
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    pages = outputs(ROOT)
    for path, content in pages.items():
        dest = ROOT / path
        require(dest.resolve() == dest, 'Unexpected symlink')
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content.encode('utf-8'))
        elif not dest.is_file() or dest.read_bytes() != content.encode('utf-8'):
            raise SystemExit('Stale time savings study file ' + path)
    print(f'Checked {len(pages)} time savings study files.')
