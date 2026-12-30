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


def export_rows(root, meta):
    """Independently count the first lower row from the pinned ranking inputs."""
    from collections import Counter
    from decimal import Decimal, ROUND_HALF_EVEN
    from io import StringIO
    from zipfile import ZipFile

    folder = root / ROUTE
    name = 'export-depth.csv'
    archive = 'Samadi-Export-Depth-1.0.zip'
    for asset in (name, archive):
        require(hashlib.sha256((folder / asset).read_bytes()).hexdigest() == meta['hashes'][asset],
                'Recheck the score export ' + asset)
    raw = (folder / name).read_bytes()
    with ZipFile(folder / archive) as kit:
        require(sorted(kit.namelist()) == sorted([
            name, 'README.md', 'Check.html', 'scores.csv', 'edits.csv', 'export_depth.py',
            'test_export_depth.py']) and kit.read(name) == raw, 'Check export tool files')

        def source(file, digest):
            blob = kit.read(file)
            require(hashlib.sha256(blob).hexdigest() == digest, 'Check the ranking inputs')
            return csv.DictReader(StringIO(blob.decode('ascii')))

        edits = list(source('edits.csv', 'be80eb204acda93c6b8b8a61366bb0174cc621cd26bc4ac27145b9f201550863'))
        scores = defaultdict(dict)
        answers = {}
        for r in source('scores.csv', 'eb8f3aef6a75f5d8a61c82a9fbf9acdd5e6d46ed1e16c35fc2373a8e7eaa3446'):
            q, doc = r['qid'], r['doc']
            answers[q] = r['answer']
            a, b = Decimal(r['title']), Decimal(r['example'])
            scores[q][doc] = tuple(int(v.quantize(Decimal('.01'), rounding=ROUND_HALF_EVEN) * 100)
                                   for v in (a, max(a, b)))

    indexes = set()
    for r in edits:
        start = frozenset(r['start'].split())
        indexes.update([start, start | {r['add']}])
    require(len(scores) == 144 and len(edits) == 2608 and len(indexes) == 1910,
            'Check distinct question and index pairs')

    counts, targets, questions = Counter(), Counter(), Counter()
    for q, pairs in scores.items():
        for index in indexes:
            ranked = sorted((v[doc in index] for doc, v in pairs.items()), reverse=True)
            lower = 4
            while lower <= len(ranked) and ranked[lower - 1] == ranked[2]:
                lower += 1
            require(lower <= len(ranked), 'Check for an exhausted ranking')
            counts[lower] += 1
            wanted = answers[q]
            if lower > 4 and pairs[wanted][wanted in index] == ranked[2]:
                targets[lower] += 1
                questions[q] += 1
    require(sorted(counts) == [4, 5, 6, 7, 8] and sum(targets.values()) == 669
            and len(questions) == 5 and counts[4] == 247821, 'Recheck the export findings')
    columns = ['export_rows', 'first_lower_here', 'still_open', 'first_lower_here_with_target_in_cutoff_tie']
    expected = [[n, counts[n], sum(c for i, c in counts.items() if i > n), targets[n]]
                for n in sorted(counts)]
    require(list(csv.reader(StringIO(raw.decode('ascii')))) ==
            [columns] + [list(map(str, row)) for row in expected], 'Recheck export depth rows')
    return [(n, pending) for n, _, pending, _ in expected]


