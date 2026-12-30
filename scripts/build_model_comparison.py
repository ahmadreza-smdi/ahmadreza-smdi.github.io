"""Build the three model comparison guides from verified counts."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/compare-ai-models/'
START = 'tools/ai-use-by-technology/'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/routing-mix-v1.0.0/examples/mix/'
OFFLINE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/routing-mix-v1.0.0/Samadi-Compare-Two-Models.html'
PAPER = 'https://aclanthology.org/2020.nlp4convai-1.5/'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def facts(root, config):
    def read(name):
        p = root / ROUTE / name
        require(sha256(p.read_bytes()).hexdigest() == config['sources'][name], name)
        with p.open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f))

    sample = read('example.csv')
    require([d['category'] for d in sample] == ['delivery', 'returns'], 'Review example')
    m, a, b, x, n, c, d, y = [int(row[k]) for row in sample for k in
                             ('tested', 'old_correct', 'new_correct', 'target_weight')]
    old = Fraction(x*a, m) + Fraction(y*c, n)
    new = Fraction(x*b, m) + Fraction(y*d, n)
    tie = y * Fraction(d-c, n) / Fraction(a-b, m)
    match = tie * Fraction(a, m) + Fraction(y*c, n)
    require(m == n and b+d > a+c and old > new and tie == 2*y, 'Review explanation')
    require(all(v.denominator == 1 for v in (old, new, tie, match)), 'Review rounding')
    result = dict(m=m, a=a, b=b, x=x, n=n, c=c, d=d, y=y, old=int(old), new=int(new),
                  gap=b+d-a-c, tie=int(tie), match=int(match), count=int(tie+y))

    weights = read('weights.csv')
    require(len({v['category'] for v in weights}) == len(weights) == 77, 'Topic list')
    require({int(v['tested']) for v in weights} == {40}, 'Test sizes')
    aok = sum(int(r['old_correct']) for r in weights)
    bok = sum(int(r['new_correct']) for r in weights)
    delta = {r['category']: int(r['new_correct']) - int(r['old_correct']) for r in weights}
    key = {'unable_to_verify_identity', 'why_verify_identity'}
    require({k for k in delta if delta[k] == 5} == key and max(delta.values()) == 5
            and min(delta.values()) == -5, 'Check which categories a reversal requires')
    # Track counts of lowered weights, raised weights and signed score differences.
    states = Counter({(0, 0, 0): 1})
    for diff in delta.values():
        more = states.copy()
        for (down, up, score), count in states.items():
            if down < 2:
                more[down + 1, up, score - diff] += count
            if up < 2:
                more[down, up + 1, score + diff] += count
        states = more
    counts = {s: count for (lo, hi, s), count in states.items() if lo == hi == 2}
    rows = read('directions.csv')
    require(len(rows) == len(counts) and counts == {
        int(t['D']): int(t['direction_count']) for t in rows}, 'Direction counts')
    for t in rows:
        margin = bok - aok + Fraction(32 * int(t['D']), 40)
        require(margin == Fraction(t['new_minus_old_weighted_matches']) and margin
                and t['winner'] == ('new' if margin > 0 else 'old'), 'Margin check')
    wins = sum(int(t['direction_count']) for t in rows if t['winner'] == 'new')
    require((aok, bok, wins, sum(counts.values())) == (2461, 2446, 7, 8119650), 'Check findings')
    require(counts[20] == 1 and counts[19] == 6 and
            sum(x for x in sorted(delta.values())[:-2] if x == 4) == 0,
            'Verify both identity categories in every reversal')
    return dict(result, **routing_costs(weights, config['incoming']), tested=40, move=32, size=len(weights)*40, aok=aok, bok=bok,
                wins=wins, choices=sum(counts.values()))


def routing_costs(weights, incoming):
    """Price the same errors by the reference queue or the predicted queue."""
    missed = {r['category']: (int(r['tested']) - int(r['old_correct']),
                              int(r['tested']) - int(r['new_correct'])) for r in weights}
    require(len(weights) == len(missed) == len(incoming) and set(missed) == set(incoming),
            'Match each incoming error count to one reference topic')
    totals = tuple(map(sum, zip(*missed.values())))
    require(all(len(row) == 2 and all(type(n) is int and 0 <= n <= totals[i] - missed[topic][i]
                                     for i, n in enumerate(row)) for topic, row in incoming.items()),
            'Only errors on other topics can arrive here')
    require(tuple(map(sum, zip(*incoming.values()))) == totals, 'Account for every error once')

    def bill(row, price):
        return tuple(total + (price - 1) * count for total, count in zip(totals, row))

    def winners(price):
        for topic in sorted(missed):
            a, b = bill(missed[topic], price)
            c, d = bill(incoming[topic], price)
            if (a - b) * (c - d) < 0:
                yield topic

    flips = list(winners(5))
    require(not list(winners(2)) and flips and flips[0] == 'automatic_top_up', 'Review first reversal')
    first = flips[0]
    x, y = missed[first]
    u, v = incoming[first]
    a, b = totals
    require(x == y and u > v and a < b, 'Review explanation of costs')
    point = 1 + Fraction(b - a, u - v)
    require(point == Fraction(19, 4), 'Review break-even price')
    ra, rb = bill((x, y), 5)
    da, db = bill((u, v), 5)
    return dict(errorsA=a, errorsB=b, difference=b-a, common=x, wrongA=u, wrongB=v,
                refA=ra, refB=rb, destA=da, destB=db, changes=len(flips), topicCount=len(missed),
                atTie=int(bill((u, v), point)[0]))


SUPPLIER_TABLE = 'supplier-cases.csv'
SUPPLIER_ZIP = 'Samadi-AI-Vendor-Questions-1.0.zip'
FLIPS = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/'
FLIP_TAG = 'negative-flips-v1.0.0'
CALCULATOR = FLIPS + 'releases/download/' + FLIP_TAG + '/Samadi-Negative-Flips.html'


def flip_study(lang):
    guide = 'README.md' if lang == 'en' else 'README.' + lang + '.md'
    return FLIPS + 'blob/' + FLIP_TAG + '/examples/negative-flips/' + guide


def check_lists(rows):
    """Check all independent assignments to the five fixed IDs, including the mandatory case."""
    expected = 'abcab'
    before = 'aaabb'
    codes = set()
    matching = {}
    for row in rows:
        teams = ''.join(row['X'+str(i)] for i in range(1, 6))
        require(len(teams) == 5 and set(teams) <= set('abc') and teams not in codes,
                'Check one distinct complete list per row')
        codes.add(teams)
        changes = sum(a != b for a, b in zip(before, teams))
        correct = sum(t == b for t, b in zip(expected, teams))
        errors = sum(t == a and b != t for t, a, b in zip(expected, before, teams))
        gains = correct - 2 + errors
        other = changes - errors - gains
        match = (correct, changes, other) == (3, 4, 1)
        passes = teams[0] == 'a' and correct >= 3
        fields = ['correct', 'changed', 'changed_both_wrong', 'losses', 'fixes', 'report_match', 'passes_rule']
        require([int(row[k]) for k in fields] ==
                [correct, changes, other, errors, gains, int(match), int(passes)],
                'Check counts and decision for ' + teams)
        if match:
            matching[teams] = passes
    require(len(codes) == 3**5 and len(matching) == 12 and sum(matching.values()) == 6,
            'Review coverage of supplier claims')
    require(matching['abbaa'] and not matching['bbbab'], 'Check the two candidates')
    return dict(total=len(codes), matched=len(matching), passed=sum(matching.values()))


def supplier_counts(root, config, results):
    for name in (SUPPLIER_TABLE, SUPPLIER_ZIP):
        raw = (root / ROUTE / name).read_bytes()
        require(sha256(raw).hexdigest() == config['sources'][name], 'Check supplier evidence ' + name)
    with (root / ROUTE / SUPPLIER_TABLE).open(encoding='ascii', newline='') as f:
        summary = check_lists(csv.DictReader(f))
    # The tagged BANKING77 comparison switches from B to A on the same IDs.
    d = config['changesBA']
    net = results['aok'] - results['bok']
    decisive = d['changed'] - d['changedBothWrong']
    lost = (decisive-net) // 2
    require(2 * lost + net == decisive and (lost, net, results['size']) == (110, 15, 3080),
            'Check paired classification counts')
    return dict(summary, lost=lost, fix=lost+net, net=net, batchSize=results['size'])


def supplier_section(config, results, lang):
    text = config['languages'][lang]['supplier']
    digits = str.maketrans('0123456789', config['digits'][lang])
    def line(key):
        return escape(text[key].format(**{k: str(v).translate(digits) for k, v in results.items()}))
    return f"""<section id="supplier">
