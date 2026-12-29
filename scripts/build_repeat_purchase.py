"""Build the three retail study pages and references from the published aggregates."""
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
SLUG = 'ai-repeat-purchase'
ROUTE = 'studies/' + SLUG + '/'
GITHUB = 'https://github.com/ahmadreza-smdi/ai-decision-check/'
VERSION = 'repeat-purchase-v1.0.0'
FILES = GITHUB + 'releases/download/' + VERSION + '/'
GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}
SOURCES = GITHUB + 'blob/' + VERSION + '/retail/'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def counts(root, meta):
    from decimal import Decimal
    from io import StringIO
    from zipfile import ZipFile

    summary = root / ROUTE / 'summary.csv'
    archive = root / ROUTE / 'Samadi-Repeat-Purchase-1.0.zip'
    for path in (summary, archive):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == meta['hashes'][path.name],
                'Verify the public retail analysis before revising the results')
    with ZipFile(archive) as z:
        require(z.read('summary.csv') == summary.read_bytes(), 'Two different summaries')
        periods = list(csv.DictReader(StringIO(z.read('results.csv').decode())))
        ties = list(csv.DictReader(StringIO(z.read('ties.csv').decode())))
    rows = list(csv.DictReader(StringIO(summary.read_text(encoding='utf-8'))))
    require([int(r['slots_per_period']) for r in rows] == [50, 100, 200], 'Unexpected list sizes')
    needed = ('RF', 'RFM')
    previous = {k: Decimal(0) for k in needed}
    bands = []
    left = 1
    for row in rows:
        k = row['slots_per_period']
        group = [t for t in periods if t['slots'] == k]
        require(len(group) == 4 and int(row['slots_total']) == 4 * int(k), 'Check windows')
        for name in ('recent', 'frequent', 'RF', 'RFM'):
            total = sum(Decimal(t[name]) for t in group)
            require(abs(total - Decimal(row[name])) <= Decimal('0.000002'), 'Check totals')
        # Difference of expectations with one uniform ordering within each boundary tie.
        new = {m: Decimal(row[m]) for m in needed}
        bands.append((str(left) + '–' + k, *(new[m] - previous[m] for m in needed)))
        previous = new
        left = int(k) + 1
    require([b - a for _, a, b in bands] == [-1, 7, Decimal('10.6')], 'Review band explanation')
    rule = [t for t in ties if t['ranker'] == 'frequent' and t['slots'] == '100']
    require(len(rule) == 4 and [sum(int(t[a]) for t in rule) for a in ('worst', 'best')]
            == [343, 344], 'Review the possible rule outcomes')
    require([int(rule[2][f]) for f in ('above_hits', 'boundary_size', 'places',
                                      'returning_in_boundary')] == [81, 6, 1, 3], 'Review October')
    return rows, bands


def render(root, meta, lang, rows, bands):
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
    source = 'https://doi.org/10.24432/C5BW33'
    downloads = [dict({'@type': 'DataDownload'}, name=d[label],
                      contentUrl=HOST + ROUTE + file, encodingFormat=mime)
                 for label, file, mime in [('data', 'summary.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Repeat-Purchase-1.0.zip', 'application/zip')]]
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[source],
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

    def fmt(x):
        text = f'{float(x):.2f}'.rstrip('0').rstrip('.')
        return number(text if lang == 'en' else text.replace('.', '٫'))

    preview = table(d['caption'], d['labels'].split('|'), [
        (d['rf'], fmt(rows[1]['RF'])), (d['rfm'], fmt(rows[1]['RFM'])),
        (d['rule'], fmt(rows[1]['frequent']))])
    results = table(d['total'], d['columns'].split('|'), [
        (number(r['slots_per_period']), fmt(r['frequent']), fmt(r['RF']), fmt(r['RFM']))
        for r in rows])
    increment = table(d['strip'], d['keys'].split('|'), [
        (number(interval), fmt(rf), fmt(rfm)) for interval, rf, rfm in bands])
    for interval, _, _ in bands:
        label = number(interval)
        increment = increment.replace('>' + label + '</th>', '><bdi dir="ltr">' + label + '</bdi></th>')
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
<details><summary>{e('why')}</summary><p>{e('tie')}</p></details>
<p>{e('definitions')}</p>
</div><figure>{results}<p>{e('read')}</p></figure></section>
<section class="narrow" id="capacity"><h2>{e('how')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'summary.csv', 'data')}</p>
<h3 id="next">{e('bands')}</h3>
<p>{e('explain')}</p>
{increment}
<p>{e('note2')}</p>
<h3>{e('decision')}</h3>
<p>{e('advice')}</p>
<p>{e('limit')}</p></section>
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('formula')}</p>
<p>{e('basis')} {link(source,'src')} · {link('https://creativecommons.org/licenses/by/4.0/','terms')}</p>
<div class="actions">{link(FILES+'Samadi-Repeat-Purchase.html','reader')} {link(HOST+ROUTE+'Samadi-Repeat-Purchase-1.0.zip','rebuild')}</div>
<p>{link(SOURCES+GUIDES[lang],'guide')} · {link(SOURCES+'METHOD.md','steps')}</p>
<p>{e('warning')}</p>
<h3 id="cite">{e('cite')}</h3>
<p>{escape(author)} ({number(2026)}). {link(url,'title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{e('finishPrompt')} {link(here+'studies/ai-multilingual-search-evaluation/#export','finishLink')}</p>
<p>{link(here+'studies/ai-vendor-scorecard/','vendor')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/repeat-purchase.json').read_text(encoding='utf-8'))
    rows, bands = counts(root, meta)
    out = {}
    for lang, prefix in LOCALES.items():
        page, name, reference = render(root, meta, lang, rows, bands)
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
            raise SystemExit('Stale retail study file ' + path)
    print(f'Checked {len(pages)} retail study files.')
