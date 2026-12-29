"""Generate AI support cost comparisons from a fictional paired issue log."""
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
SLUG = 'ai-cost-per-resolution'
ROUTE = 'studies/' + SLUG + '/'
REPORT = 'https://support.zendesk.com/hc/en-us/articles/8263915942938-About-the-ticket-lifecycle-and-ticket-statuses'
FRAMEWORK = 'https://blog.worksi.ai/ai-support-cost-per-resolved-ticket'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_completion(root, meta, pairs, group):
    """Regenerate the completion table from the endpoint and all seven assignments."""
    from io import StringIO
    from zipfile import ZipFile

    base = root / ROUTE
    name = 'seven-quotes.csv'
    archive = 'Samadi-Finish-Tickets-1.0.zip'
    for asset in (name, archive):
        require(hashlib.sha256((base / asset).read_bytes()).hexdigest() == meta['hashes'][asset],
                'Recheck finish costs for ' + asset)
    raw = (base / name).read_bytes()
    with ZipFile(base / archive) as kit:
        require(sorted(kit.namelist()) == sorted([
            name, 'README.md', 'Compare.html', 'tickets.csv', 'completion.py', 'test_completion.py'
        ]) and kit.read(name) == raw and kit.read('tickets.csv') == (base / 'tickets.csv').read_bytes(),
                'Check study files against the offline calculator')

    a, b = [{key for (plan, key), r in pairs.items()
             if plan == p and group(r, 516) != 'clear'} for p in 'AB']
    require((a - b, b - a, a & b) == ({'T06', 'T07', 'T08', 'T10'}, {'T04'}, {'T11', 'T12'}),
            'Review which tickets still need work')
    ids = sorted(a | b)
    keys = ids + ['only_A', 'only_B', 'shared', 'A_total', 'B_total', 'B_minus_A',
                  'min_B_minus_A', 'max_B_minus_A']
    grid = [['high_quote_id'] + [key + '_cents' for key in keys]]
    groups = {}
    gaps = []
    for key in ids:
        def cost(subset):
            return 500 * len(subset) + (700 if key in subset else 0)

        left, right = 5600 + cost(a), 7200 + cost(b)
        gaps.append(right - left)
        groups.setdefault((left // 100, right // 100), []).append(key)
        values = [cost({i}) for i in ids] + [
            cost(a - b), cost(b - a), cost(a & b), left, right, right - left]
        grid.append([key] + list(map(str, values)))
    for row in grid[1:]:
        row.extend([str(min(gaps)), str(max(gaps))])
    require(grid == list(csv.reader(StringIO(raw.decode('ascii')))), 'Recompute the seven quotes')
    require(list(groups) == [(86, 94), (93, 87), (93, 94)] and
            [1600 - 3 * price for price in (533, 534)] == [1, -2], 'Check the completion examples')
    return [(', '.join(ids), left, right) for (left, right), ids in groups.items()]


def counts(root, meta):
    from collections import Counter
    from io import StringIO
    from zipfile import ZipFile

    summary = root / ROUTE / 'tickets.csv'
    archive = root / ROUTE / 'Samadi-Ticket-Cost-1.0.zip'
    for path in (summary, archive):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == meta['hashes'][path.name],
                'Recheck costs, periods and tickets before updating')
    with ZipFile(archive) as z:
        require(z.read(summary.name) == summary.read_bytes(), 'Ticket data differ')
        expected = list(csv.DictReader(StringIO(z.read('scenarios.csv').decode())))
    rows = list(csv.DictReader(StringIO(summary.read_text(encoding='utf-8'))))
    pairs = {(r['plan'], r['issue_id']): r for r in rows}
    keys = {(p, f'T{i:02}') for p in 'AB' for i in range(1, 13)}
    require(set(pairs) == keys and len(rows) == len(keys), 'Match every issue once per plan')

    def group(r, cutoff):
        if not r['fixed_hour']:
            require(not r['first_repeat_hour'], 'No repeat without a correction')
            return 'absent'
        start = int(r['fixed_hour'])
        require(0 <= start <= 360, 'No new fixes after the cutoff')
        if r['first_repeat_hour']:
            back = int(r['first_repeat_hour'])
            require(start < back <= 516, 'Return outside observed period')
            if back <= min(cutoff, start + 168):
                return 'repeat'
        return 'clear' if cutoff - start >= 168 else 'pending'

    def counts_at(t):
        return [Counter(group(pairs[p, f'T{i:02}'], t) for i in range(1, 13)) for p in 'AB']

    a, b = counts_at(360)
    require(a == dict(clear=5, repeat=1, pending=3, absent=3)
            and b == dict(clear=9, repeat=1, absent=2), 'Review initial outcomes')
    follow = [r for (p, issue), r in sorted(pairs.items())
              if p == 'A' and group(r, 360) == 'pending']
    require([(r['issue_id'], r['fixed_hour'], r['first_repeat_hour'], r['repeat_type'])
             for r in follow] == [('T07','264','408','linked'),('T08','312','480','reopened'),
                                  ('T09','348','','')], 'Review timeline and channels')
    require([counts_at(t)[0]['repeat'] for t in (407,408,479,480)] == [1,2,2,3]
            and counts_at(516)[0]['clear'] == 6 and counts_at(516)[1] == b, 'Review endpoints')
    scenarios = []
    for k in range(a['pending']+1):
        left = a['clear'] + a['pending'] - k
        right = b['clear']
        gap = 56 * right - 72 * left
        price = [str(k), str(left), f'{56/left:.2f}', f'{72/right:.2f}',
                 'tie' if not gap else 'A' if gap < 0 else 'B']
        scenarios.append(price)
    require(scenarios == [list(v.values()) for v in expected], 'Review exported costs')
    return a, b, follow, scenarios, check_completion(root, meta, pairs, group)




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
                 for label, file, mime in [('data', 'tickets.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Ticket-Cost-1.0.zip', 'application/zip'),
                                            ('csvCases', 'seven-quotes.csv', 'text/csv'),
                                            ('getCases', 'Samadi-Finish-Tickets-1.0.zip', 'application/zip')]]
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[REPORT, FRAMEWORK],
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
                       [('results', 'cta'), ('finish', 'jumpCases'), ('next', 'try'), ('cite', 'cite')])

    a, b, follow, scenarios, completion = rows
    totals = table(d['captionCases'], d['headsCases'].split('~'),
                   [(ids, number(x), number(y)) for ids, x, y in completion])
    finish_source = ('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/'
                     'completion-cost-v1.0.0/examples/completion/' +
                     {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[lang])
    preview = table(d['caption'], d['labels'].split('~'),
                    [(number(k), number(x), number(y)) for k, _, x, y, _ in scenarios])
    items = d['items'].split('~')
    fields = ['clear', 'repeat', 'pending', 'absent']
    require(len(items) == len(fields), 'Review labels')
    results = table(d['total'], d['columns'].split('~'),
                    [(label, number(a[key]), number(b[key])) for key, label in zip(fields, items)])
    recovery = table(d['strip'], d['keys'].split('~'),
                     [(v['issue_id'], number(v['fixed_hour']), number(v['first_repeat_hour'])
                       if v['first_repeat_hour'] else d['never']) for v in follow])


    comparison = ('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/'
                  'resolution-cost-v1.0.0/examples/resolution/' +
                  {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[lang])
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
<section class="narrow" id="decision"><h2>{e('how')}</h2>
<p>{e('explain')}</p>
{recovery}
<p>{e('loss')}</p>
<h3>{e('pooled')}</h3>
<p>{e('pool')}</p></section>
<section class="block" id="finish"><div><h2>{e('headingCases')}</h2>
<p>{e('answerCases')}</p>
<p>{e('taskCases')}</p></div>
<figure>{totals}<p>{e('limitCases')}</p></figure></section>
<div class="narrow">
<p>{e('stepCases')}</p>
<p>{link(HOST+ROUTE+'Samadi-Finish-Tickets-1.0.zip','getCases')} · {link(HOST+ROUTE+'seven-quotes.csv','csvCases')}</p>
<p>{e('useCases')} {link(finish_source,'sourceCases')}</p></div>
<section class="narrow" id="next"><h2>{e('decision')}</h2>
<p>{e('advice')}</p>
<p>{e('limit')}</p>
<p>{link(HOST+ROUTE+'Samadi-Ticket-Cost-1.0.zip','rebuild')}</p>
<p>{e('unzip')}</p>
<h3 id="pending">{e('pending_question')}</h3>
<p>{e('pending_example')} {link(comparison,'pending_source')}</p>
<p>{link(here+'tools/ai-duplicate-charges/#calculator','chargeCheck')}</p>
<p>{e('bridge')} {link(here+'studies/ai-retry-cost/','bridge_link')}</p></section>
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'tickets.csv', 'data')}</p>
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
<p>{link(here+'tools/'+calculator,'cost')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/ticket-cost.json').read_text(encoding='utf-8'))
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
            raise SystemExit('Stale ticket cost study file ' + path)
    print(f'Checked {len(pages)} ticket cost study files.')
