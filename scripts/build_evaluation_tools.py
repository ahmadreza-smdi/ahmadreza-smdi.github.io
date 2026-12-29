"""Build the three business AI tool guides with locally verified destinations."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/'
TEMPLATE = 'tools/ai-document-sample/'


def require(test, message):
    if not test:
        raise ValueError(message)


def offer(record, per_minute, requests):
    """Use whole cents throughout the printed example."""
    tries, price, minutes, accepted = record
    require(all(type(v) is int and v > 0 for v in [*record, per_minute, requests])
            and accepted <= requests <= tries, 'Invalid example counts')
    total = tries * price + minutes * per_minute
    unit, remainder = divmod(total, accepted)
    require(not remainder, 'This example quotes exact whole cents')
    return dict(tries=tries, price=price, minutes=minutes, ok=accepted, total=total, unit=unit)


def entries(root, config, lang):
    rows = []
    items = iter(config['languages'][lang]['items'])
    for area, names in config['groups'].items():
        for key in names:
            parent = 'studies/' if key == 'ai-document-accuracy' else 'tools/'
            slug = config['exceptions'].get(lang, {}).get(key, key)
            path = LANG[lang] + parent + slug + '/'
            url = SITE + path
            file = root / path / 'index.html'
            require(file.is_file() and file.resolve().is_relative_to(root), path)
            doc = Document(file.read_text(encoding='utf-8'))
            links = [node.get('href') for node in doc.tags('link') if node.get('rel') == 'canonical']
            require(links == [url] and doc.tags('html')[0].get('lang') == lang, url)
            label, hint = next(items)
            rows.append((area, url, label, hint))
    require(len(rows) == len({row[1] for row in rows}) == 13 and next(items, None) is None,
            'Each question needs a distinct destination')
    return rows


def example(config, lang):
    d = config['languages'][lang]
    case = config['case']
    a, b = [offer(v, case['minuteCents'], case['requests']) for v in case['offers']]
    require(a['price'] < b['price'] and a['unit'] > b['unit'] and a['ok'] == b['ok'] + 1,
            'Review the trade-off in the copy')
    table = str.maketrans('0123456789', config['digits'][lang])

    def line(key, **kwargs):
        return escape(d[key].format(**kwargs).translate(table), quote=False)

    parts = [line('lead', minute=case['minuteCents'], count=case['requests'])]
    for name, result in zip({'en': 'AB', 'fa': ['الف', 'ب'], 'ar': 'أب'}[lang], [a, b]):
        parts.append(line('offer', plan=name, **result))
    parts.append(line('answer', a=a['unit'], b=b['unit']))
    return ''.join(f'<p>{part}</p>\n' for part in parts)


def render(root, config, lang):
    here = SITE + LANG[lang]
    url = here + ROUTE
    d = config['languages'][lang]
    e = lambda key: escape(d[key], quote=False)
    rows = entries(root, config, lang)
    template = (root / LANG[lang] / TEMPLATE / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Review the guide template')
    pre = pre.replace(TEMPLATE, ROUTE)
    author, = Document(pre).meta('author')
    title = d['title'] + ' | ' + author
    require(author == d['name'] and len(title) <= 60 and 120 <= len(d['desc']) <= 160, title)
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    old, crumb = meta['@graph']
    require(old['url'] == url, 'Guide canonical')
    pre = pre.replace(escape(old['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), escape(title))
    last = crumb['itemListElement'][-1]
    extra = extra.replace(escape(last['name']), e('short'))
    last['name'] = d['short']
    page = {k: old[k] for k in ('url', 'author', 'inLanguage', 'isPartOf', 'isAccessibleForFree')}
    page.update({'@type': 'CollectionPage', '@id': url + '#page', 'name': d['title'],
                 'description': d['desc'], 'datePublished': config['created'],
                 'dateModified': config['modified'], 'breadcrumb': {'@id': crumb['@id']},
                 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows),
                                'itemListElement': [
                                    {'@type': 'ListItem', 'position': i, 'url': href, 'name': label}
                                    for i, (_, href, label, _) in enumerate(rows, 1)]}})
    if lang == 'en':
        page['workTranslation'] = [{'@id': SITE + p + ROUTE + '#page'} for p in LANG.values() if p]
    else:
        page['translationOfWork'] = {'@id': SITE + ROUTE + '#page'}
    meta['@graph'][0] = page
    graph = json.dumps(meta, indent=2, ensure_ascii=False).replace('<', r'\u003c')
    sections, menu = [], []
    for key, label in zip(config['groups'], d['headings'], strict=True):
        menu.append(f'<li><a href="#{key}">{escape(label)}</a></li>')
        parts = [f'<section id="{key}"><h2>{escape(label)}</h2>']
        for area, href, name, hint in rows:
            if area == key:
                parts.append(f'<p><strong><a href="{href}">{escape(name)}</a></strong> · {escape(hint)}</p>')
        if key == 'cost':
            parts.append(f'<p class="note">{e("method")}</p>')
        sections.append('\n'.join(parts) + '</section>\n')
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e('intro')}</p>
<p class="note"><a href="{here}about.html">{escape(author)}</a> · {e('credit')}</p>
</div>
<div class="pair">
<section class="sheet"><h2>{e('menu')}</h2>
<ol>{''.join(menu)}</ol>
<p><a href="{rows[0][1]}">{e('tryit')}</a></p></section>
<section class="summary" id="example"><h2>{e('case')}</h2>
{example(config, lang)}</section></div>
<div class="explain">
{''.join(sections)}</div>
</div>
""" + mark + tail


def outputs(root):
    config = json.loads((root / 'locales/evaluation-tools.json').read_text(encoding='utf-8'))
    return {p + ROUTE + 'index.html': render(root, config, lang) for lang, p in LANG.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for path, content in outputs(ROOT).items():
        if args.write:
            (ROOT / path).write_text(content, encoding='utf-8')
        else:
            require((ROOT / path).read_bytes() == content.encode(), 'Stale guide ' + path)
    print('Checked 39 localized destinations, three cost comparisons and three guides.')
