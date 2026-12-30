"""Build the three review queue guides and every feasible partial check."""
import argparse
import csv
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


def outputs(root):
    config = json.loads((root / 'locales/review-queues.json').read_text(encoding='utf-8'))
    f = results(root, config)
    grid = list(cases(f))
    require(len(grid) == 351, 'Review the number of cases')
    out = {p + ROUTE + 'index.html': render(root, config, f, grid, k).encode('utf-8')
           for k, p in LANG.items()}
    head = 'checked_B_only,errors_found_B_only,remaining_B_only,A_errors,B_min_errors,B_max_errors,possible_leader\n'
    out[ROUTE + 'remaining.csv'] = (head + ''.join(','.join(map(str, r)) + '\n' for r in grid)).encode('utf-8')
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
    study = SOURCE + ('README.md' if lang == 'en' else 'README.' + lang + '.md')
    tool = {k: tool[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    tool.update({'@type': 'WebPage', '@id': page + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['created'], 'breadcrumb': {'@id': crumb['@id']},
                 'citation': [study, UCI, PAPER]})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    menu = ' · '.join(f'<a href="{page}#{section}">{e(label)}</a>' for section, label in [
        ('cases', 'jump'), ('example', 'walk'), ('research', 'proof')])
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
<p><strong>{e('lesson')}</strong></p></section>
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
    print('Checked 48 partial-label comparisons and all 351 possible file counts for the review example.')
