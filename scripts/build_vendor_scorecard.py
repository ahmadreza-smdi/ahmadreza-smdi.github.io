"""Build the three AI vendor scorecard studies manually from the local review table."""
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
import pilot_outcomes as pilot

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://a-samadi.com/'
LOCALES = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ORIGINAL = 'studies/ai-property-id-search/'
SLUG = 'ai-vendor-scorecard'
ROUTE = 'studies/' + SLUG + '/'
GITHUB = 'https://github.com/ahmadreza-smdi/ai-decision-check/'
VERSION = 'vendor-scorecard-v1.0.0'
FILES = GITHUB + 'releases/download/' + VERSION + '/'
GUIDES = {'en': 'README.md', 'fa': 'fa.md', 'ar': 'ar.md'}
SOURCES = GITHUB + 'blob/' + VERSION + '/vendors/'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_template(root, meta):
    """Match the article to all ordered pairs of omissions in the six-case plan."""
    import io
    import zipfile
    base = root / ROUTE
    name = 'case-coverage.csv'
    archive = 'Samadi-Vendor-Template-1.0.zip'
    for asset in (name, archive):
        require(hashlib.sha256((base / asset).read_bytes()).hexdigest() == meta['hashes'][asset],
                'Recheck vendor template input ' + asset)
    raw = (base / name).read_bytes()
    with zipfile.ZipFile(base / archive) as kit:
        require(sorted(kit.namelist()) == sorted([
            name, 'README.md', 'Compare.html', 'plan.tsv', 'a.tsv', 'b.tsv', 'coverage.py',
            'test_coverage.py']) and kit.read(name) == raw, 'Check the vendor template package')
        plan = list(csv.reader(io.StringIO(kit.read('plan.tsv').decode('ascii')), delimiter='\t'))
        keys = ['B01', 'B02', 'N01', 'N02', 'D01', 'D02']
        mandatory = {'B02', 'D02'}
        require(plan == [[k, 'must' if k in mandatory else 'standard'] for k in keys],
                'Review the six fictional bakery cases')
        for file, absent in [('a.tsv', 'B02'), ('b.tsv', 'N02')]:
            expected = ''.join(k + '\tpass\n' for k in keys if k != absent)
            require(kit.read(file) == expected.encode('ascii'), 'Check the example reports')
    grid = list(csv.reader(io.StringIO(raw.decode('ascii'))))
    require(grid[0] == ['missing_a', 'missing_b', 'planned', 'graded_a', 'graded_b', 'graded_both',
                        'open_ids', 'must_open_ids', 'graded_neither'], 'Review the case columns')
    totals = {4: 0, 5: 0}
    expected = []
    for a in keys:
        for b in keys:
            missing = [k for k in keys if k in (a, b)]
            shared = len(keys) - len(missing)
            totals[shared] += 1
            expected.append([a, b, '6', '5', '5', str(shared), ' '.join(missing),
                             ' '.join(k for k in missing if k in mandatory), str(int(a == b))])
    require(grid[1:] == expected and totals == {4: 30, 5: 6}, 'Rebuild all pairs of missing IDs')
    return totals


