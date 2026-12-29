"""Reproduce the reviewed business AI sector pages from the public 2026 Eurostat snapshot.

Run manually with --check to compare or --write to refresh the listed outputs.
This builder has no network access, publishing step or clock-dependent dates.
"""
import argparse
import csv
from decimal import Decimal
import gzip
import hashlib
from html import escape, unescape
import io
import json
from pathlib import Path
from study_citations import with_citation, without_citation
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://a-samadi.com/'
LOCALES = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ORIGINAL = 'studies/ai-property-id-search/'
T, P = 'isoc_e_aitn', 'isoc_e_aipn'
ALL = 'C10-T951_X_L'
SNAPSHOT = 'studies/business-ai-adoption/reproduce.zip'
CHECKSUM = 'b0c8f9a7c375fbccf2550ee793c48c8573878985fbc5178e30adcb930cbd6ae5'
TABLE = 'https://ec.europa.eu/eurostat/databrowser/view/{}/default/table?lang=en'
META = 'locales/sector-briefs.json'


def fail_unless(ok, problem):
    if not ok:
        raise ValueError(problem)


def decode_row(line):
    """Do not interpolate, multiply or silently discard Eurostat flags."""
    if not re.fullmatch(r'(?:0|[1-9]\d?|100)(?:\.\d)?', line.strip()):
        raise ValueError('Missing or flagged percentage')
    number = Decimal(line.strip())
    fail_unless(0 <= number <= 100, 'Percentage out of range')
    return number


def tables(root):
    archive = root / SNAPSHOT
    fail_unless(hashlib.sha256(archive.read_bytes()).hexdigest() == CHECKSUM,
                'Recheck the Eurostat release before changing the snapshot')
    data = {}
    with ZipFile(archive) as z:
        for name in (T, P):
            raw = gzip.decompress(z.read('raw/' + name + '.tsv.gz')).decode('utf8')
            reader = csv.reader(io.StringIO(raw), delimiter='\t')
            header = next(reader)
            expected = 'ai_tech' if name == T else 'purpose'
            fail_unless(header[0] == 'freq,sizeclas,nace_r2_1,' + expected + ',unit,geo\\TIME_PERIOD',
                        'Verify dimension order')
            years = [v.strip() for v in header[1:]]
            fail_unless(years.count('2026') == 1, 'Check survey wave')
            for row in reader:
                freq, size, code, measure, base, geo = row[0].split(',')
                if (freq, size) != ('A', 'GE10') or geo not in MEMBERS + ['EU27_2020']:
                    continue
                key = (name, code, measure, base)
                if geo != 'EU27_2020':
                    key += (geo,)
                fail_unless(len(row) == len(header) and key not in data, 'Ambiguous row')
                data[key] = row[1 + years.index('2026')]
    return data


def values(data, code, purpose):
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow(['year', 'geo', 'sizeclas', 'nace_r2_1', 'table', 'indicator', 'unit', 'percent', 'source'])
    values = {}
    for sector, prefix in ((code, ''), (ALL, 'eu')):
        for name, table, indicator, unit in (
                ('any', T, 'ANY', 'PC_ENT'), ('all', P, purpose, 'PC_ENT'),
                ('users', P, purpose, 'PC_ENT_AI_TANY')):
            v = decode_row(data[table, sector, indicator, unit])
            values[prefix + name.capitalize() if prefix else name] = v
            out.writerow([2026, 'EU27_2020', 'GE10', sector, table, indicator, unit, f'{v:.1f}', TABLE.format(table)])
    fail_unless(values['all'] <= values['any'] and values['euAll'] <= values['euAny'], 'Check units')
    return values, buf.getvalue()


MEMBERS = 'AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split()
METHODS = 'https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm'
CALCULATIONS = 'studies/eu-ai-share-checks.csv'


def limits(any_ai, users, direct):
    """Inclusive endpoints favour overlap. These are rounding bounds only."""
    half = Decimal('0.05')
    fail_unless(all(half <= p <= 100 - half for p in (any_ai, users, direct)),
                'Review endpoints before using this check')
    lo = (any_ai - half) * (users - half) / 100
    hi = (any_ai + half) * (users + half) / 100
    return lo, hi, direct - half, direct + half, lo <= direct + half and hi >= direct - half


