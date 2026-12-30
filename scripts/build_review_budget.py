"""Generate review budgets from matched trials and an offline worksheet in three languages."""
import argparse
from base64 import b64encode
import csv
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-agent-review-budget/'
START = 'tools/compare-review-queues/'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/936f1843cecc2bed57eb940ef0ff346cdce7acc3/approvals/repeats/'
LICENSE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/936f1843cecc2bed57eb940ef0ff346cdce7acc3/approvals/Sierra-LICENSE.txt'
ARCHIVE = 'https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final'
PAPER = 'https://arxiv.org/abs/2506.07982'
KIT = 'Samadi-AI-Review-Budget-1.0.zip'
CAPACITY = 'tools/ai-review-capacity/'
AGENTS = ['claude-3-7-sonnet-20250219', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini-2025-04-14',
          'o4-mini-2025-04-16']


def require(ok, message):
    if not ok:
        raise ValueError(message)


STRESS_VERSION = '6aabcb8957b45fd9ef2e590bc0a4d12b0a359b92'
STRESS = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/' + STRESS_VERSION + '/approvals/stress/'
RAW = 'https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/' + STRESS_VERSION + '/'
STRESS_DATA = RAW + 'approvals/stress/'


def stress_peaks(cases):
    """For each swap allowance, maximize one trial total over all four targets."""
    require(cases and all(len(row) == 4 and all(type(n) is int and n >= 0 for n in row)
                          for row in cases.values()), 'Use four nonnegative counts per task')
    best = [0] * (len(cases) + 1)
    for i in range(4):
        total = sum(v[i] for v in cases.values())
        gains = sorted((max(v) - v[i] for v in cases.values()), reverse=True)
        for k, gain in enumerate([0] + gains):
            total += gain
            best[k] = max(best[k], total)
    return best


def stress_values(data):
    cases = {task: counts for (agent, task), (_, counts) in data.items() if agent == AGENTS[1]}
    peaks = stress_peaks(cases)
    totals = [sum(column) for column in zip(*cases.values())]
    require(len(cases) == 114 and totals == [171, 179, 175, 171]
            and cases['T096'] == [2, 0, 2, 3] and cases['T020'] == [1, 1, 1, 3],
            'Recheck the GPT-4.1 simulation before changing the example')
    first = totals[:]
    for k, task in enumerate(('T096', 'T020'), 1):
        gain = cases[task][3] - cases[task][1]
        first[1] += gain
        first[3] -= gain
        if k == 1:
            shifted = first[3]
        require(max(first) == peaks[k] and sum(first) == sum(totals), 'Check the swap')
    require(peaks[:3] == [179, 182, 184] and peaks[-1] == 207
            and first == [171, 184, 175, 166], 'Recheck the three capacity answers')
    return dict(observed=peaks[0], total=sum(totals), one=peaks[1], two=peaks[2],
                ceiling=peaks[-1], cap=180, gain=peaks[1]-peaks[0], gap=peaks[1]-180,
                start=totals[0], third=totals[2], fourth=totals[3], shifted=shifted)


def stress_url(lang):
    return STRESS + ('README.md' if lang == 'en' else 'README.' + lang + '.md')


def stress_section(lang, d, values):
    words = d['stress']
    def line(key):
        return escape(words[key].format(**values), quote=False)
    options = '\n'.join(
        f'<details><summary><strong>{line(key)}</strong></summary><p>{line(key+"Answer")}</p></details>'
        for key in ('one', 'two', 'ceiling'))
    return f"""<section id="stress" aria-labelledby="stress-title">
<h2 id="stress-title">{line("question")}</h2>
<p>{line("finding")}</p>
<p>{line("setup")}</p>
{options}
<p>{line("limits")}</p>
<p><a href="{stress_url(lang)}">{line("source")}</a> · <a href="{STRESS}METHOD.md">{line("how")}</a> · <a href="{STRESS_DATA}limits.csv">{line("csv")}</a></p>
<p><a href="{STRESS_DATA}Samadi-Review-Stress-1.0.zip">{line("test")}</a> · <a href="{RAW}references/by-result/stress.ris">{line("cite")}</a></p>
</section>"""