def counts(root, meta):
    for name in ('two-checks.csv', 'review-method.zip'):
        source = root / ROUTE / name
        require(hashlib.sha256(source.read_bytes()).hexdigest() == meta['hashes'][name],
                'Recheck the agreement exercise inputs')
    cases = defaultdict(list)
    with (root / ROUTE / 'two-checks.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            cases[row['errors_A'], row['errors_B']].append(row)
    require(len(cases) == 24 and all(len(rows) == 28 for rows in cases.values()),
            'Expected 24 trial comparisons with 28 selections each')
    fractions = {}
    for pair, rows in cases.items():
        direction = rows[0]['wrong_decision']
        for label, amount in [('any', None), ('onlyyes', '2'), ('onlyno', '0'), ('each', '1')]:
            picks = [r for r in rows if amount is None or r['approvals_picked'] == amount]
            result = (sum(int(r['includes_error']) for r in picks), len(picks))
            previous = fractions.setdefault((label, direction), result)
            require(result == previous, 'The same decision type must have the same counts')
    first = cases['C28 K37 D75', 'C28 G53 N27'][0]
    require(first['wrong_id'] == 'C28' and
            cases['C28 K37 D75', 'R94 G53 D75'][0]['wrong_id'] == 'D75',
            'Check example files')
    return first, fractions


def repeat_rows(number):
    """Show one ordering for each distribution of nine passes over three tasks."""
    from itertools import combinations_with_replacement
    records = [tuple(reversed(t)) for t in combinations_with_replacement(range(5), 3) if sum(t) == 9]
    records.sort(key=lambda t: t.count(4))
    require(records == [(3, 3, 3), (4, 3, 2), (4, 4, 1)], 'Recheck the repeated tasks')
    return [tuple(map(number, (*t, t.count(4)))) for t in records]



def support_queues(root, language, number, text):
    """Use only the two preselected comparisons from the tagged English study."""
    path = root / 'scripts/fixtures/support-queues.csv'
    require(hashlib.sha256(path.read_bytes()).hexdigest() ==
            'b031a0c9ab4fa0a99f18f812d93f9b415ede9a7f27f9a406f77d84a57f5ffdf2', 'Check the review queue source')
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    primary, alternate = rows[:2]
    require([(r['sample'], r['primary'], r['partner']) for r in rows[:2]] ==
            [('all', 'words', 'pairs'), ('all', 'words', 'chars')], 'Check the order of the classifiers')
    values = {k: int(v) for k, v in primary.items() if v.isdigit()}
    checks = values['checks']
    require(checks == values['primary_only_wrong'] + values['partner_only_wrong'] +
            values['different_wrong_labels'], 'Check disagreements where both models missed')
    require(int(primary['extra_missed_by_disagreement']) > 0 >
            int(alternate['extra_missed_by_disagreement']), 'Check the comparison direction')
    summary = []
    for label, method in zip(text['rules'], ('disagreement', 'gap'), strict=True):
        missed = values['missed_after_' + method]
        flagged = values['primary_misses'] - missed
        require(0 <= flagged <= checks, 'Check the review counts')
        summary.append((label, number(flagged), number(missed)))
    fields = {k: number(v) for k, v in values.items()}
    fields.update(categories=number(77), other=number(alternate['checks']))
    chart = table(text['caption'], [c.format(**fields) for c in text['cols']], summary)
    def line(key):
        return escape(text[key].format(**fields), quote=False)
    base = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/'
    tag = 'review-queues-v1.0.0'
    name = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}[language]
    guide = base + 'blob/' + tag + '/examples/disagreement/' + name
    tool = base + 'releases/download/' + tag + '/Samadi-Review-Queues.html'
    return f"""<section class="narrow" id="model-disagreement"><h2>{line('title')}</h2>
<p>{line('lead')}</p>
<p>{line('how')}</p>
{chart}
<p>{line('example')}</p>
<p>{line('action')}</p>
<p>{line('limit')}</p>
<p><a href="{guide}">{line('study')}</a> · <a href="{tool}">{line('tool')}</a></p></section>"""