def checks(data, meta):
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator='\n')
    out.writerow('year geo sizeclas nace_r2_1 purpose any_ai_pct task_among_users_pct '
                 'product_pct direct_pct product_min_pct product_max_pct direct_min_pct direct_max_pct '
                 'rounding_ranges_overlap any_numeric_countries users_numeric_countries '
                 'direct_numeric_countries analyst study technologies purposes methods'.split())
    expected = {'M': (19, 15, 15), 'H': (27, 18, 18), 'F': (27, 18, 18)}
    fail_unless(set(expected) == set(meta['sectors']), 'Check the number of examples')
    for key, spec in meta['sectors'].items():
        purpose = spec['purpose']
        x, _ = values(data, key, purpose)
        for sector, fields in [(key, ('any', 'users', 'all')), (ALL, ('euAny', 'euUsers', 'euAll'))]:
            p, q, d = [x[k] for k in fields]
            low, high, floor, ceiling, overlap = limits(p, q, d)
            counts = []
            for t, measure, unit in [(T, 'ANY', 'PC_ENT'), (P, purpose, 'PC_ENT_AI_TANY'),
                                     (P, purpose, 'PC_ENT')]:
                # Public numeric country cells do not identify exact aggregate weights or inputs.
                counts.append(sum(data.get((t, sector, measure, unit, g), '').strip()[:1].isdigit()
                                  for g in MEMBERS))
            fail_unless(tuple(counts) == expected.get(sector, (27, 18, 18)), 'Review country coverage')
            fail_unless(overlap == (sector == 'M') and (overlap or high < floor), 'Review rounding ranges')
            out.writerow([2026, 'EU27_2020', 'GE10', sector, purpose, p, q, p*q/100, d, low, high,
                          floor, ceiling, 'yes' if overlap else 'no', *counts, 'Ahmadreza Samadi',
                          HOST + 'studies/' + spec['slug'] + '/#rates', TABLE.format(T), TABLE.format(P), METHODS])
        if key == 'M':
            fail_unless(x['any']*x['users'] > x['euAny']*x['euUsers'] and x['all'] < x['euAll'],
                        'Check the direction of the market comparison')
    return stream.getvalue()


def rate_fields(amounts, lang):
    digits = str.maketrans('0123456789.', {'en': '0123456789.', 'fa': '۰۱۲۳۴۵۶۷۸۹٫', 'ar': '٠١٢٣٤٥٦٧٨٩٫'}[lang])

    def pct(v):
        return f'{v:.2f}'.translate(digits) + ('%' if lang == 'en' else '٪')

    a, b, c = (amounts[f] for f in ('any', 'users', 'all'))
    _, high, floor, _, _ = limits(a, b, c)
    return dict(product=pct(a*b/100), euProduct=pct(amounts['euAny']*amounts['euUsers']/100),
                upper=pct(high.quantize(Decimal('.01'), rounding='ROUND_CEILING')), lower=pct(floor),
                nTech='27'.translate(digits), nTask='18'.translate(digits))



def labels(meta, key, lang, amounts):
    def number(x):
        text = f'{x:.1f}'
        return text.translate(str.maketrans('0123456789.', {
            'en': '0123456789.', 'fa': '۰۱۲۳۴۵۶۷۸۹٫', 'ar': '٠١٢٣٤٥٦٧٨٩٫'}[lang]))
    fmt = {k: number(v) + ('%' if lang == 'en' else '٪') for k, v in amounts.items()}
    fmt.update(rate_fields(amounts, lang))
    for label, field in [('up', 'any'), ('gap', 'all')]:
        fmt[label] = number(abs(amounts[field] - amounts['eu' + field.capitalize()]))
    d = {**meta['shared'][lang], **meta['sectors'][key]['copy'][lang]}
    template = d.pop("preview")
    fail_unless(template.count("{all}") == template.count("{users}") == 1
                and template.count("{sector}") == template.count("{task}") == 1,
                "Use the two reviewed source rates, sector and task")
    d = {k: v.format(**fmt) for k, v in d.items()}
    d["preview"] = template.format(
        sector=d.get("previewName", d["name"]).lower(),
        task=d.get("previewTask", d["purpose"]).lower(), **fmt)
    return d, fmt