def order_rows(root, meta):
    """Check all six positions against the original keys before rendering."""
    import io
    import zipfile
    work = root / ROUTE
    data = work / 'review-order.csv'
    archive = work / 'Samadi-Review-Order-1.0.zip'
    for f in (data, archive):
        require(hashlib.sha256(f.read_bytes()).hexdigest() == meta['hashes'][f.name],
                'Reproduce the review order study')
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None and z.read(data.name) == data.read_bytes()
                and z.read('same-total.csv') == (work / 'same-total.csv').read_bytes(),
                'Check the review order package and original judgments')
        pairs = list(csv.DictReader(io.StringIO(z.read('paired-checks.csv').decode())))
    keys = list(csv.DictReader((work / 'same-total.csv').read_text(encoding='utf-8').splitlines()))
    orders = list(csv.DictReader(data.read_text(encoding='utf-8').splitlines()))
    require(len(orders) == 60 and len(pairs) == 640 and len(keys) == 64,
            'Expect ten weights on the same keys')
    gains = ['q043_ar-1B', 'q106_ar-1B', 'q108_fa-1B', 'q131_fa-1B', 'q143_ar-1B']
    loss = 'q095_fa-1B'

    def stop(key, position, weight):
        labels = list(gains)
        labels.insert(position - 1, loss)
        floor, ceiling = 4 - weight, 9
        used = 0
        for label in labels:
            if floor > 0 or ceiling <= 0:
                break
            value = weight if label == loss else 1
            if key[label] == '1':
                floor += value
            else:
                ceiling -= value
            used += 1
        require(floor > 0 or ceiling <= 0, 'Unresolved decision')
        require((floor > 0) == (int(key['gains']) > weight * int(key['losses'])),
                'Early decision differs from full key')
        return used

    paired = []
    for weight in range(1, 11):
        decisions = [int(k['gains']) - weight * int(k['losses']) for k in keys]
        changes = sum(s > 0 for s in decisions)
        groups = [[stop(k, pos, weight) for k in keys] for pos in range(1, 7)]
        for position, group in enumerate(groups, 1):
            values = [weight, position, 120, 64, changes, 64 - changes, sum(group),
                      max(group), sum(n <= 1 for n in group), sum(n <= 2 for n in group),
                      group[0], min(map(sum, groups))] + [group.count(i) for i in range(7)]
            row = orders[(weight - 1) * 6 + position - 1]
            require(list(map(int, row.values())) == values, 'Recheck the order counts')
        for i, key in enumerate(keys):
            values = [weight, key['case'], key['gains'], key['losses'], decisions[i],
                      'switch' if decisions[i] > 0 else 'keep', groups[0][i], groups[-1][i]]
            require(list(pairs[(weight - 1) * 64 + i].values()) == list(map(str, values)),
                    'Recheck the paired comparison')
            if weight == 5:
                paired.append(groups[-1][i] - groups[0][i])
    main = orders[24:30]
    require([int(r['checks_total']) for r in main] == [176, 208, 224, 232, 236, 240]
            and all(r['max_checks'] == '6' for r in main)
            and sum(x > 0 for x in paired) == 34 and paired.count(0) == 4
            and sum(x < 0 for x in paired) == 26 and keys[3]['case'] == 'case-03'
            and paired[3] == -1 and orders[18]['checks_total'] == orders[23]['checks_total'] == '126',
            'Check visible claims before publishing')
    return main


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



def repair_rows(root, meta):
    """Check all follow-up rows before showing the two examples."""
    source = root / ROUTE / 'repair-checks.csv'
    require(hashlib.sha256(source.read_bytes()).hexdigest() == meta['hashes'][source.name],
            'Review the search repair data')
    fields = ('source_line first second original edit candidate prior_union open_original_losses '
              'lost_gains lost_shared missed_in_all_three last_kept both_kept').split()
    with source.open(encoding='ascii', newline='') as stream:
        parsed = csv.DictReader(stream)
        require(parsed.fieldnames == fields, 'Check repair columns')
        rows = list(parsed)
    require(len(rows) == 133, 'Review all 19 edits and seven choices per edit')
    totals = [0, 0]
    for line, row in enumerate(rows, 2):
        require(None not in row and all(v is not None for v in row.values()), 'Incomplete search row')
        require(row['first'] in ('1B', '5A') and re.fullmatch('[1-8][AB]', row['second'])
                and row['first'] != row['second'], 'Check repair topics')
        a, b, c, union, pending, gains, shared, missed, last, both = [int(row[k]) for k in fields[3:]]
        required = union - pending - gains - shared
        require(int(row['source_line']) == line and 0 <= a < b <= union <= 144 and union - b == 2
                and 0 <= pending <= 2 and 0 <= gains <= union - a and 0 <= shared <= a - 2
                and 0 <= required <= c <= 144 and 0 <= missed == 144 - union - (c - required)
                and last == int(not (gains or shared)) and both == int(required == union),
                'Check retained answers on line ' + str(line))
        totals[0] += last
        totals[1] += both
    require(totals == [44, 4], 'Recheck the comparison with two earlier versions')
    result = []
    for line, key, topic, correct, pending in [(69, 'taxiRepair', '5B', 83, 2),
                                                (65, 'cardRepair', '1A', 86, 0)]:
        row = rows[line - 2]
        require([row[k] for k in ('first', 'second', 'original', 'edit', 'prior_union', 'last_kept')]
                == ['1B', topic, '79', '83', '85', '1'] and int(row['candidate']) == correct
                and int(row['open_original_losses']) == pending, 'Review the ATM examples')
        result.append((key, int(row['candidate']), int(row['open_original_losses'])))
    return result