def fourth_check(root, number):
    """Use one row and its reversed checks from the published archive comparison."""
    base = root / ROUTE
    import io
    from zipfile import ZipFile
    kit = (base / 'Samadi-Fourth-Run-1.0.zip').read_bytes()
    require(hashlib.sha256(kit).hexdigest() == '30e1258c3f44c1a8b46d2c81abe97cc4cc401ffb83490bed89ae4e2994787cd6', 'Recheck the fourth run reader')
    with ZipFile(io.BytesIO(kit)) as archive:
        raw = archive.read('fourth-run.csv')
    require(hashlib.sha256(raw).hexdigest() == '613121346d39983fbf2ae6c96cb65ef8b1456b13974432322a3087c823df1b64', 'Recheck the fourth run table')
    rows = list(csv.DictReader(raw.decode('utf-8').splitlines()))
    orders = {}
    for r in rows:
        key = tuple(int(r[k]) for k in ('first_run', 'second_run', 'third_run', 'reserved_run'))
        require(sorted(key) == [1, 2, 3, 4] and key[0] < key[1], 'Run labels')
        if r['configuration'] == 'gpt-4.1-2025-04-14':
            orders[key] = r
    require(len(rows) == 48 and len(orders) == 12, 'Review the test orders')
    normal, swapped = orders[1, 2, 3, 4], orders[1, 2, 4, 3]
    counts = dict(both=int(normal['passed_first_two']), three=int(normal['passed_first_three']),
                  late=int(normal['failed_last_only']), all=int(normal['passed_all_four']),
                  other=int(swapped['failed_last_only']), base=int(swapped['passed_first_three']))
    counts['caught'] = counts['both'] - counts['three']
    require(counts['three'] - counts['late'] == counts['base'] - counts['other'] == counts['all'],
            'Recheck the final denominators')
    return {k: number(v) for k, v in counts.items()}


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
    page.pop('hasPart', None)  # Companion work belongs to the source study only.
    page.update(name=title, description=d['desc'], datePublished=meta['published'],
                dateModified=meta['modified'])
    trail['itemListElement'][-1].update(name=d['name'])
    source = SOURCES + 'review-pairs.csv'
    downloads = [dict({'@type': 'DataDownload'}, name=d[label],
                      contentUrl=HOST + ROUTE + file, encodingFormat=mime)
                 for label, file, mime in [('data', 'two-checks.csv', 'text/csv'),
                                            ('rebuild', 'review-method.zip', 'application/zip'),
                                            ('csvCases', 'case-coverage.csv', 'text/csv'),
                                            ('getCases', 'Samadi-Vendor-Template-1.0.zip', 'application/zip')]]
    o = d['outcomes']
    _, split, single = pilot.outcome_table(root)
    pairs = sum(split.values())
    values = dict(pairs=number(pairs), ties=number(split['tie']), single=number(single),
                  rest=number(pairs - single), all=number(4 * pairs))
    show = lambda key: escape(o[key].format(**values), quote=False)
    result_table = table(o['caption'], o['columns'], [
        (*row, number(split[key])) for row, key in zip(o['rows'], ('tie', 'A', 'B', 'neither'), strict=True)])
    downloads.append(dict({'@type': 'DataDownload'}, name=o['csv'].format(**values),
                          contentUrl=HOST + ROUTE + pilot.FILE, encodingFormat='text/csv'))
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
                       [('scorecard', 'cta'), ('template', 'jumpCases'), ('try', 'try'),
                        ('results', 'proof'), ('model-disagreement', 'jumpQueues'), ('cite', 'cite')])
    counts_by_overlap = check_template(root, meta)
    fourth = fourth_check(root, number)
    repeats = table(d['repeatCaption'], d['repeatHeads'].split('|'), repeat_rows(number))
    coverage = table(d['captionCases'], d['headsCases'].split('~'), [
        (d[key], number(k), number(counts_by_overlap[k]))
        for key, k in [('differentCases', 4), ('sameCases', 5)]])
    preview = table(d['caption'], d['states'].split('|'), [
        (d['approval'], number(5), d['no']), (d['rejection'], number(3), d['no']),
        (d['split'], number(4), d['yes'])])
    example = table(d['ids'], d['keys'].split('|'), [
        (d['approval'], first['approvals']), (d['rejection'], first['rejections'])])
    for key in ('approvals', 'rejections'):
        ids = first[key]
        example = example.replace(ids, '<bdi dir="ltr">' + ids + '</bdi>')

    def fraction(label, direction):
        a, b = fractions[label, direction]
        return d['ratio'].format(a=number(a), b=number(b))

    results = table(d['policy'], d['cols'].split('|'), [
        (d[key], fraction(key, 'approval'), fraction(key, 'rejection'))
        for key in ('any', 'onlyyes', 'onlyno', 'each')])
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
<section class="block" id="try"><div><h2>{e('first')}</h2>
<p>{e('body')}</p>
<details><summary>{e('load')}</summary><p>{e('loadtext')} {link(here+'studies/ai-transport-storage-eu/#compare-files', 'compare')}</p></details>
<details><summary>{e('list')}</summary><p>{e('listtext')} {link(here+'studies/ai-real-estate-eu/#compare-files', 'compare2')}</p></details>
</div><figure>{example}</figure></section>
<section class="narrow" id="results"><h2>{e('how')}</h2>
<p>{e('scope')} {link(HOST+ROUTE+'two-checks.csv', 'data')}</p>
{results}
<p>{e('read')}</p>
<p>{e('limit')}</p>
<h3>{e('decision')}</h3><p>{e('advice')}</p>
<p>{e('amount_ask')} {link(here+'tools/ai-document-sample/#amounts','amount_score')}</p></section>
<section class="narrow" id="scorecard"><h2>{e('get')}</h2>
<p>{e('step')}</p>
<div class="actions">{link(FILES+'Samadi-Twelve-Decisions.html','reader')} {link(FILES+'Samadi-Twelve-Files-1.0.zip','test')} {link(FILES+'Samadi-Twelve-Decisions-1.0.zip','answers')}</div>
<p>{link(SOURCES+GUIDES[lang],'link')}</p></section>
<section class="block" id="template"><div><h2>{e('headingCases')}</h2>
<p>{e('answerCases')}</p>
<p>{e('taskCases')}</p></div>
<figure>{coverage}<p>{e('limitCases')}</p></figure></section>
<div class="narrow">
<p>{e('stepCases')}</p>
<p>{link(HOST+ROUTE+'Samadi-Vendor-Template-1.0.zip','getCases')} · {link(HOST+ROUTE+'case-coverage.csv','csvCases')}</p>
<p>{e('useCases')}</p></div>
<section class="block" id="missing-results"><div><h2>{show('title')}</h2>
<p>{show('answer')}</p>
<p>{show('rule')}</p></div>
<figure>{result_table}<p>{show('count')}</p></figure></section>
<section class="narrow" id="ask-first"><h2>{show('next')}</h2>
<p>{show('ask')}</p>
<p>{show('general')}</p>
<p>{show('show')}</p>
<p><a href="{HOST+ROUTE+pilot.FILE}">{show('csv')}</a> · <a href="{pilot.CHECKER}">{show('checker')}</a></p>
<p>{show('hint')} <a href="{pilot.GUIDE+pilot.NAMES[lang]}">{show('guide')}</a></p></section>
{section(root, ROUTE, lang)}
{support_queues(root, lang, number, d['queues'])}
<section class="narrow" id="repeated-runs"><h2>{e('repeatTitle')}</h2>
<p>{e('repeatAnswer')}</p>
{repeats}
<p>{e('repeatReading')}</p>
<p>{e('repeatTry')} {link(here+'tools/ai-support-retest/','repeatLink')}</p></section>
<section class="narrow" id="fourth-check"><h2>{e('fourthTitle')}</h2>
<p>{e('fourthAnswer').format(**fourth)}</p>
<p>{e('fourthOrder').format(**fourth)}</p>
<p>{e('fourthAdvice')}</p>
<p>{link(HOST+ROUTE+'Samadi-Fourth-Run-1.0.zip','fourthTool')} · {link('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/c096ee099f8fc2f37ebefce9fd5d54820fe1773e/examples/fourth-run/fourth-run.csv','fourthCSV')}</p>
<p>{e('fourthNote')} {link('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/657ab1e62a5e04168c88f495a1d2d6c5c6566cb5/references/patterns.csv','fourthCounts')} · {link('https://arxiv.org/abs/2506.07982','fourthPaper')}</p></section>
<div class="narrow"><p>{e('bridgeOrder')} {link(here+'studies/ai-multilingual-search-evaluation/#review-order','linkOrder')}</p></div>
<section class="narrow" id="method"><h2>{e('method')}</h2>
<p>{e('formula')}</p>
<p>{e('basis')} {link(source,'src')} · {link(HOST+ROUTE+'review-method.zip','rebuild')}</p>
<p>{e('warning')}</p>
<h3 id="cite">{e('cite')}</h3>
<p>{escape(author)} ({number(2026)}). {link(url,'title')} · <a href="{url+filename}" download="{filename}">RIS</a></p>
<p class="by">{e('note')}</p></section>
<section class="narrow" id="related"><h2>{e('more')}</h2>
<p>{e('pilot_bridge')} {link(here+'tools/ai-pilot-checklist/','pilot_link')}</p>
<p>{link(here+'tools/business-ai-data/#ai-vendor-scorecard-case-coverage','finder')}</p>
<p>{e('question')} {link(here+'studies/ai-document-accuracy/','answer')}</p>
<p>{e('bridge')} {link(here+'studies/ai-repeat-purchase/','bridge_link')}</p>
<p>{link(here+'studies/ai-construction-eu/#compare-files','third')} · {link(here+'studies/business-ai/','hub')}</p></section>
</div>
"""
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['title'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['warning'] + '\nER  -\n')
    return with_citation(pre + article + end, filename, ris), filename, ris


def outputs(root):
    meta = json.loads((root / 'locales/vendor-scorecard.json').read_text(encoding='utf-8'))
    first, fractions = counts(root, meta)
    out = {}
    for lang, prefix in LOCALES.items():
        page, name, reference = render(root, meta, lang, first, fractions)
        out[prefix + ROUTE + 'index.html'] = page
        out[prefix + ROUTE + name] = reference
    out[ROUTE + pilot.FILE] = pilot.outcome_table(root)[0]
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
            raise SystemExit('Stale vendor scorecard file ' + path)
    print(f'Checked {len(pages)} vendor scorecard files.')