def sector_description(copy, lang, author, numbers):
    """Check that the two populations keep their own rates, even if an excerpt ends early."""
    audience = {
        "en": ("2026", "EU", "10+ people", "AI", "Among AI users"),
        "fa": ("۲۰۲۶", "اتحادیهٔ اروپا", "حداقل ۱۰ شاغل", "هوش مصنوعی", "میان کاربرانش"),
        "ar": ("٢٠٢٦", "الاتحاد الأوروبي", "١٠ عاملين فأكثر", "الذكاء الاصطناعي", "بين مستخدميه"),
    }
    preview = copy["preview"]
    first, sep, second = preview.partition(". ")
    year, region, minimum, tech, qualifier = audience[lang]
    rates = r"[\d.٫]+[%٪]"
    fail_unless(sep and author.strip() and not re.search(r"[?؟]", preview)
                and all(term in first for term in (year, region, minimum, tech))
                and qualifier in second and second.index(qualifier) < second.find(numbers["users"])
                and re.findall(rates, first) == [numbers["all"]]
                and re.findall(rates, second) == [numbers["users"]]
                and re.findall(rates, copy["lead"]) == [numbers["all"], numbers["users"]],
                "Review the sector preview, population and AI user rate")
    return f"{author} · {preview}"


def table(title, cols, rows):
    top = ''.join(f'<th scope="col">{escape(h)}</th>' for h in cols)
    cells = []
    for first, *rest in rows:
        tds = ''.join(f'<td>{escape(v)}</td>' for v in rest)
        cells.append(f'<tr><th scope="row">{escape(first)}</th>{tds}</tr>')
    return (f'<table data-markdown-table><caption>{escape(title)}</caption>'
            f'<thead><tr>{top}</tr></thead><tbody>' + '\n'.join(cells) + '</tbody></table>')


def chart_fields(root, meta, key, lang, amounts, url):
    """The reviewed PNG, prose and public source must agree before the site can rebuild."""
    spec = meta['sectors'][key]
    item = spec['charts'][lang]
    name = 'samadi-' + spec['slug'] + '-' + lang + '-' + item['sha256'][:10] + '.png'
    fail_unless(re.fullmatch('[a-f0-9]{64}', item['sha256']) and name == item['file'], 'Review chart URL')
    path = root / LOCALES[lang] / 'studies' / spec['slug'] / name
    fail_unless(path.resolve() == path, 'Unexpected chart symlink')
    data = path.read_bytes()
    fail_unless(hashlib.sha256(data).hexdigest() == item['sha256'], 'Chart bytes changed')
    fail_unless(data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:16] == b'IHDR' and
                data[16:24] == b'\x00\x00\x04\xb0\x00\x00\x02\x76', 'Expected 1200 by 630 PNG')
    values = [str(amounts[k]) for k in ('all', 'euAll')]
    fail_unless(item['rates'] == values, 'Check chart populations')
    fail_unless(all((f + '\0\0\0\0\0' + v).encode() in data for f, v in [
        ('Description', item['alt']), ('Language', lang), ('Author', 'Ahmadreza Samadi'),
        ('Source', url), ('Comment', TABLE.format(P))]), 'Review chart credits and alternative text')
    return url + name, item


def chart_head(pre, image, alt):
    for field, attr in [('og:image', 'property'), ('twitter:image', 'name')]:
        for suffix, value in [('', image), (':alt', alt)]:
            start = '<meta ' + attr + '="' + field + suffix + '" content="'
            pre, count = re.subn(re.escape(start) + '[^"]*">', lambda _: start + escape(value) + '">', pre)
            fail_unless(count == 1, 'Expected one ' + field + suffix)
    fail_unless('og:image:type' not in pre, 'Review inherited image type')
    return pre.replace('</head>', '<meta property="og:image:type" content="image/png">\n</head>')


