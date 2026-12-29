"""Generate a two-price AI retry comparison from eleven possible handoff bills."""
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
SLUG = 'ai-retry-cost'
ROUTE = 'studies/' + SLUG + '/'
REPORT = 'https://arxiv.org/abs/2611.29133'
FRAMEWORK = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/retry-cost-v1.0.0'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def counts(root, meta):
    from zipfile import ZipFile
    path = root / ROUTE / 'handoffs.csv'
    archive = root / ROUTE / 'Samadi-Retry-Handoffs-1.0.zip'
    for f in (path, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Recheck costs, scenario counts and tools before updating')
    with ZipFile(archive) as z:
        require(z.read(path.name) == path.read_bytes(), 'Archive and CSV differ')
    with path.open(newline='', encoding='utf-8') as stream:
        values = list(csv.DictReader(stream))
    require(len(values) == 11, 'Expected all eleven feasible mixes')
    cases = []
    for high, row in enumerate(values):
        low = 10 - high
        direct = 25 * 16 + 50 * 4
        fees = 75
        bill = fees + (25 - high) * 16 + (50 - low) * 4
        saved = direct - bill
        expected = dict(high_fixes=high, low_fixes=low, direct_usd=direct, retry_fees_usd=fees,
                        avoided_usd=16*high + 4*low, new_bill_usd=bill, saved_usd=saved)
        require(row == {key: str(n) for key, n in expected.items()}, 'Check mix ' + str(high))
        cases.append(expected)
    require(min(v['high_fixes'] for v in cases if v['saved_usd'] > 0) == 3 and
            [v['saved_usd'] for v in cases] == list(range(-35, 86, 12)), 'Revisit the threshold')
    for name in ('review-minutes.csv', 'Samadi-Retry-Review-1.0.zip'):
        item = root / ROUTE / name
        require(hashlib.sha256(item.read_bytes()).hexdigest() == meta['hashes'][name],
                'Recheck the review cost example before updating')
    from decimal import Decimal
    with (root / ROUTE / 'review-minutes.csv').open(newline='', encoding='utf-8') as stream:
        costs = list(csv.DictReader(stream))
    require(len(costs) == 44, 'Missing review durations')
    for i, row in enumerate(costs):
        v = cases[i // 4]
        minutes = (0, 30, 32, 33)[i % 4]
        total = Decimal(60) + Decimal(minutes) / 2
        expected = [v['high_fixes'], v['low_fixes'], 75, 10, 60, minutes, 30, total-60, total,
                    total/10, v['avoided_usd'], 600-v['avoided_usd']+total, v['avoided_usd']-total]
        require([Decimal(x) for x in row.values()] == expected, 'Check review cost row ' + str(i))
    with ZipFile(root / ROUTE / 'Samadi-Retry-Review-1.0.zip') as z:
        require(z.read('review-minutes.csv') == (root / ROUTE / 'review-minutes.csv').read_bytes(),
                'The review calculator must ship the published rows')
    return cases



def routing(root):
    """Compare complete bills in cents for every whole-minute split in the trial."""
    from decimal import Decimal
    sample = []
    splits = uncertain = 0
    with (root / ROUTE / 'review-minutes.csv').open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            k, m = int(row['plans']), int(row['minutes'])
            best = set(range(4))
            for t in range(m + 1):
                # If only one group gets a retry, add a single $20 fee to that batch.
                plans = 2000 + 25 * 80 + 50 * t + (25 - k) * 1600 + 50 * 400
                photos = 2000 + 50 * 80 + 50 * (m - t) + 25 * 1600 + (40 + k) * 400
                both = plans + photos - 60000 - 4000
                require(both == Decimal(row['final_usd']) * 100, 'Check full retry cost')
                bills = (60000, both, plans, photos)
                best.intersection_update(i for i, cost in enumerate(bills) if cost == min(bills))
                splits += 1
                if k == 3 and m == 30 and t in (6, 14, 24):
                    sample.append((t, plans // 100, photos // 100, both // 100))
            uncertain += not best
    require((splits, uncertain) == (1089, 6), 'Recheck the review time finding')
    require(sample == [(6, 595, 644, 599), (14, 599, 640, 599), (24, 604, 635, 599)],
            'Recheck the worked example and translations')
    return sample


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
                 for label, file, mime in [('data', 'handoffs.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Retry-Handoffs-1.0.zip', 'application/zip'),
                                            ('reviewData', 'review-minutes.csv', 'text/csv'),
                                            ('reviewKit', 'Samadi-Retry-Review-1.0.zip', 'application/zip')]]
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
                       [('results', 'cta'), ('review', 'cta2'), ('routing', 'jumpRouting'),
                        ('next', 'try'), ('cite', 'cite')])

    def change(n):
        return d['less' if n > 0 else 'extra'].format(n=number(abs(n)))

    selective = table(d['billTitle'], d['billColumns'].split('~'),
                      [tuple(map(number, row)) for row in routing(root)])
    directory = ('ahmadreza-smdi/ai-workflow-cost/' +
                 'ceb675ba7c8a39012dd74d7ae68f6cf199bb875b/examples/retry-routing/')
    source = 'https://github.com/' + directory.replace('/ai-workflow-cost/', '/ai-workflow-cost/blob/')
    routing_guide = source + {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[lang]
    archive = 'https://raw.githubusercontent.com/' + directory + 'Samadi-Retry-Routing-1.0.zip'
    calc = here + ('tools/compare-ai-offers/' if lang == 'ar' else 'tools/ai-agent-cost-calculator/')
    preview = table(d['caption'], d['labels'].split('~'),
                    [(number(r['high_fixes']), number(r['new_bill_usd']), change(r['saved_usd']))
                     for r in rows if r['high_fixes'] in (0, 2, 3, 10)])
    results = table(d['total'], d['columns'].split('~'),
                    [(label, number(n), number(cost), number(cost*n))
                     for label, (n, cost) in zip(d['groups'].split('~'), [(50, 4), (25, 16)])])
    recovery = table(d['strip'], d['keys'].split('~'),
                     [(number(v['high_fixes']), number(v['low_fixes']), number(v['avoided_usd']))
                      for v in rows[2:4]])
    guide = ('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/'
             'retry-cost-v1.0.0/examples/retry-cost/' +
             {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[lang])


    evidence = guide.replace('retry-cost-v1.0.0/examples/retry-cost/', 'retry-evidence-v1.0.0/references/')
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
<p>{e('loss')}</p></section>
<section class="narrow" id="review"><h2>{e('unitQuestion')}</h2>
<p>{e('split')}</p>
<p>{e('threshold')}</p>
<p>{e('scope2')}</p>
<p>{link(HOST+ROUTE+'Samadi-Retry-Review-1.0.zip','reviewKit')} · {link(HOST+ROUTE+'review-minutes.csv','reviewData')}</p>
<p>{e('open')}</p>
<p>{e('chargeContext')} {link(here+'tools/ai-duplicate-charges/#record','chargeCheck')}</p></section>
<section class="narrow" id="routing"><h2>{e('selectQuestion')}</h2>
<p>{e('whyPlan')}</p>
<p>{e('feeRule')}</p>
<figure>{selective}</figure>
<p>{e('finding')}</p>
<p>{e('range')}</p>
<p>{e('recordTime')}</p>
<p>{link(archive,'toolRouting')} · {link(source+'routing.csv','dataRouting')} · {link(routing_guide,'guideRouting')}</p>
<p>{e('verifyUnit')} {link(calc,'unitLink')}</p></section>
<section class="narrow" id="next"><h2>{e('decision')}</h2>
<p>{e('advice')}</p>
<p>{e('limit')}</p>
<p>{link(HOST+ROUTE+'Samadi-Retry-Handoffs-1.0.zip','rebuild')}</p>
<p>{e('unzip')}</p></section>
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'handoffs.csv', 'data')}</p>
<details><summary>{e('why')}</summary>
<p>{e('proof')}</p>
<p>{e('formula')}</p></details>
<p>{e('basis')} {link(REPORT,'src')}</p>
<p>{e('flat')} {link(guide,'repo')}</p>
<p>{e('warning')}</p>
<h3 id="cite">{e('cite')}</h3>
<p>{escape(author)} ({number(2026)}). {link(url,'title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{e('parallel')} {link(evidence,'study')}</p>
<p>{link(here+'studies/ai-cost-per-resolution/','cost')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/retry-handoffs.json').read_text(encoding='utf-8'))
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
            raise SystemExit('Stale retry handoff study file ' + path)
    print(f'Checked {len(pages)} retry handoff study files.')
