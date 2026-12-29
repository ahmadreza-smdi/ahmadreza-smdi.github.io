"""Build the three AI multilingual search pages from the reviewed example."""
import argparse
from collections import defaultdict
import csv
import hashlib
from html import escape, unescape
import json
from pathlib import Path
from study_citations import with_citation, without_citation
import re
from build_sector_briefs import table
from score_changes import section

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://a-samadi.com/'
LOCALES = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ORIGINAL = 'studies/ai-property-id-search/'
SLUG = 'ai-multilingual-search-evaluation'
ROUTE = 'studies/' + SLUG + '/'
GITHUB = 'https://github.com/ahmadreza-smdi/multilingual-search-evaluation/'
VERSION = 'review-judgments-v1.0.0'
FILES = GITHUB + 'releases/download/' + VERSION + '/'
GUIDES = {'en': 'README.md', 'fa': 'fa.md', 'ar': 'ar.md'}
SOURCES = GITHUB + 'blob/' + VERSION + '/judgments/'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def counts(root, meta):
    import itertools
    import io
    import zipfile
    data = root / ROUTE
    for name in ('same-total.csv', 'Samadi-Search-Judgments-1.0.zip'):
        require(hashlib.sha256((data / name).read_bytes()).hexdigest() == meta['hashes'][name],
                'Recheck the search evidence')
    with zipfile.ZipFile(data / 'Samadi-Search-Judgments-1.0.zip') as archive:
        def read(name):
            return archive.read('Samadi-Search-Judgments-1.0/results/' + name)
        require(read('same-total.csv') == (data / 'same-total.csv').read_bytes(), 'Different examples')
        def rows(name):
            return list(csv.DictReader(io.StringIO(read(name).decode('utf-8-sig'))))
        ranked = rows('screen-prior-three.csv')
        outcomes = rows('same-total.csv')
        key = rows('screen-complete.csv')
        checks = rows('review-first.csv')
    open_pairs = [(row['query_id'], row['next_article']) for row in checks]
    require(len(set(open_pairs)) == len(open_pairs) == 6, 'Expected six decisions')
    for row in key:
        if (row['query_id'], row['article_id']) in open_pairs:
            require(row['judgment'] == '0', 'The study key did not accept alternatives')
    unknown = [(row['query_id'], row['article_id']) for row in ranked
               if row['judgment'] == '?' and int(row['after']) <= 3]
    require(len(unknown) == 18 and set(open_pairs) <= set(unknown), 'Verify the prior labels')
    ranks = {row['article_id']: (int(row['before']), int(row['after'])) for row in ranked
             if row['query_id'] == 'q095'}
    require(ranks['fa-6B'] == (3, 4) and ranks['fa-1B'] == (16, 3), 'Check the cup example')
    first = {}
    counts_by_total = defaultdict(lambda: [0, 0])
    combinations = set()
    for row in outcomes:
        decisions = {pair: row['_'.join(pair)] for pair in open_pairs}
        combinations.add(tuple(decisions.values()))
        old, new = set(), set()
        for item in ranked:
            q = item['query_id']
            label = decisions.get((q, item['article_id']), item['judgment'])
            if label == '1':
                if int(item['before']) <= 3:
                    old.add(q)
                if int(item['after']) <= 3:
                    new.add(q)
        require(len(old) == int(row['before']) == 123 and len(new) == int(row['after']),
                'Recheck totals')
        require(new - old and len(new - old) == int(row['gains']) and
                len(old - new) == int(row['losses']) and (old - new) <= {'q095'},
                'Recheck gains or losses')
        require(all(q in new for q, a in unknown if (q, a) not in decisions),
                'An additional label can change the total')
        counts_by_total[len(new)][int(bool(old - new))] += 1
        first[row['case']] = (len(new - old), len(old - new))
    require(combinations == set(itertools.product('01', repeat=6)) and len(outcomes) == len(first) == 64,
            'Missing or repeated combination')
    require(first['case-00'] == (4, 1) and first['case-01'] == (5, 1) and first['case-16'] == (4, 0)
            and sum(pair[1] for pair in counts_by_total.values()) == 32, 'Verify the worked cases')
    return (first, ranks), sorted(counts_by_total.items())



def render(root, meta, lang, first, fractions):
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
    page.update(name=title, description=d['desc'], datePublished=meta['published'],
                dateModified=meta['modified'])
    trail['itemListElement'][-1].update(name=d['name'])
    source = GITHUB + 'blob/display-depth-v1.0.0/depth/results/screen/cases.csv'
    downloads = [dict({'@type': 'DataDownload'}, name=d[label],
                      contentUrl=HOST + ROUTE + file, encodingFormat=mime)
                 for label, file, mime in [('data', 'same-total.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Search-Judgments-1.0.zip', 'application/zip')]]
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[source, SOURCES + 'results/same-total.csv'],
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
                       [('question', 'try'), ('results', 'proof'), ('checker', 'cta'), ('cite', 'cite')])
    cases, ranks = first
    preview = table(d['caption'], d['states'].split('|'), [
        (d[label], number(cases[case][0]), number(cases[case][1]))
        for case, label in [('case-00', 'key'), ('case-01', 'alternative'), ('case-16', 'saved')]])
    example = table(d['ids'], d['keys'].split('|'), [
        (d[label], number(ranks[item][0]), number(ranks[item][1]))
        for item, label in [('fa-6B', 'damage'), ('fa-1B', 'cash')]])
    results = table(d['policy'], d['cols'].split('|'), [
        (number(total), number(counts[0]), number(counts[1])) for total, counts in fractions])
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
<section class="block" id="question"><div><h2>{e('first')}</h2>
<p>{e('body')}</p><p>{e('ask')}</p>
<details><summary>{e('show')}</summary><p>{e('answer')}</p></details>
</div><figure>{example}<p>{e('rank')}</p></figure></section>
<section class="narrow" id="results"><h2>{e('how')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'same-total.csv', 'data')}</p>
{results}
<p>{e('read')}</p>
<p>{e('limit')}</p>
<h3>{e('decision')}</h3><p>{e('advice')}</p></section>
<section class="narrow" id="checker"><h2>{e('get')}</h2>
<p>{e('step')}</p>
<div class="actions">{link(FILES+'Samadi-Search-Judgments.html','reader')} {link(HOST+ROUTE+'Samadi-Search-Judgments-1.0.zip','rebuild')}</div>
<p>{link(SOURCES+GUIDES[lang],'link')} · {link(FILES+'Samadi-Search-Judgments-1.0.zip','mirror')}</p></section>
{section(root, ROUTE, lang)}
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('formula')}</p>
<p>{e('basis')} {link(source,'src')} · {link(SOURCES+'same_total.py','code')}</p>
<p>{e('warning')}</p>
<h3 id="cite">{e('cite')}</h3>
<p>{e('quote')} {link(url+'#results','title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{link(here+'studies/ai-property-id-search/#comparison','property')} · {link(here+'studies/ai-vendor-scorecard/','vendor')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""

    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/search-judgments.json').read_text(encoding='utf-8'))
    first, fractions = counts(root, meta)
    out = {}
    for lang, prefix in LOCALES.items():
        page, name, reference = render(root, meta, lang, first, fractions)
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
            raise SystemExit('Stale search evaluation file ' + path)
    print(f'Checked {len(pages)} search evaluation files.')