def render(root, meta, key, lang, amounts):
    """Keep the live study shell, identity graph and locale-specific navigation together."""
    spec = meta['sectors'][key]
    route = 'studies/' + spec['slug'] + '/'
    here = HOST + LOCALES[lang]
    url = here + route
    csv_url = HOST + route + 'figures.csv'
    template = (root / LOCALES[lang] / ORIGINAL / 'index.html').read_text(encoding='utf8')
    template = without_citation(template)
    pre = template.split('<main id="main">', 1)[0]
    byline = template.split('<p class="by">', 1)[1].split('</p>', 1)[0]
    end = template[template.index('<!-- follow-subscribe:start -->'):]
    old_title = re.search(r'<title>(.*?)</title>', pre)[1]
    old_summary = re.search(r'<meta name="description" content="([^"]+)">', pre)[1]
    author = unescape(old_title.split(' | ')[-1])
    d, f = labels(meta, key, lang, amounts)
    fail_unless('desc' not in d, 'Use the shared sector preview')
    summary = sector_description(d, lang, author, f)
    title = d['head'] + ' | ' + author
    fail_unless(len(title) <= 60 and 120 <= len(summary) <= 160, 'Check title and description for ' + key + lang)
    graphs = re.findall(r'<script type="application/ld\+json">(.*?)</script>', pre, re.S)
    fail_unless(len(graphs) == (2 if lang == "en" else 1), 'Review study metadata')
    graph = json.loads(graphs[0].replace(ORIGINAL, route))
    page, dataset, trail = graph['@graph']
    page.pop('hasPart', None)  # Companion work belongs to the source study only.
    page.update(name=title, description=summary, dateModified=meta['modified'], datePublished=meta['published'])
    image, card = chart_fields(root, meta, key, lang, amounts, url)
    page['image'] = dataset['image'] = image
    pre = chart_head(pre, image, card['alt'])
    trail['itemListElement'][-1].update(name=d['name'])
    dataset.update(name=d['head'], description=d['lead'], isBasedOn=[TABLE.format(T), TABLE.format(P)],
                   temporalCoverage='2026', spatialCoverage='European Union',
                   distribution=[{'@type': 'DataDownload', 'name': d['download'],
                                  'contentUrl': csv_url, 'encodingFormat': 'text/csv'}])
    pre = pre.replace(graphs[0], json.dumps(graph, indent=2, ensure_ascii=False)).replace(ORIGINAL, route)
    fail_unless(pre.count(old_title) == pre.count(old_summary) == 3, 'Check all share cards')
    pre = pre.replace(old_title, escape(title)).replace(old_summary, escape(summary))
    pre = re.sub(r'<span aria-current="page">[^<]+</span>', '<span aria-current="page">' +
                 escape(d['name']) + '</span>', pre)
    # Reuse the existing localized profile and person. Only English lacks the link in the base shell.
    profile = here + "about.html"
    fail_unless(profile in byline, "Biography must match the study language")
    if '<link rel="author"' not in pre:
        mark = '<meta name="author" content="' + escape(author) + '">'
        fail_unless(pre.count(mark) == 1, "Review study author")
        pre = pre.replace(mark, mark + '<link rel="author" href="' + profile +
                          '" hreflang="' + lang + '" title="' + escape(author) + '">')
    fail_unless(pre.count('<link rel="author"') == 1 and
                '<link rel="author" href="' + profile + '"' in pre, "Check biography target")
    esc = lambda item: escape(d[item], quote=False)
    link = lambda address, label: '<a href="' + escape(address) + '">' + escape(label) + '</a>'
    comparison = spec['comparison'][lang]
    case_links = ' · '.join(link(address, label) for address, label in comparison['links'])
    anchors = ' '.join(link('#' + target, d[label]) for target, label in [
        ('example', 'compare'), ('review', 'try'), ('data', 'method'), ('related', 'other')])
    preview = table(d['purpose'], [d['population'], d['name']], [
        (d['allLabel'], f['all']), (d['usersLabel'], f['users'])])
    contrast = table(d['compare'], [d['scope'], d['name'], d['euLabel']], [
        (d['any'], f['any'], f['euAny']), (d['purpose'] + ' · ' + d['allLabel'], f['all'], f['euAll']),
        (d['purpose'] + ' · ' + d['usersLabel'], f['users'], f['euUsers'])])
    related = ' · '.join(link(here + 'studies/' + v['slug'] + '/', v['copy'][lang]['name'])
                         for other, v in meta['sectors'].items() if other != key)
    filename = 'samadi-' + spec['slug'] + '-' + lang + '.ris'
    article = f"""<main id="main"><article>
<div class="hero"><div class="wrap">
<div><div class="eyebrow">{esc('scope')} · {esc('name')}</div>
<h1>{esc('question')}</h1>
<p class="intro">{esc('lead')}</p>
<div class="actions">{anchors}</div>
<p class="by">{byline}</p></div>
<figure><figcaption class="kicker">{esc('caption')}</figcaption>{preview}
<p>{esc('hint')}</p></figure></div></div>
<div class="wrap">
<section class="block" id="example"><div><h2>{esc('benchmark')}</h2>
<p>{esc('insight')}</p><p>{esc('purposeNote')}</p></div>
<figure><figcaption class="kicker">{esc('purpose')}</figcaption>{contrast}</figure></section>
<section class="narrow" id="rates"><h2>{esc('checkQuestion')}</h2>
<p>{esc('checkAnswer')}</p>
<p>{esc('coverage')} {link(METHODS, d['methodLabel'])}</p>
<p>{esc('rounding')} {link(HOST + CALCULATIONS, d['fileLabel'])}</p></section>
<section class="narrow" id="review"><div class="eyebrow">{esc('example')}</div>
<h2>{esc('test')}</h2><p>{esc('setup')}</p>
<details><summary>{esc('reveal')}</summary><p>{esc('decision')}</p></details>
<h3>{esc('repeat')}</h3><p>{esc('measure')}</p>
<p>{link(here + spec['path'], d['link'])}</p>
<h3 id="compare-files">{escape(comparison['question'], quote=False)}</h3><p>{escape(comparison['paragraph'], quote=False)} {case_links}</p>
<p>{link(here+'studies/ai-vendor-scorecard/', d['nextCheck'])}</p></section>
<section class="narrow" id="data"><h2>{esc('method')}</h2>
<p>{esc('source')}</p>
<p>{esc('read')}</p>
<p><bdi dir="ltr">NACE Rev. 2.1 · {key} · {spec['purpose']}</bdi></p>
<p>{link(TABLE.format(T), d['tech'])} · {link(TABLE.format(P), d['use'])}</p>
<div class="actions">{link(csv_url, d['download'])} {link(url + filename, d['citation'])}</div>
<p class="by">{esc('licence')}</p></section>
<section class="narrow" id="related"><h2>{esc('other')}</h2>
<p>{related}</p><p>{link(here + 'studies/business-ai/#adoption', d['guide'])}</p></section>
</div>
"""
    page = pre + article + end
    fail_unless(ORIGINAL not in pre and (lang != "en" or graphs[1] in pre) and url in pre, 'Study head mismatch')
    ris = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - ' + d['head'] + '\nPY  - 2026\nLA  - ' +
           lang + '\nUR  - ' + url + '\nN1  - ' + d['lead'] + '\nER  -\n')
    return with_citation(page, filename, ris), filename, ris


