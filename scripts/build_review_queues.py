"""Build the three review queue guides and every feasible partial check."""
import argparse
import csv
import io
import zipfile
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/compare-review-queues/'
START = 'tools/compare-ai-models/'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/review-switch-v1.0.0/review-switch/'
OFFLINE = 'https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch.html'
PAPER = 'https://aclanthology.org/2020.nlp4convai-1.5/'
UCI = 'https://doi.org/10.24432/C5J30W'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def results(root, config):
    p = root / ROUTE / 'examples.csv'
    require(sha256(p.read_bytes()).hexdigest() == config['sources']['examples.csv'], 'Review the source data')
    with p.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    data = {(r['example'], r['view']): r for r in rows}
    require(len(rows) == len(data) == 48, 'Review the worked comparisons')

    def complete(key):
        row = data[key, 'complete']
        before = data[key, 'current']
        after = data[key, 'union']
        value = {column: int(row[column]) for column in row if column not in ('example', 'result', 'view')}
        require(value['unresolved_total'] == 0 and value['slots_a'] == value['slots_b'], key)
        a = value['both_errors'] + value['current_errors']
        b = value['both_errors'] + value['proposed_errors']
        require(value['min_a'] == a and value['min_b'] == b, key)
        require(value['total'] == sum(value[g + '_cases'] for g in ('both', 'current', 'proposed', 'neither')), key)
        require(value['current_cases'] == value['proposed_cases'] and
                value['both_cases'] + value['current_cases'] == value['slots_a'], key)
        require(int(before['min_b']) == value['both_errors'] and
                int(before['max_b']) == value['both_errors'] + value['proposed_cases'], key)
        require(int(after['delta_low']) == int(after['delta_high']) == b - a, key)
        return value

    for key in {k for k, view in data}:
        complete(key)
    v = complete('property-30-20')
    s = complete('support-all-words-pairs')
    unique = v['current_errors']
    new = v['proposed_cases']
    # Stop on the first strict lead, not merely when a tie is possible.
    win = unique + 1
    lose = new - unique + 1
    checked = 20
    require(v['proposed_errors'] == unique and 0 < unique < checked < new, 'Review the tie')
    require((new, win, lose, v['min_a']) == (25, 9, 18, 15), 'Review the early stopping conditions')
    require(s['proposed_errors'] > s['current_errors'], 'Review the support result')
    return dict(a=v['min_a'], total=v['total'], slots=v['slots_a'], shared=v['both_errors'],
                common=v['both_cases'], lost=unique, extra=new, outside=v['neither_cases'],
                outsideErrors=v['neither_errors'], cut=20, win=win, lose=lose, clean=new-unique,
                checked=checked, left=new-checked, tickets=s['total'], capacity=s['slots_a'],
                added=s['proposed_cases'], addedErrors=s['proposed_errors'],
                removedErrors=s['current_errors'], threshold=s['current_errors']+1,
                gain=s['proposed_errors']-s['current_errors'])


def cases(f):
    """Enumerate possible states as counts, without probabilities or replacement."""
    n = f['extra']
    for checked in range(n + 1):
        for errors in range(checked + 1):
            left = n - checked
            lo = f['shared'] + errors
            hi = lo + left
            status = ('A' if hi < f['a'] else 'B' if lo > f['a'] else
                      'tie' if lo == hi else 'A_or_tie' if hi == f['a'] else
                      'B_or_tie' if lo == f['a'] else 'undecided')
            yield checked, errors, left, f['a'], lo, hi, status


def expansion(root, config):
    """Rebuild the four review lists from scores, using the original sale ID for ties."""
    for name in ('review-capacity.csv', 'property-sources.ris'):
        require(sha256((root / ROUTE / name).read_bytes()).hexdigest() == config['sources'][name],
                'Recheck the valuation sources')
    with (root / ROUTE / 'review-capacity.csv').open(encoding='utf-8', newline='') as stream:
        sales = list(csv.DictReader(stream))
    require(len(sales) == len({int(r['id']) for r in sales}) == 157, 'Check sale IDs')
    periods = sorted({r['period'] for r in sales})
    require(len(periods) == 4, 'Check the test periods')
    for s in sales:
        actual = int(s['unit_price_x100'])
        require(actual > 0 and int(s['large_error']) == (5 * abs(int(s['estimate_x100']) - actual) >= actual),
                'Check the unit price threshold')
    require(sum(int(s['large_error']) for s in sales) == 37, 'Check all large errors')
    counts = {}
    groups = []
    for rule, score in (('distance', 'distance_mm'), ('spread', 'price_range_x100')):
        initial, extra = {}, {}
        for period in periods:
            batch = sorted((s for s in sales if s['period'] == period),
                           key=lambda s: (-int(s[score]), int(s['id'])))
            lower, upper = len(batch) // 5, 3 * len(batch) // 10
            for cut in (lower, upper):
                if batch[cut - 1][score] == batch[cut][score]:
                    tied = [s for s in batch if s[score] == batch[cut][score]]
                    require(len({s['large_error'] for s in tied}) == 1, 'Check tie sensitivity')
            for rank, s in enumerate(batch, 1):
                group = 'initial' if rank <= lower else 'added' if rank <= upper else 'outside'
                require((int(s['places_20']), int(s['places_30']), int(s[rule + '_rank']), s[rule + '_group'])
                        == (lower, upper, rank, group), 'Check each sale against its period')
                if rank <= upper:
                    dest = initial if rank <= lower else extra
                    dest[int(s['id'])] = int(s['large_error'])
        require((len(initial), len(extra)) == (29, 16), 'Review the capacity change')
        counts[rule] = sum(initial.values()), sum(extra.values())
        groups.append(set(extra))
    require(counts == {'distance': (13, 2), 'spread': (9, 6)} and groups[0] & groups[1] == {378},
            'Review the additional files')
    return dict(oldslots=len(initial), more=len(extra), oldfar=counts['distance'][0],
                oldwide=counts['spread'][0], far=counts['distance'][1], wide=counts['spread'][1])