def reserve(cases):
    """Minimum constant check allowance per trial to cover the four observed trials."""
    pools = {}
    totals = [0] * 4
    fixed = 0
    for group, *counts in cases:
        require(len(counts) == 4 and type(group) is int and 1 <= group <= 1000, 'Invalid group')
        require(all(type(x) is int and 0 <= x <= 9999 for x in counts), 'Invalid count')
        fixed += max(counts)
        pool = pools.setdefault(group, [0] * 4)
        for i, n in enumerate(counts):
            pool[i] += n
            totals[i] += n
    shared = max(totals)
    grouped = sum(max(pool) for pool in pools.values())
    require(0 < len(cases) <= 1000 and shared <= grouped <= fixed, 'Check the review groups')
    return dict(tasks=len(cases), **{f'trial_{i+1}': t for i, t in enumerate(totals)},
                all_share=shared, grouped=grouped, separate=fixed)


def results(root, config):
    p = root / ROUTE / 'groups.csv'
    require(sha256(p.read_bytes()).hexdigest() == config['sources']['groups.csv'], 'Review the input')
    with p.open(encoding='utf-8', newline='') as stream:
        source = list(csv.DictReader(stream))
    data = {}
    for r in source:
        values = [int(r[f'requests_{i}']) for i in range(1, 5)]
        require(int(r['requests_range']) == max(values)-min(values) and 0 <= int(r['passes']) <= 4,
                'Review the matched trial counts')
        data[r['agent'], r['case']] = int(r['passes']), values
    tasks = [f'T{i:03}' for i in range(1, 115)]
    require(len(source) == 456 and set(data) == {(a, t) for a in AGENTS for t in tasks}, 'Incomplete trials')
    rows, sets = [], {}
    for agent in AGENTS:
        for subset in ('all', 'passing'):
            # Treat the two named tasks as one hypothetical pool where present.
            # Other task IDs each have a separate allowance.
            cases = [[14 if t == 'T075' else int(t[1:]), *data[agent, t][1]]
                     for t in tasks if subset == 'all' or data[agent, t][0] == 4]
            n = sum(len(set(row[1:])) > 1 for row in cases)
            counts = reserve(cases)
            rows.append(dict(agent=agent, subset=subset, varying=n,
                             **{('only_T014_T075_share' if k == 'grouped' else k): v
                                for k, v in counts.items()}))
            if agent == AGENTS[0]:
                sets[subset] = cases
    sets['pair'] = [row for row in sets['passing'] if row[0] == 14]
    pair = reserve(sets['pair'])
    full, sample = rows[:2]
    require(sets['pair'] == [[14, 2, 1, 1, 2], [14, 2, 3, 2, 2]], 'Check the two task histories')
    require([sample[f'trial_{i}'] for i in range(1, 5)] == [97]*4 and sample['tasks'] == 68
            and sample['varying'] == 6 and sample['only_T014_T075_share'] == 100
            and sample['separate'] == 101 and full['all_share'] == 185 and full['separate'] == 201,
            'Check every language before changing the example')
    values = dict(n=sample['tasks'], varied=sample['varying'], joint=sample['all_share'],
                  fixed=sample['separate'], mixed=sample['only_T014_T075_share'],
                  left=sample['tasks']-pair['tasks'], remainder=sample['separate']-pair['separate'],
                  together=pair['all_share'], apart=pair['separate'], tasks=full['tasks'],
                  peak=full['all_share'], separate=full['separate'], runs=4*len(source))
    values.update(stress_values(data))
    return rows, values, sets