def outputs(root):
    data = tables(root)
    meta = json.loads((root / META).read_text(encoding='utf8'))
    out = {}
    for code, spec in meta['sectors'].items():
        slug = spec['slug']
        fail_unless(re.fullmatch(r'ai-[a-z-]+-eu', slug) and re.fullmatch('[A-Z]', code),
                    'Review study path and NACE code')
        route = 'studies/' + slug + '/'
        fail_unless(route + 'figures.csv' not in out, 'Repeated slug')
        amounts, csv_text = values(data, code, spec['purpose'])
        fail_unless([str(v) for v in amounts.values()] == spec['reviewed'],
                    'Source has changed. Check comparison signs and text before publication.')
        out[route + 'figures.csv'] = csv_text
        for lang, prefix in LOCALES.items():
            body, file, reference = render(root, meta, code, lang, amounts)
            out[prefix + route + 'index.html'] = body
            out[prefix + route + file] = reference
    out[CALCULATIONS] = checks(data, meta)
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
        fail_unless(dest.resolve() == dest, 'Unexpected symlink')
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content.encode('utf8'))
        elif not dest.is_file() or dest.read_bytes() != content.encode('utf8'):
            raise SystemExit('Stale sector data or page: ' + path)
    print(f'Checked {len(pages)} sector files.')