NEXT = 'Samadi-Next-Reviews-1.0.zip'
PIN = '7c6285cb913ab121813df8bb55e24603bd4deab0'
EVIDENCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/' + PIN + '/property/extra-reviews/'


def extra_cases(root, config):
    """Use the verified ranks, keep the same initial IDs and fill only the new places."""
    with (root / ROUTE / 'review-capacity.csv').open(encoding='utf-8', newline='') as stream:
        sales = list(csv.DictReader(stream))
    reference = (root / ROUTE / 'next-reviews.ris').read_bytes()
    require(sha256(reference).hexdigest() == config['sources']['next-reviews.ris']
            and PIN.encode() in reference, 'Review the fixed-list citation')
    data = [dict(locked=['Q1', 'Q2'], first=['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6'],
                 other=['Q2', 'Q6', 'Q1', 'Q4', 'Q5', 'Q3'], slots=2)]
    initial, keep, change, common = set(), set(), set(), set()
    for period in sorted({s['period'] for s in sales}):
        rows = [s for s in sales if s['period'] == period]
        a = [s['id'] for s in sorted(rows, key=lambda x: int(x['distance_rank']))]
        b = [s['id'] for s in sorted(rows, key=lambda x: int(x['spread_rank']))]
        held = a[:len(rows) // 5]
        count = len(rows) * 3 // 10 - len(held)
        # Compare the same files at the first stage even when the second ranking changes.
        left = set(a[len(held):len(held) + count])
        right = set([x for x in b if x not in held][:count])
        require(len(left) == len(right) == count and not (set(held) & (left | right)), 'Check extra IDs')
        err = [s['id'] for s in rows if int(s['large_error'])]
        data.append(dict(locked=held, first=a, other=b, slots=count, errors=err))
        initial.update(set(held).intersection(err))
        keep.update(left.intersection(err))
        change.update(right.intersection(err))
        common.update(left & right)
    require([len(v['locked']) for v in data[1:]] == [5, 11, 9, 4]
            and [v['slots'] for v in data[1:]] == [3, 6, 5, 2], 'Check period capacities')
    require(len(initial) == 13 and keep == {'216', '313'} and change == {'48', '221', '324', '372', '380'}
            and common == {'43', '101', '15'}, 'Compare with the published selections')
    return data, dict(fixed=len(initial), retained=len(keep), switched=len(change), overlap=len(common),
                      keepTotal=len(initial | keep), changeTotal=len(initial | change))


def worksheet(root, config, examples):
    template = (root / 'scripts/review-queues/next.in').read_text(encoding='utf-8')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        for lang in LANG:
            words = config['worksheet'][lang]
            require(set(words) == set(config['worksheet']['en']) and all(words.values()), 'Complete worksheet labels')
            data = dict(words=words, examples=examples, digits=config['digits'][lang])
            text = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
            values = dict(LANG=lang, DIR='ltr' if lang == 'en' else 'rtl', JSON=text,
                          TITLE=escape(words['title'] + ' | ' + words['author']), NOSCRIPT=escape(words['noscript']))
            page = template
            for key, value in values.items():
                marker = '@@' + key + '@@'
                require(page.count(marker) == 1, 'Check template slot ' + key)
                page = page.replace(marker, value)
            require('@@' not in page, 'Unfilled template slot')
            item = zipfile.ZipInfo('Next-' + lang + '.html', (2026, 12, 30, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, page.encode('utf-8'))
    return buffer.getvalue()


def outputs(root):
    config = json.loads((root / 'locales/review-queues.json').read_text(encoding='utf-8'))
    f = results(root, config)
    f.update(expansion(root, config))
    samples, totals = extra_cases(root, config)
    f.update(totals)
    grid = list(cases(f))
    require(len(grid) == 351, 'Review the number of cases')
    out = {p + ROUTE + 'index.html': render(root, config, f, grid, k).encode('utf-8')
           for k, p in LANG.items()}
    head = 'checked_B_only,errors_found_B_only,remaining_B_only,A_errors,B_min_errors,B_max_errors,possible_leader\n'
    out[ROUTE + 'remaining.csv'] = (head + ''.join(','.join(map(str, r)) + '\n' for r in grid)).encode('utf-8')
    out[ROUTE + NEXT] = worksheet(root, config, samples)
    return out


def render(root, config, results, grid, lang):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    template = (root / prefix / START / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Review title and author')
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Review canonical')
    pre = pre.replace(escape(tool['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), e('title') + ' | ' + escape(author))
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)

    page = here + ROUTE
    guide = 'README.md' if lang == 'en' else 'README.' + lang + '.md'
    study = SOURCE + guide
    tool = {k: tool[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    tool.update({'@type': 'WebPage', '@id': page + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['modified'], 'breadcrumb': {'@id': crumb['@id']},
                 'citation': [study, UCI, PAPER, EVIDENCE + guide]})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    menu = ' · '.join(f'<a href="{page}#{section}">{e(label)}</a>' for section, label in [
        ('cases', 'jump'), ('example', 'walk'), ('next-reviews', 'toc'), ('research', 'proof')])
    nice = lambda v: num(f'{v:,}').replace(',', ',' if lang == 'en' else '٬')
    values = {k: nice(v) for k, v in results.items()}
    text = lambda k: e(k).format(**values)
    choices = []
    for count, label, key in [(2, 'A', 'behind'), (5, 'undecided', 'open'), (9, 'B', 'ahead')]:
        row, = [v for v in grid if v[:2] == (results['checked'], count)]
        require(row[-1] == label, 'Check the outcome for the selected case')
        params = dict(values, found=nice(count), lo=nice(row[4]), hi=nice(row[5]))
        question = e('scenario').format(**params)
        answer = e('solution').format(**params) + text(key)
        choices.append(f'<details><summary><strong>{question}</strong></summary><p>{answer}</p></details>')
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('intro')}</p>
<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e('credit')}</p>
<p>{menu}</p></div>
<div class="pair">
<section class="sheet" id="cases"><h2>{text('prompt')}</h2>
<p>{text('choose')}</p>
{''.join(choices)}
<p>{text('formula')} <a href="{SITE+ROUTE}remaining.csv" download>{e('rows')}</a></p></section>
<section class="summary"><h2>{e('unit')}</h2>
<p>{e('usage')}</p><p>{e('bounds')} <a href="{OFFLINE}">{e('offline')}</a></p></section>
</div>
<div class="explain">
<section id="example"><h2>{text('example')}</h2>
<p>{text('story')}</p><p>{text('forecast')}</p><p>{text('cross')}</p>
<p><strong>{e('lesson')}</strong></p>
<p id="more-reviews">{text('change')} <a href="{SITE}{e('article')}#more-reviews">{e('details')}</a></p>
<p><a href="{SITE+ROUTE}review-capacity.csv" download>{text('casesFile')}</a> · <a href="{SITE+ROUTE}property-sources.ris" download>{e('referencesFile')}</a></p></section>
<section id="next-reviews"><h2>{text('heading')}</h2>
<p>{text('answer')}</p><p>{text('compare')}</p>
<p>{e('why')} <a href="{EVIDENCE}{guide}">{e('proofNew')}</a></p>
<p><a href="{SITE+ROUTE}{NEXT}" download>{e('worksheet')}</a>. {e('usageNext')}</p>
<p><a href="{EVIDENCE}extra-reviews.ipynb">{e('codeLink')}</a> · <a href="{SITE+ROUTE}next-reviews.ris" download>{e('refLabel')}</a></p></section>
<section id="research"><h2>{e('research')}</h2>
<p>{text('observed')}</p><p>{text('test')}</p>
<p><a href="{study}">{e('evidence')}</a> · <a href="{SITE+ROUTE}examples.csv">{e('data')}</a></p>
<p>{e('limit')}</p>
<p class="note">{e('creditLine')} <a href="{UCI}">{e('sales')}</a> · <a href="{PAPER}">{e('original')}</a> · <a href="https://creativecommons.org/licenses/by/4.0/" dir="ltr">CC BY 4.0</a></p></section>
<section id="decision"><h2>{e('decide')}</h2>
<p>{e('next')}</p>
<p><a href="{here}tools/">{e('guide')}</a> · <a href="{here}{START}">{e('more')}</a></p></section></div>
</div>
""" + mark + tail


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, blob in outputs(ROOT).items():
        target = ROOT / name
        if args.write:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(blob)
        elif not target.is_file() or target.read_bytes() != blob:
            raise SystemExit('Rebuild after reviewing ' + name)
    print('Checked 48 comparisons, 351 partial counts and four second rounds in all three languages.')