def worksheet(root, config, lang, sets):
    text = (root / 'scripts/review-budget/worksheet.in').read_text(encoding='utf-8')
    d = config['languages'][lang]
    data = dict(d['sheet'], name=d['name'], title=d['title'], limit=d['limit'],
                url=SITE+LANG[lang]+ROUTE, ref=SOURCE+d['file'], lang=lang,
                dir='ltr' if lang == 'en' else 'rtl', digits=config['digits'][lang])
    for key, value in data.items():
        require(text.count('@@'+key+'@@') == (2 if key in ('title', 'name') else 1), 'Check local worksheet field ' + key)
        if key in ('bad', 'empty', 'digits'):
            require(not any(c in value for c in "'\\<>&\r\n"), 'Invalid script label')
        text = text.replace('@@'+key+'@@', escape(value))
    text = text.replace('@@sets@@', json.dumps(sets, separators=(',', ':')))

    def fingerprint(tag):
        code, = re.findall(f'<{tag}>(.*?)</{tag}>', text, re.S)
        return "'sha256-" + b64encode(sha256(code.encode()).digest()).decode() + "'"
    policy = ("default-src 'none'; script-src " + fingerprint('script') + '; style-src ' +
              fingerprint('style') + "; base-uri 'none'; form-action 'none'")
    text = text.replace('@@policy@@', policy)
    require('@@' not in text, 'Missing label')
    return text.encode()


def outputs(root):
    config = json.loads((root / 'locales/review-budget.json').read_text(encoding='utf-8'))
    rows, values, sets = results(root, config)
    out = {p+ROUTE+'index.html': render(root, config, values, k).encode() for k, p in LANG.items()}
    tab = io.StringIO()
    w = csv.DictWriter(tab, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    out[ROUTE+'budgets.csv'] = tab.getvalue().encode()
    package = {'budgets.csv': tab.getvalue().encode(), 'groups.csv': (root/ROUTE/'groups.csv').read_bytes()}
    for lang in LANG:
        package['Budget-'+lang+'.html'] = worksheet(root, config, lang, sets)
    memory = io.BytesIO()
    with ZipFile(memory, 'w') as archive:
        for name, blob in sorted(package.items()):
            entry = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, blob)
    out[ROUTE+KIT] = memory.getvalue()
    return out


def render(root, config, results, lang):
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
                 'citation': [study, ARCHIVE, PAPER, stress_url(lang), STRESS + 'METHOD.md']})
    if lang == 'en':
        tool['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        tool['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = tool
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    menu = ' · '.join(f'<a href="{page}#{section}">{e(label)}</a>' for section, label in [
        ('cases', 'jump'), ('example', 'walk'), ('research', 'proof')])
    menu += f' · <a href="{page}#stress">{escape(d["stress"]["jump"])}</a>'
    nice = lambda v: num(f'{v:,}').replace(',', ',' if lang == 'en' else '٬')
    values = {k: nice(v) for k, v in results.items()}
    text = lambda k: e(k).format(**values)
    choices = ''.join(
        f'<details><summary><strong>{e(key)}</strong></summary><p>{text(key+"Result")}</p></details>'
        for key in ('pooled', 'paired', 'fixed'))
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{text('intro')}</p>
<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e('credit')}</p>
<p>{menu}</p></div>
<div class="pair">
<section class="sheet" id="cases"><h2>{e('prompt')}</h2>
<p>{text('choose')}</p>
{choices}
<p>{e('rule')}</p></section>
<section class="summary"><h2>{e('unit')}</h2>
<p>{e('usage')}</p>
<p><a href="{SITE+ROUTE+KIT}" download>{e('offline')}</a></p>
<p>{e('privacy')}</p></section>
</div>
<div class="explain">
<section id="example"><h2>{e('example')}</h2>
<p>{text('story')}</p><p>{text('cross')}</p><p>{text('result')}</p>
<p><strong>{e('lesson')}</strong></p></section>
<section id="research"><h2>{e('research')}</h2>
<p>{text('observed')}</p><p>{text('test')}</p>
<p><a href="{SITE+ROUTE}groups.csv">{e('data')}</a> · <a href="{SITE+ROUTE}budgets.csv">{e('rows')}</a></p>
<p>{e('limit')}</p>
<p class="note">{e('creditLine')} <a href="{study}">{e('evidence')}</a> · <a href="{PAPER}">{e('original')}</a> · <a href="{LICENSE}" lang="en" dir="ltr">Sierra Research MIT</a></p></section>
{stress_section(lang, d, values)}
<section id="decision"><h2>{e('decide')}</h2>
<p>{e('next')}</p>
<p><a href="{here+CAPACITY}#example">{e('more')}</a> · <a href="{here}tools/">{e('guide')}</a></p></section></div>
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
    print('Checked eight review budgets and three offline worksheets.')