def render(root, meta, lang, first, fractions, depth):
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
    ranking = GITHUB + 'blob/ranking-ties-v1.0.0/ranking-ties/'
    repair_root = GITHUB + 'blob/search-repair-v1.0.0/'
    repair_guide = repair_root + ('REPAIR.md' if lang == 'en' else GUIDES[lang] + '#repair')
    reader_file = GITHUB + 'releases/download/search-repair-v1.0.0/Samadi-Search-Repair.html'
    source = GITHUB + 'blob/display-depth-v1.0.0/depth/results/screen/cases.csv'
    downloads = [dict({'@type': 'DataDownload'}, name=d[label],
                      contentUrl=HOST + ROUTE + file, encodingFormat=mime)
                 for label, file, mime in [('data', 'same-total.csv', 'text/csv'),
                                            ('rebuild', 'Samadi-Search-Judgments-1.0.zip', 'application/zip'),
                                            ('csvOrder', 'review-order.csv', 'text/csv'),
                                            ('zipOrder', 'Samadi-Review-Order-1.0.zip', 'application/zip'),
                                            ('csvCases', 'export-depth.csv', 'text/csv'),
                                            ('getCases', 'Samadi-Export-Depth-1.0.zip', 'application/zip'),
                                            ('csvRepair', 'repair-checks.csv', 'text/csv')]]
    dataset.update(name=d['title'], description=d['scope'], isBasedOn=[
        source, SOURCES + 'results/same-total.csv', SOURCES + 'results/review-first.csv',
        ranking + 'scores.csv', ranking + 'edits.csv', repair_root + 'results/repairs.csv',
        repair_root + 'results/retention.csv'],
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
                       [('question', 'try'), ('results', 'proof'), ('review-order', 'jump'),
                        ('checker', 'cta'), ('export', 'jumpCases'),
                        ('repair', 'jumpRepair'), ('cite', 'cite')])
    matrix = table(d['captionOrder'], d['headsOrder'].split('~'),
                   [(number(r['q095_position']), number(r['checks_total']), number(r['by_two']))
                    for r in order_rows(root, meta)])
    exported = table(d['captionCases'], d['headsCases'].split('~'),
                     [(number(n), number(open_lists)) for n, open_lists in depth])
    repairs = table(d['captionRepair'], d['headersRepair'].split('~'),
                    [(d[key], number(correct), number(pending))
                     for key, correct, pending in repair_rows(root, meta)])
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
<h3>{e('decision')}</h3><p>{e('advice')}</p>
<p>{e('ragContext')} {link(here+'tools/rag-hit-rate/#compare','ragDepth')}</p>
<p>{e('rankIntro')} {link(here+'tools/mrr-calculator/','rankLink')}</p></section>
<section class="block" id="review-order"><div><h2>{e('heading')}</h2>
<p>{e('answerOrder')}</p>
<p>{e('decisionOrder')}</p>
<p>{e('exampleOrder')}</p></div>
<figure>{matrix}<p>{e('exceptionOrder')}</p></figure></section>
<div class="narrow">
<p>{e('methodOrder')}</p>
<p>{link(HOST+ROUTE+'review-order.csv','csvOrder')} · {link(SOURCES+'results/review-first.csv','basisOrder')}</p>
<p>{link(HOST+ROUTE+'Samadi-Review-Order-1.0.zip','zipOrder')}</p>
<p>{e('useOrder')}</p></div>
<section class="narrow" id="checker"><h2>{e('get')}</h2>
<p>{e('step')}</p>
<div class="actions">{link(FILES+'Samadi-Search-Judgments.html','reader')} {link(HOST+ROUTE+'Samadi-Search-Judgments-1.0.zip','rebuild')}</div>
<p>{link(SOURCES+GUIDES[lang],'link')} · {link(FILES+'Samadi-Search-Judgments-1.0.zip','mirror')}</p></section>
<section class="block" id="export"><div><h2>{e('headingCases')}</h2>
<p>{e('answerCases')}</p>
<p>{e('taskCases')}</p></div>
<figure>{exported}<p>{e('limitCases')}</p></figure></section>
<div class="narrow">
<p>{e('stepCases')}</p>
<p>{link(HOST+ROUTE+'Samadi-Export-Depth-1.0.zip','getCases')} · {link(HOST+ROUTE+'export-depth.csv','csvCases')}</p>
<p>{e('useCases')} {link(ranking+GUIDES[lang],'sourceCases')}</p></div>
{section(root, ROUTE, lang)}
<section class="block" id="repair"><div><h2>{e('headingRepair')}</h2>
<p>{e('answerRepair')}</p><p>{e('taskRepair')}</p></div>
<figure>{repairs}<p>{e('scopeRepair')}</p></figure></section>
<div class="narrow">
<p>{e('findingRepair')}</p>
<p>{e('limitRepair')}</p>
<p>{link(reader_file, 'getRepair')} · {link(HOST+ROUTE+'repair-checks.csv', 'csvRepair')}</p>
<p>{e('useRepair')} {link(repair_guide, 'linkRepair')}</p></div>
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
    depth = export_rows(root, meta)
    out = {}
    for lang, prefix in LOCALES.items():
        page, name, reference = render(root, meta, lang, first, fractions, depth)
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