<h2>{line('question')}</h2>
<p>{line('lead')}</p>
<p><strong>{line('ask')}</strong></p>
<p>{line('request')}</p>
<p><a href="{SITE+ROUTE+SUPPLIER_ZIP}" download>{line('pack')}</a></p>
<p>{line('game')}</p>
<p>{line('first')} {line('second')}</p>
<details><summary><strong>{line('reveal')}</strong></summary><p>{line('answer')}</p></details>
<p>{line('finding')} <a href="{SITE+ROUTE+SUPPLIER_TABLE}">{line('csv')}</a></p>
<p>{line('rule')}</p>
<p>{line('proof')} <a href="{flip_study(lang)}">{line('study')}</a> · <a href="{CALCULATOR}">{line('calculator')}</a></p>
</section>"""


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
    study = SOURCE + ('README.md' if lang == 'en' else 'README.' + lang + '.md')
    tool = {k: tool[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    tool.update({'@type': 'WebPage', '@id': page + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['modified'], 'breadcrumb': {'@id': crumb['@id']},
                 'citation': [study, PAPER, d['errorSource'], flip_study(lang)]})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    menu = ' · '.join(f'<a href="{page}#{section}">{e(label)}</a>' for section, label in [
        ('cases', 'jump'), ('example', 'walk'), ('research', 'proof'), ('error-cost', 'errorJump')])
    menu += f' · <a href="{page}#supplier">{escape(d["supplier"]["jump"])}</a>'
    nice = lambda v: num(f'{v:,}').replace(',', ',' if lang == 'en' else '٬')
    values = {k: nice(v) for k, v in results.items()}
    text = lambda k: e(k).format(**values)
    choices = []
    for i in [6, 8, 10]:
        x, y, a, b = grid[i]
        label = e('scenario').format(x=nice(x), y=nice(y))
        answer = e('solution').format(a=nice(a), b=nice(b))
        choices.append(f'<details><summary><strong>{label}</strong></summary><p>{answer}</p></details>')
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('intro')}</p>
<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e('credit')}</p>
<p>{menu}</p></div>
<div class="pair">
<section class="sheet" id="cases"><h2>{text('prompt')}</h2>
<p>{e('choose')}</p>
{''.join(choices)}
<p><a href="{SITE+ROUTE}shop.csv" download>{e('rows')}</a></p></section>
<section class="summary"><h2>{e('unit')}</h2>
<p>{e('usage')} <a href="{OFFLINE}"><strong>{e('offline')}</strong></a></p>
<p><a href="{SITE+ROUTE}example.csv" download>{e('template')}</a></p></section>
</div>
<div class="explain">
<section id="example"><h2>{e('example')}</h2>
<p>{text('story')}</p><p>{text('forecast')}</p><p>{text('cross')}</p>
<p><strong>{e('lead')}</strong></p></section>
<section id="research"><h2>{e('research')}</h2>
<p>{text('observed')}</p><p>{text('test')}</p>
<p><a href="{study}">{e('evidence')}</a> · <a href="{SITE+ROUTE}weights.csv">{e('data')}</a> · <a href="{SITE+ROUTE}directions.csv">{e('counts')}</a></p>
<p>{e('limit')}</p>
<p class="note">{e('creditLine')} <a href="{PAPER}">{e('original')}</a> · <a href="https://creativecommons.org/licenses/by/4.0/" dir="ltr">CC BY 4.0</a></p></section>
<section id="error-cost"><h2>{e('errorHeading')}</h2>
<p>{text('errorAnswer')}</p>
<p>{text('errorReference')}</p>
<p>{text('errorDest')}</p>
<p>{text('errorLimit')}</p>
<p><a href="{e('errorSource')}">{e('errorStudy')}</a> · <a href="{e('errorCases')}">{e('errorData')}</a> · <a href="{e('errorCalculator')}">{e('errorReader')}</a></p></section>
{supplier_section(config, results, lang)}
<section id="decision"><h2>{e('decide')}</h2>
<p>{e('next')}</p>
<p><a href="{here}tools/">{e('guide')}</a> · <a href="{here}tools/ai-review-capacity/">{e('more')}</a></p></section></div>
</div>
""" + mark + tail


