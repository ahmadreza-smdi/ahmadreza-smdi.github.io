"""Check published document scores and generate three pass rate studies."""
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
SLUG = 'ai-document-accuracy'
ROUTE = 'studies/' + SLUG + '/'
REPORT = 'https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv'
FRAMEWORK = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def schema_counts(root, meta, scores):
    from decimal import Decimal as D
    from zipfile import ZipFile
    work = root / ROUTE
    csv_file = work / 'schema-results.csv'
    archive = work / 'Samadi-JSON-Schema-1.0.zip'
    for f in (csv_file, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Recheck schema validation and backup replay')
    with ZipFile(archive) as z:
        require(z.read(csv_file.name) == csv_file.read_bytes() and z.testzip() is None,
                'Schema reader archive differs')
    values = list(csv.DictReader(csv_file.read_text(encoding='utf-8').splitlines()))
    models = {'claude5': 'Claude Sonnet 5', 'gpt': 'GPT-5.5', 'gemini': 'Gemini 3.5 Flash'}
    index = {x['doc_id']: x for x in scores}
    require(len(values) == 216 and {(v['system'], v['doc_id']) for v in values} ==
            {(m, d) for m in models for d in index}, 'Check document and system pairs')
    for v in values:
        grades = index[v['doc_id']]
        require(v['score'] == grades[v['system']] and v['backup_score'] == grades['docupipe_high']
                and (v['status'], v['validation']) in
                [('ok', 'valid'), ('ok', 'invalid'), ('failed', 'unavailable')]
                and bool(v['issues']) == (v['validation'] == 'invalid'), 'Check inputs')
    minimum = D('0.95')
    results = []
    for model, name in models.items():
        valid = [D(v['score']) for v in values if v['system'] == model and v['validation'] == 'valid']
        results.append((name, len(valid), sum(x < minimum for x in valid), valid.count(1)))
    require([r[1:] for r in results] == [(52, 20, 22), (36, 13, 18), (44, 15, 22)],
            'Recheck the 132 valid outputs and 48 scores below the minimum')
    rejected = [v for v in values if v['validation'] == 'invalid']
    require(len(rejected) == 77 and [v['issues'] for v in rejected if D(v['score']) == 1] ==
            ['type'] * 21 and len({v['doc_id'] for v in values if v['declared'] == 'unspecified'}) == 46,
            'Verify invalid outputs, full scores and schema drafts')
    runs = [v for v in values if v['system'] == 'gemini']
    def passed(row, key='score'):
        return D(row[key]) >= minimum
    def select(row, include_invalid):
        switch = row['status'] == 'failed' or include_invalid and row['validation'] == 'invalid'
        return passed(row, 'backup_score' if switch else 'score')
    extra = [v for v in runs if v['validation'] == 'invalid']
    lost = [v for v in extra if passed(v) and not passed(v, 'backup_score')]
    require(sum(v['status'] == 'failed' for v in runs) == 7 and len(extra) == 21 and
            sum(map(passed, runs)) == 40 and [sum(select(v, rule) for v in runs)
            for rule in (False, True)] == [47, 53] and
            sum(not passed(v) and passed(v, 'backup_score') for v in extra) == 7 and
            [(D(v['score']), f"{D(v['backup_score'])*100:.2f}") for v in lost] == [(D(1), '89.74')] and
            sum(v['validation'] == 'valid' and not passed(v) and passed(v, 'backup_score')
                for v in runs) == 10, 'Review the tradeoff before updating copy')
    return results


def agreement_counts(root, meta, scores):
    """Check all three pair orders before displaying the field comparison."""
    from zipfile import ZipFile
    work = root / ROUTE
    counts = work / 'field-agreement.csv'
    archive = work / 'Samadi-Field-Agreement-1.0.zip'
    for f in (counts, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Recheck the agreement counts and offline reader')
    with ZipFile(archive) as z:
        require(z.testzip() is None and z.read(counts.name) == counts.read_bytes(),
                'Agreement data differ from the archive')
        moves = list(csv.DictReader(z.read('changes.csv').decode().splitlines()))
    rows = list(csv.DictReader(counts.read_text(encoding='utf-8').splitlines()))
    ids = {x['doc_id'] for x in scores}
    orders = [('claude5', 'gpt', 'gemini'), ('claude5', 'gemini', 'gpt'),
              ('gpt', 'gemini', 'claude5')]
    expected = {(doc, mode, *order) for doc in ids for mode in ('exact', 'folded') for order in orders}
    require(len(rows) == 432 and
            {(r['doc_id'], r['rule'], r['first'], r['second'], r['third']) for r in rows} == expected,
            'Verify field comparison IDs and pair orders')
    for r in rows:
        require(all(v.isascii() and v.isdigit() for k, v in list(r.items())[6:]),
                'Expected whole field counts')
        require(int(r['fields']) == int(r['pair_review']) + int(r['pair_match']) + int(r['pair_difference']),
                'Field partition differs')
        for k in ('match', 'difference'):
            require(int(r['pair_' + k]) == sum(int(r[p + k]) for p in
                    ('third_missing_', 'third_changed_', 'three_')), 'Check third answers')
    sample = [r for r in rows if r['rule'] == 'exact' and r['third'] == 'gemini']
    def total(k):
        return sum(int(r[k]) for r in sample)
    require(total('fields') == 600 and sum(int(r['fields']) > 0 for r in sample) == 53 and
            sum(int(r['three_difference']) > 0 for r in sample) == 7 and
            total('third_changed_difference') == 3, 'Check agreement scope')
    require(sum(int(m['fields']) for m in moves) == 600 and
            sum(int(m['fields']) for m in moves if m['exact'] == 'same_difference'
                and m['folded'] == 'same_match') == 6, 'Verify the looser comparison')
    pair = total('pair_match') + total('pair_difference')
    three = total('three_match') + total('three_difference')
    result = [(total('fields') - pair, total('fields') - three), (pair, three),
              (total('pair_difference'), total('three_difference'))]
    require(result == [(104, 109), (496, 491), (10, 7)], 'Recheck the reader and all translations')
    return result


def counts(root, meta):
    from decimal import Decimal as D, ROUND_HALF_UP
    from zipfile import ZipFile
    work = root / ROUTE
    path = work / 'pass-rates.csv'
    demo = work / 'same-average.csv'
    archive = work / 'Samadi-Document-Pass-Rates-1.0.zip'
    for f in (path, demo, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Recheck the source, scoring rules and calculator')
    with ZipFile(archive) as z:
        require(all(z.read(f.name) == f.read_bytes() for f in (path, demo)), 'Archive differs')
        raw = z.read('docubench.csv')
        require(hashlib.sha256(raw).hexdigest() ==
                '08f066273f0f532264694eddfb3033fe1dec39aa882bffad91b1eb4ec29f0e77',
                'Check the upstream results and attribution')
    scores = list(csv.DictReader(raw.decode().splitlines()))
    require(scores.pop()['doc_id'] == 'AGGREGATE' and len(scores) == 72 and
            len({r['doc_id'] for r in scores}) == 72, 'Check the denominator')
    series = {k: [D(r[k])*100 for r in scores] for k in scores[0] if k != 'doc_id'}
    need = (len(scores)*95 + 99)//100
    require(len(series) == 10 and need == 69, 'Expected ten configurations')
    with path.open(newline='', encoding='utf-8') as stream:
        values = list(csv.DictReader(stream))
    expected = []
    for cutoff in (90, 95, 99, 100):
        for name, points in sorted(series.items(), key=lambda pair: -sum(pair[1])):
            count = sum(x >= cutoff for x in points)
            apparent = sum(x.to_integral_value(rounding=ROUND_HALF_UP) >= cutoff for x in points)
            expected.append(dict(configuration=name, documents=72, mean_pct=f'{sum(points)/72:.6f}',
                                 minimum_pct=cutoff, required_share_pct=95, required=need,
                                 passed=count, below=72-count, pass_rate_pct=f'{D(count)*100/72:.6f}',
                                 shortfall=max(0, need-count), qualifies='yes' if count >= need else 'no',
                                 passed_if_rounded=apparent))
    require(values == [{k: str(v) for k, v in r.items()} for r in expected],
            'Recompute the 40 pass rates without rounding scores first')
    high = [r for r in expected if r['configuration'] == 'docupipe_high']
    require(expected[10] == high[1] and high[1]['mean_pct'] == '97.016987'
            and [r['passed'] for r in high] == [65, 62, 40, 31]
            and high[1]['passed_if_rounded'] == 63 and max(r['passed'] for r in expected[10:20]) == 62
            and sum(r['passed_if_rounded']-r['passed'] for r in expected[10:20]) == 11,
            'Review the lead and rounding example')
    require([(r['doc_id'], r['docupipe_high']) for r in scores
             if D('0.945') <= D(r['docupipe_high']) < D('0.95')] ==
            [('ENoM9faK', '0.9476923076923077')], 'Verify the boundary case')
    with demo.open(newline='', encoding='utf-8') as stream:
        cases = list(csv.DictReader(stream))
    groups = []
    for key, wanted in [('A', [98]*69 + [74]*3), ('B', [99]*60 + [87]*12)]:
        points = [100*D(r[key]) for r in cases]
        require(points == wanted and sum(points) == 97*72, 'Check fictional averages')
        passed = sum(x >= 95 for x in points)
        groups.append((key, passed, need-passed))
    return high, groups, schema_counts(root, meta, scores), agreement_counts(root, meta, scores)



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
                 for label, file, mime in [('data', 'pass-rates.csv', 'text/csv'),
                                            ('demo', 'same-average.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Document-Pass-Rates-1.0.zip', 'application/zip'),
                                            ('rowFile', 'schema-results.csv', 'text/csv'),
                                            ('kit', 'Samadi-JSON-Schema-1.0.zip', 'application/zip'),
                                            ('agreeData', 'field-agreement.csv', 'text/csv'),
                                            ('agreeDownload', 'Samadi-Field-Agreement-1.0.zip', 'application/zip')]]
    upstream = REPORT.removesuffix('results/summary.csv')
    tree = upstream.replace('/blob/', '/tree/')
    schemas, outputs = tree + 'schemas', tree + 'results'
    fallback = 'https://github.com/ahmadreza-smdi/ai-decision-check/'
    release = 'document-fallback-v1.0.0'
    suffix = '' if lang == 'en' else '.' + lang
    prior = fallback + 'blob/' + release + '/document-fallback/README' + suffix + '.md'
    calc = fallback + 'releases/download/' + release + '/Samadi-Document-Fallback.html'
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[REPORT, FRAMEWORK, schemas, outputs, prior, tree + 'labels'],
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
    anchors = ' '.join(link(url + '#' + target, label) for target, label in
                       [('results', 'cta'), ('agreement', 'agreeLink'), ('next', 'try'), ('cite', 'cite')])

    high, groups, conform, pairs = rows
    agreement = table(d['agreeCaption'], d['agreeCols'].split('~'),
                      [(label, number(a), number(b))
                       for label, (a, b) in zip(d['agreeRows'].split('~'), pairs, strict=True)])
    checks = table(d['conforming'], d['labels2'].split('~'),
                   [(name, number(n), number(below), number(full)) for name, n, below, full in conform])
    preview = table(d['caption'], d['labels'].split('~'),
                    [(number(r['minimum_pct']) + d['pct'], number(r['passed']), number(r['below']))
                     for r in high])
    results = table(d['total'], d['columns'].split('~'),
                    [(key, number(count), number(gap)) for key, count, gap in groups])
    guide = FRAMEWORK
    license_url = 'https://creativecommons.org/licenses/by/4.0/'
    demos = HOST + ROUTE + 'same-average.csv'
    details = HOST + ROUTE + 'pass-rates.csv'
    bundle = HOST + ROUTE + 'Samadi-Document-Pass-Rates-1.0.zip'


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
<p>{link(demos,'demo')}</p>
</div><figure>{results}<p>{e('read')}</p></figure></section>
<section class="narrow" id="decision"><h2>{e('how')}</h2>
<p>{e('explain')}</p>
<p>{e('loss')}</p>
<p>{link(details,'data')} · {link(guide,'repo')}</p></section>
<section class="block" id="schema"><div><h2>{e('schema')}</h2>
<p>{e('answer')}</p>
<p>{e('fiction')}</p>
<p>{link(here+'writing/structured-output-source-checks.html','example')}</p>
</div><figure>{checks}<p>{e('reject')}</p>
<p>{link(HOST+ROUTE+'schema-results.csv','rowFile')}</p></figure></section>
<section class="narrow" id="fallback"><h2>{e('fallback')}</h2>
<p>{e('replay')}</p>
<p>{e('trade')}</p>
<p>{e('caveat')}</p>
<p>{e('chargeContext')} {link(here+'tools/ai-duplicate-charges/#checks','chargeCheck')}</p>
<p>{link(HOST+ROUTE+'Samadi-JSON-Schema-1.0.zip','kit')}</p>
<p>{e('open')}</p>
<p>{link(prior,'prior')} · {link(calc,'download')}</p></section>
<section class="block" id="agreement"><div><h2>{e('agreement')}</h2>
<p>{e('agreeBrief')}</p>
<p>{e('agreeExample')}</p>
<p>{e('agreeResult')}</p>
<p>{link(here+'tools/ai-inventory-check/#rule','stock')}</p>
</div><figure>{agreement}
<p>{link(HOST+ROUTE+'field-agreement.csv','agreeData')}</p>
<p>{link(HOST+ROUTE+'Samadi-Field-Agreement-1.0.zip','agreeDownload')}</p>
<p>{e('agreeTry')}</p></figure></section>
<section class="narrow" id="next"><h2>{e('decision')}</h2>
<p>{e('advice')}</p>
<p>{link(bundle,'rebuild')}</p>
<p>{e('unzip')}</p></section>
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('scope')}</p>
<p>{e('limit')}</p>
<p>{e('validate')}</p>
<p>{e('agreeScope')}</p>
<p>{e('agreeMethod')}</p>
<p>{link(tree+'labels','agreeRefs')} · {link(url + '#agreement','agreeLink')}</p>
<p>{link(schemas,'schemas')} · {link(outputs,'outputs')} · {link(upstream+'docs/scoring.md','scoring')}</p>
<details><summary>{e('why')}</summary>
<p>{e('proof')}</p>
<p>{e('formula')}</p></details>
<p>{e('basis')} {link(REPORT,'src')} · {link(license_url,'licence')}</p>
<p>{e('warning')}</p>

<h3 id="cite">{e('cite')}</h3>
<p>{escape(author)} ({number(2026)}). {link(url,'title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{link(here+'tools/ai-pilot-checklist/','pilot')}</p>
<p>{link(here+'tools/business-ai-data/#ai-document-accuracy-pass-rates','finder')}</p>
<p>{link(here+'tools/ai-document-sample/#compare','sample')}</p>
<p>{link(here+'tools/ai-use-by-firm-size/#spain','firmSize')}</p>
<p>{link(here+'studies/ai-vendor-scorecard/','cost')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/document-accuracy.json').read_text(encoding='utf-8'))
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
            raise SystemExit('Stale document accuracy study file ' + path)
    print(f'Checked {len(pages)} document accuracy study files.')
