"""Reproduce the SQL review exercise and its three language editions."""
from collections import Counter
import csv
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile
import argparse

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
START = 'tools/ai-document-sample/'
ROUTE = 'tools/ai-sql-join-check/'
TABLE = 'metro-swaps.csv'
KIT = 'Samadi-SQL-Join-Check-1.0.zip'
CENSUS = 'https://api.census.gov/data/2024/acs/acs1/groups/B25070.html'
SQL = 'https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/example.sql'
DOCS = 'https://www.sqlite.org/lang_aggfunc.html'
METHOD = 'https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/blob/main/scripts/build_sql_join_check.py'
DIGEST = 'f13668f3afeba5dfcffb0087b4a77f4834fe268ac260ecceb82f8701c438e608'
GUIDES = {'en': 'https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/README.md', 'fa': 'https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/README.fa.md', 'ar': 'https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/README.ar.md'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def swaps(metros, areas):
    """Count both directions per row. Divide the column sums by two for unique pairs."""
    amounts = {r['cbsa']: int(r['units']) for r in metros}
    require(len(metros) == len(amounts), 'Source IDs must be unique')
    require(len(areas) == len({r['hud_area'] for r in areas}), 'Repeated area key')
    counts = Counter(r['cbsa'] for r in areas)
    matched = {k: v for k, v in amounts.items() if counts[k]}
    require(len(matched) >= 2, 'Need two eligible metros')
    for key, value in sorted(matched.items()):
        diffs = [abs(value - n) for k, n in matched.items() if k != key]
        yield key, value, counts[key], len(diffs), sum(x > 0 for x in diffs), max(diffs)


def report(blob):
    require(sha256(blob).hexdigest() == DIGEST, 'Unexpected example archive')
    with ZipFile(io.BytesIO(blob)) as archive:
        def read(name):
            return list(csv.DictReader(io.StringIO(archive.read(name).decode('utf-8-sig'))))
        rows = list(swaps(read('metros.csv'), read('areas.csv')))
    require(len(rows) == 386 and sum(r[1] for r in rows) == 38677565, 'Metro total')
    require(sum(r[3] for r in rows) == 2 * 74305 and sum(r[4] for r in rows) == 2 * 74304, 'Pairs')
    require([(r[0], r[1]) for r in rows if r[3] != r[4]] ==
            [('28100', 10645), ('29020', 10645)], 'Equal values')
    require(sum(r[2] for r in rows) == 637 and sum(r[1]*r[2] for r in rows) == 110035760, 'Fanout')
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['cbsa', 'computable_units', 'area_codes', 'possible_partners',
                     'changed_amounts', 'max_absolute_change'])
    writer.writerows(rows)
    return rows, buf.getvalue().encode('utf-8')


def render(root, config, lang, rows):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    guide = GUIDES[lang]
    template = (root / prefix / START / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Calculator template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Calculator title and author')
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Calculator canonical')
    pre = pre.replace(escape(tool['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), e('title') + ' | ' + escape(author))
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)
    require(extra.count('<div class="wrap">') == 1, 'Article container')
    extra = extra.replace('<div class="wrap">', '<div class="wrap article-content">')
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, CENSUS, SQL, DOCS, METHOD],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    ids = ['11100', '28100', '29020']
    values = {r[0]: r[1] for r in rows}
    amounts = [values[k] for k in ids]
    require(amounts == [37915, 10645, 10645], 'Worked example')

    def panel(css, key, seq):
        def pretty(n):
            return num(format(n, ',')).replace(',', ',' if lang == 'en' else '٬')
        lines = [f'<p>{e("city"+str(i+1))} ({num(k)}) · <strong>{pretty(x)}</strong></p>'
                 for i, (k, x) in enumerate(zip(ids, seq))]
        return (f'<section class="{css}"><h2>{e(key)}</h2>' + ''.join(lines)
                + f'<p><strong>{e("sum")} · {pretty(sum(seq))}</strong></p></section>')

    left = panel('sheet', 'source', amounts)
    right = panel('summary', 'output', [amounts[1], amounts[0], amounts[2]])
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e("answer")}</p>
<p class="note">{byline}</p>
</div>
<section id="example"><h2>{e("challenge")}</h2>
<p>{e("metric")}</p>
<div class="pair">{left}{right}</div>
<details><summary><strong>{e("reveal")}</strong></summary><p>{e("solution")}</p></details>
</section>
<div class="explain">
<section id="swaps"><h2>{e("finding")}</h2>
<p>{e("result")}</p>
<p>{e("equal")}</p>
<p>{e("limit")}</p>
<p><a href="{SITE+ROUTE+TABLE}">{e("audit")}</a> · <a href="{METHOD}">{e("script")}</a></p>
<p>{e("fields")}</p></section>
<section id="join"><h2>{e("join")}</h2>
<p>{e("rule")}</p>
<p>{e("fix")}</p>
<p><a href="{SQL}">{e("sql")}</a> · <a href="{DOCS}">{e("docs")}</a></p>
</section>
<section id="download"><h2>{e("try")}</h2>
<p>{e("run")}</p>
<p><a href="{SITE+ROUTE+KIT}">{e("download")}</a> · <a href="{guide}">{e("guide")}</a></p>
<p>{e("boundary")}</p>
<p><a href="{CENSUS}">{e("acs")}</a> · <a href="{here}tools/ai-pilot-checklist/">{e("pilot")}</a> · <a href="{here}tools/">{e("tools")}</a></p>
</section>
</div>
</div>
""" + mark + tail


def outputs(root):
    config = json.loads((root / 'locales/sql-join-check.json').read_text(encoding='utf-8'))
    rows, blob = report((root / ROUTE / KIT).read_bytes())
    result = {ROUTE + TABLE: blob}
    for lang, prefix in LANG.items():
        page = render(root, config, lang, rows)
        result[prefix + ROUTE + 'index.html'] = page.encode('utf-8')
    return result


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
    print('Checked 74,305 pairs and three SQL review pages.')