def cases(f):
    batch = f['batch']
    grid = []
    for x in range(0, batch + 1, 100):
        y = batch - x
        a = Fraction(x*f['a'], f['m']) + Fraction(y*f['c'], f['n'])
        b = Fraction(x*f['b'], f['m']) + Fraction(y*f['d'], f['n'])
        require(a.denominator == b.denominator == 1, 'Expected whole scores')
        grid.append((x, y, int(a), int(b)))
    require(len(grid) == 13 and grid[6][2] < grid[6][3]
            and grid[8][2] == grid[8][3] and grid[10][2] > grid[10][3], 'Review the shop cases')
    return grid


def outputs(root):
    config = json.loads((root / 'locales/model-comparison.json').read_text(encoding='utf-8'))
    results = facts(root, config)
    results['batch'] = 1200
    results.update(supplier_counts(root, config, results))
    grid = cases(results)
    out = {p + ROUTE + 'index.html': render(root, config, results, grid, k).encode('utf-8')
           for k, p in LANG.items()}
    table = 'deliveries,returns,expected_A,expected_B\n'
    out[ROUTE + 'shop.csv'] = (table + ''.join(','.join(map(str, r)) + '\n' for r in grid)).encode('utf-8')
    return out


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
    print('Checked three comparisons, the shop example and the complete distribution of four-topic shifts.')
