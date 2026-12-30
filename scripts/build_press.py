"""Build the three factual press/media resource pages from approved public copy.

Content lives in locales/press.json. The English short and 100-word bios must match the
current public biography; the entity sentence must match article author bios. Update all
languages together when that biography changes. Existing portraits,
monogram, profile ZIP and contact card are linked directly. No Article dates, press coverage,
speaking history or new personal claims are generated. Run --check before publication.
"""
from html import escape
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://a-samadi.com'
LOCALES = {'en': 'en_US', 'fa': 'fa_IR', 'ar': 'ar_AE'}
OG_IMAGE = BASE + '/assets/img/ahmadreza-samadi-og.jpg'


def mixed(value, lang):
    text = escape(value)
    if lang != 'en':
        for name in ('Ahmadreza Samadi', 'Ahmad Samadi', 'Appraiva', 'Royal Abraj Group', 'Oxfam Novib', 'MCI', 'Bayshire Realty', 'JPG', 'SVG'):
            text = text.replace(name, '<bdi lang="en">' + name + '</bdi>')
    return text


def support_queues():
    """Compare two equal-sized referral queues in the primary BANKING77 test."""
    from hashlib import sha256
    path = ROOT / 'scripts/fixtures/support-queues.csv'
    if sha256(path.read_bytes()).hexdigest() != 'b031a0c9ab4fa0a99f18f812d93f9b415ede9a7f27f9a406f77d84a57f5ffdf2':
        raise ValueError('Check the support queue release before citing it')
    with path.open(encoding='ascii', newline='') as stream:
        row, = [r for r in csv.DictReader(stream)
                if (r['sample'], r['primary'], r['partner']) == ('all', 'words', 'pairs')]
    common, lost, gained = (int(row[k]) for k in
                            ('caught_by_both', 'only_disagreement_caught', 'only_gap_caught'))
    old, new = common + lost, common + gained
    total = int(row['primary_misses'])
    if (total - old != int(row['missed_after_disagreement'])
            or total - new != int(row['missed_after_gap'])
            or gained <= lost):
        raise ValueError('Check how errors move between review queues')
    return dict(cases=int(row['cases']), checks=int(row['checks']), shared=int(row['same_queue_ids']),
                old=old, new=new, lost=lost, gained=gained, delta=new-old, changed=lost+gained)


def review_lists():
    """Reconstruct the two sets of referrals in split 4 of the BANKING77 handoff study."""
    path = ROOT / 'scripts/fixtures/pilot-handoffs.csv'
    with path.open(encoding='ascii', newline='') as stream:
        row, = [r for r in csv.DictReader(stream)
                if (r['fold'], r['subset'], r['target']) == ('3', 'all', '90')]
    a, b, both = (int(row[k]) for k in ('a_only', 'b_only', 'shared'))
    if (row['met_a'] != '1' or row['met_b'] != '1' or a + b + both != int(row['review_cases'])
            or (a, b, both, int(row['total'])) != (217, 231, 626, 3080)):
        raise ValueError('Check the support handoff study before citing it')
    return dict(total=int(row['total']), left=both + a, right=both + b,
                overlap=both, gap=abs(b - a), switched=a + b)


def order_reviews():
    """Compare review units in the archived GPT-4.1 retail runs."""
    path = ROOT / 'scripts/fixtures/order-review-summary.csv'
    with path.open(encoding='ascii', newline='') as stream:
        row, = [r for r in csv.DictReader(stream)
                if (r['agent'], r['trial'], r['result']) == ('gpt-4.1-2025-04-14', 'all', 'all')]
    runs, active, requests = (int(row[k]) for k in ('runs', 'active', 'requests'))
    if (runs, active, requests) != (456, 403, 696):
        raise ValueError('Check the archived retail sample before citing it')
    hours, minutes = divmod(requests - active, 60)
    return dict(runs=runs, active=active, requests=requests, hours=hours, minutes=minutes)


def validate(data):
    public_bio = (ROOT / 'assets/profile/ahmadreza-samadi-bio.txt').read_text()
    short = public_bio.split('SHORT BIOGRAPHY\n\n', 1)[1].split('\n\nEXTENDED BIOGRAPHY', 1)[0].strip()
    extended = public_bio.split('EXTENDED BIOGRAPHY\n\n', 1)[1].split('\nWebsite:', 1)[0].strip().split('\n\n')
    english = data['pages']['en']
    if english['short_bio'] != short or english['extended_bio'] != extended:
        raise ValueError('Update press biography copy in all languages to match the current approved public biography')
    brand = data['brand']
    author_bios = json.loads((ROOT / 'locales/author-bios.json').read_text())
    if len(brand['bios']['en']['short']) > 160:
        raise ValueError('English short biography exceeds 160 characters')
    if len(brand['bios']['en']['100'].split()) != 100:
        raise ValueError('English 100-word biography does not match its stated word count')
    for lang in ('en', 'fa', 'ar'):
        bios = brand['bios'][lang]
        page = data['pages'][lang]
        if set(bios) != {'short', 'entity', '100'}:
            raise ValueError('Each press locale needs a short bio, entity sentence and 100-word bio translation')
        if set(brand['labels'][lang]['bio_headings']) != set(bios):
            raise ValueError('Each press biography needs an accurate localized heading')
        if bios['entity'] != author_bios[lang] or page['entity_bio'] != bios['entity']:
            raise ValueError('Press and article author entity sentences differ')
        if not bios['100'].startswith(bios['entity'] + ' '):
            raise ValueError('Every long press biography must start with its entity sentence')
        if page['short_bio'] != bios['short'] or '\n\n'.join(page['extended_bio']) != bios['100']:
            raise ValueError('Press biography copies differ within a locale')
    if brand['bios']['en']['short'] != short or brand['bios']['en']['100'] != '\n\n'.join(extended):
        raise ValueError('Public biography does not match the brand bio set')
    for figure in brand['figures']:
        if not figure['source_years'] or not figure['url'] or set(figure['labels']) != set(LOCALES):
            raise ValueError('Study figures require source years, destination and all locale labels')
    if data['primary_language'] != 'en' or data['email'] != 'ahmadreza.smdi@gmail.com':
        raise ValueError('Press resources must use English first and the personal email')
    for resource in data['resources']:
        path = ROOT / resource['path'].lstrip('/')
        if not path.is_file():
            raise ValueError('Missing approved public resource: ' + resource['path'])
    assets = data['original_work']
    if len({asset['id'] for asset in assets}) != len(assets):
        raise ValueError('Original work identifiers must be unique')
    for asset in assets:
        if not asset['links'] or len({link['id'] for link in asset['links']}) != len(asset['links']):
            raise ValueError('Original work links must have unique identifiers')
        for link in asset['links']:
            url = link['url']
            if url.startswith('/') and not url.startswith('//'):
                target = ROOT / url.lstrip('/')
                if not (target / 'index.html' if url.endswith('/') else target).is_file():
                    raise ValueError('Missing original work destination: ' + url)
            elif not url.startswith('https://github.com/ahmadreza-smdi/'):
                raise ValueError('Unexpected original work destination: ' + url)
    for lang, page in data['pages'].items():
        expected = '/press.html' if lang == 'en' else f'/{lang}/press.html'
        if page['path'] != expected or page['dir'] != ('ltr' if lang == 'en' else 'rtl'):
            raise ValueError('Incorrect press locale destination or direction')
        if set(page['original_work_entries']) != {asset['id'] for asset in assets}:
            raise ValueError('All press languages must describe the same original work')
        for asset in assets:
            if set(page['original_work_entries'][asset['id']]['link_labels']) != {link['id'] for link in asset['links']}:
                raise ValueError('All original work links need localized labels')


def schema(data, lang):
    copy = data['pages'][lang]
    url = BASE + copy['path']
    page = {
        '@type': 'WebPage', '@id': url + '#press', 'url': url,
        'name': copy['title'], 'description': copy['description'], 'inLanguage': lang,
        'isPartOf': {'@id': BASE + '/#website'},
        'mainEntity': {'@id': BASE + '/#person'},
        'author': {'@id': BASE + '/#person'},
        'primaryImageOfPage': {
            '@type': 'ImageObject', 'url': BASE + data['portrait_display']['src'],
            'width': 900, 'height': 1200, 'caption': copy['portrait_alt'],
        },
        'image': BASE + data['portrait_display']['src'],
        'breadcrumb': {'@id': url + '#breadcrumbs'},
    }
    if lang == 'en':
        page['workTranslation'] = [{'@id': BASE + data['pages'][other]['path'] + '#press'} for other in ('fa', 'ar')]
    else:
        page['translationOfWork'] = {'@id': BASE + '/press.html#press'}
    breadcrumb = {
        '@type': 'BreadcrumbList', '@id': url + '#breadcrumbs',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': copy['home'], 'item': BASE + copy['home_path']},
            {'@type': 'ListItem', 'position': 2, 'name': copy['h1'], 'item': url},
        ],
    }
    person = {'@type': 'Person', '@id': BASE + '/#person', 'name': 'Ahmadreza Samadi', 'url': BASE + '/about.html'}
    website = {'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': 'Ahmadreza Samadi'}
    return {'@context': 'https://schema.org', '@graph': [page, breadcrumb, person, website]}


def brand_bios(data, lang):
    brand = data['brand']
    labels = brand['labels'][lang]
    parts = [f'<section class="profile-resources" id="bio-set" aria-labelledby="bio-set-title"><h2 id="bio-set-title">{escape(labels["bios"])}</h2>']
    for key, text in brand['bios'][lang].items():
        heading = labels['bio_headings'][key]
        if lang == 'en' and key == 'short':
            heading = heading.format(length=len(text))
        parts.append(f'<h3 id="bio-{key}">{escape(heading)}</h3><p>{mixed(text, lang)}</p>')
    copy = data['pages'][lang]
    parts.append(f'<h3>{escape(copy["background_heading"])}</h3><p>{mixed(copy["background"], lang)}</p>')
    parts.append('</section>')
    return parts


def brand_identity(data, lang):
    brand = data['brand']
    labels = brand['labels'][lang]
    parts = [f'<section class="profile-resources" id="brand-usage"><h2>{escape(labels["usage"])}</h2><p>{mixed(labels["usage_copy"], lang)}</p>',
             f'<h3>{escape(labels["palette"])}</h3><ul class="brand-palette">']
    parts.extend(f'<li><bdi lang="en">{escape(name)} <code>{colour}</code></bdi></li>' for name, colour in brand['colours'].items())
    parts.extend(['</ul>', f'<h3>{escape(labels["series"])}</h3><ul>'])
    parts.extend(f'<li><bdi lang="en">{escape(name)}</bdi></li>' for name in brand['series'])
    parts.extend(['</ul></section>', f'<section class="profile-resources" id="study-figures"><h2>{escape(labels["figures"])}</h2><ul>'])
    for figure in brand['figures']:
        parts.append(f'<li><p><strong>{figure["value"]}</strong> — {mixed(figure["labels"][lang], lang)}</p>'
                     f'<p><a href="{escape(figure["url"], quote=True)}"><bdi lang="en">{escape(figure["source_years"])}</bdi></a></p></li>')
    parts.extend(['</ul></section>', f'<section class="profile-resources" id="how-to-cite"><h2>{escape(labels["cite"])}</h2><p>{mixed(labels["cite_copy"], lang)}</p>',
                  f'<p><a href="/ideas.html">{escape(labels["idea_link"])}</a> · <a href="/studies/">{escape(labels["data_link"])}</a></p>'])
    if lang == 'en':
        parts.extend([
            f'<h3 id="study-references">{escape(labels["library"]["title"])}</h3>',
            f'<p>{escape(labels["library"]["summary"])}</p>',
            f'<p id="study-downloads"><a href="{BASE}/studies/business-ai/references-en.ris" download>'
            f'{escape(labels["library"]["ris"])}</a> · '
            f'<a href="{BASE}/studies/business-ai/Samadi-Business-AI-55.zip" download>'
            f'{escape(labels["library"]["archive"])}</a></p>',
            f'<p>{escape(labels["library"]["hint"])}</p>',
            f'<p id="previous-references"><a href="{BASE}/studies/business-ai/Samadi-Business-AI-2026-12-29.zip" download>'
            f'{escape(labels["library"]["earlier"])}</a></p>',
            f'<p id="document-result"><a href="{BASE}/studies/ai-document-accuracy/">'
            f'{escape(labels["library"]["latest"])}</a></p>',
            f'<h3>{escape(labels["research"])}</h3>',
            f'<p>{escape(labels["cite_result"])}</p>',
            f'<p>Ahmadreza Samadi (2026). <a href="/studies/ai-citation-stability/">{escape(labels["cite_paper"])}</a></p>',
            f'<p>{escape(labels["booking_result"])}</p>',
            f'<p>Ahmadreza Samadi (2026). <a href="/studies/ai-booking-confirmations/">{escape(labels["booking_paper"])}</a></p>',
            f'<p>{escape(labels["identifier_result"])}</p>',
            f'<p>Ahmadreza Samadi (2026). <a href="/studies/ai-property-id-search/">{escape(labels["identifier_paper"])}</a></p>',
            f'<p><a href="/studies/business-ai/#cite">{escape(labels["cite_guide"])}</a> · '
            f'<a href="/studies/business-ai/sources-en.ris" download>{escape(labels["cite_ris"])}</a></p>',
        ])
        example = labels['score_changes']
        parts.extend([
            f'<h3 id="score-changes">{escape(example["heading"])}</h3>',
            f'<p>{escape(example["copy"])}</p>',
            f'<p><a href="/studies/ai-vendor-scorecard/#score-changes">{escape(example["vendor"])}</a> · '
            f'<a href="/studies/ai-multilingual-search-evaluation/#score-changes">{escape(example["search"])}</a></p>',
            f'<p><a href="/assets/resources/Samadi-Score-Changes-1.0.zip" download>{escape(example["zip"])}</a> '
            f'{escape(example["note"])}</p>',
        ])
        retail = labels['repeat_purchases']
        parts.extend([
            f'<h3 id="repeat-purchases">{escape(retail["heading"])}</h3>',
            f'<p>{escape(retail["copy"])} '
            f'<a href="/studies/ai-repeat-purchase/">{escape(retail["study"])}</a> · '
            f'<a href="https://github.com/ahmadreza-smdi/ai-decision-check/blob/f55c8abc721161384157f23c497d1599062ba579/retail/results.csv">{escape(retail["dates"])}</a>.</p>',
            f'<p><a href="/studies/ai-repeat-purchase/samadi-ai-repeat-purchase-en.ris" download>{escape(retail["cite"])}</a></p>',
        ])
        trial = labels['support_trial']
        parts.extend([
            f'<h3 id="routing-accuracy">{escape(trial["heading"])}</h3>',
            f'<p>{escape(trial["before"])}'
            f'<a href="https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/support-target-v1.0.0/examples/target/README.md">{escape(trial["study"])}</a> · '
            f'<a href="https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/support-target-v1.0.0/Samadi-Support-Target.ris">{escape(trial["citation"])}</a></p>',
        ])
        queues = labels['support_queues']
        parts.extend([
            f'<h3 id="review-queues">{escape(queues["heading"])}</h3>',
            f'<p>{escape(queues["copy"].format(**support_queues()))} '
            f'<a href="https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/review-queues-v1.0.0/examples/disagreement/README.md">{escape(queues["study"])}</a></p>',
        ])
        handoff = labels['handoff']
        parts.extend([
            f'<h3 id="review-lists">{escape(handoff["heading"])}</h3>',
            f'<p>{escape(handoff["finding"].format(**review_lists()))} '
            f'<a href="/tools/ai-pilot-checklist/#human-review">{escape(handoff["check"])}</a> · '
            f'<a href="https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/handoff-audit-v1.0.0/examples/handoffs/README.md">{escape(handoff["source"])}</a></p>',
        ])
        orders = labels['orders']
        parts.extend([
            f'<h3 id="order-reviews">{escape(orders["heading"])}</h3>',
            f'<p>{escape(orders["finding"].format(**order_reviews()))} '
            f'<a href="/studies/ai-time-savings/#review-time">{escape(orders["check"])}</a> · '
            f'<a href="https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/citation.ris">{escape(orders["source"])}</a></p>',
        ])
        rates = labels['tool_rates']
        parts.extend([
            f'<h3 id="order-tool-errors">{escape(rates["heading"])}</h3>',
            f'<p>{escape(rates["finding"])} '
            f'<a href="/tools/ai-tool-error-rate/#example">{escape(rates["calculator"])}</a> · '
            f'<a href="/studies/ai-time-savings/#tool-errors">{escape(rates["budget"])}</a></p>',
        ])
        parts.append(f'<h3>{escape(labels["example_heading"])}</h3>')
        technology = labels['technology_use']
        parts.append(f'<p id="technology-use">{escape(technology["claim"])} '
                     f'<a href="{BASE}/tools/ai-use-by-technology/#comparison">{escape(technology["link"])}</a></p>')
        market = labels['market_rates']
        parts.append(f'<p id="market-rates">{escape(market["before"])}'
                     f'<a href="{BASE}/studies/ai-real-estate-eu/#rates">{escape(market["estate"])}</a>'
                     f'{escape(market["finding"])}'
                     f'<a href="{BASE}/studies/ai-construction-eu/#rates">{escape(market["construction"])}</a>'
                     f'{escape(market["and"])}'
                     f'<a href="{BASE}/studies/ai-transport-storage-eu/#rates">{escape(market["logistics"])}</a>.</p>')
        for example, target in (
            ('photos', 'writing/property-data-enrichment.html#photo-retest'),
            ('support', 'tools/ai-support-retest/'),
            ('completion', 'studies/ai-cost-per-resolution/#finish'),
            ('film', 'watch/business-ai-evaluation-cases.html'),
        ):
            sample = labels['citation_examples'][example]
            parts.append(f'<p>{escape(sample["before"])}'
                         f'<a href="{BASE}/{target}">{escape(sample["label"])}</a>'
                         f'{escape(sample["after"])}</p>')
        parts.extend([
            f'<h3 id="cite-software">{escape(labels["software_heading"])}</h3>',
            f'<p>{escape(labels["software_example"])}</p>',
            f'<p>Ahmadreza Samadi (2026). <a href="{escape(labels["software_url"], quote=True)}">'
            f'{escape(labels["software_title"])}</a>.</p>',
        ])
    parts[-1] += '</section>'
    return parts


def build(data, lang):
    copy = data['pages'][lang]
    url = BASE + copy['path']
    direction = ' dir="rtl"' if lang != 'en' else ''
    body_class = 'editorial-body press-page' + (' persian-page' if lang == 'fa' else ' arabic-page' if lang == 'ar' else '')
    parts = ['<!doctype html>', f'<html lang="{lang}"{direction}>', '<head>',
             '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
             '<meta name="author" content="Ahmadreza Samadi">',
             f'<title>{escape(copy["title"])}</title>',
             f'<meta name="description" content="{escape(copy["description"])}">',
             '<meta name="robots" content="index, follow, max-image-preview:large">',
             f'<link rel="canonical" href="{url}">']
    parts.extend(f'<link rel="alternate" hreflang="{code}" href="{href}">' for code, href in data['hreflang'].items())
    parts += ['<link rel="icon" type="image/svg+xml" href="/assets/brand/favicon.svg">']
    if lang != 'en':
        parts.append('<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/vazirmatn-arabic-wght.woff2" crossorigin>')
    parts += ['<link rel="stylesheet" href="/css/site.css?v=20261009-lagoon4">']
    if lang != 'en':
        parts.append('<link rel="stylesheet" href="/css/rtl.css?v=20261009-lagoon4">')
    parts += ['<link rel="stylesheet" href="/css/press.css?v=20261009-press1">',
              '<meta property="og:type" content="website">',
              '<meta property="og:site_name" content="Ahmadreza Samadi">',
              f'<meta property="og:title" content="{escape(copy["title"])}">',
              f'<meta property="og:description" content="{escape(copy["description"])}">',
              f'<meta property="og:url" content="{url}">',
              f'<meta property="og:locale" content="{LOCALES[lang]}">']
    parts.extend(f'<meta property="og:locale:alternate" content="{LOCALES[code]}">' for code in LOCALES if code != lang)
    parts += [f'<meta property="og:image" content="{OG_IMAGE}">',
              '<meta property="og:image:type" content="image/jpeg">',
              '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
              f'<meta property="og:image:alt" content="{escape(copy["portrait_alt"])}">',
              '<meta name="twitter:card" content="summary_large_image">',
              f'<meta name="twitter:title" content="{escape(copy["title"])}">',
              f'<meta name="twitter:description" content="{escape(copy["description"])}">',
              f'<meta name="twitter:image" content="{OG_IMAGE}">',
              f'<meta name="twitter:image:alt" content="{escape(copy["portrait_alt"])}">',
              '<script type="application/ld+json">' + json.dumps(schema(data, lang), ensure_ascii=False, indent=2) + '</script>',
              '<script src="/js/site-analytics.js?v=20261009-analytics1" defer></script>',
              '<link rel="stylesheet" href="/css/brand-layer.css?v=20261018-brand1">',
              '</head>', f'<body class="{body_class}">',
              f'<a class="skip-link" href="#main">{escape(copy["skip"])}</a>',
              f'<header class="editorial-header"><a href="{copy["home_path"]}"><img src="/assets/brand/ahmadreza-samadi-mark-azure.svg" alt="" width="44" height="28">{escape(copy["name"])} / {escape(copy["home"])}</a></header>',
              '<main id="main" class="editorial">', '<div class="press-intro"><div>',
              f'<p class="eyebrow">{escape(copy["name"])}</p>', f'<h1>{escape(copy["h1"])}</h1>',
              f'<p class="lead">{escape(copy["lead"])}</p>']
    if lang == 'en':
        sources = copy['role_sources']
        parts[-1] = (f'<p class="lead">{escape(copy["lead"])} '
                     f'<a href="{BASE}/press.html#founder-roles">{escape(sources["jump"])}</a>.</p>')
        labels = data['brand']['labels'][lang]
        parts.append(
            f'<p id="business-ai-tests">{escape(labels["test_intro"])}<br>'
            f'<a href="/studies/business-ai/#photo-test">{escape(labels["test_photos"])}</a>.<br>'
            f'<a href="/studies/business-ai/#documents">{escape(labels["test_credit"])}</a>.<br>'
            f'<a href="{BASE}/press.html#film-tests">{escape(copy["film_tests"]["jump"])}</a>.</p>')
    parts += ['<div class="profile-downloads">',

              f'<a href="/assets/profile/ahmadreza-samadi-profile-kit.zip" download>{escape(copy["resource_labels"]["kit"])}</a>',
              f'<a href="#press-contact">{escape(copy["contact_heading"])}</a>', '</div></div>',
              '<figure class="press-portrait">',
              f'<img src="{data["portrait_display"]["src"]}" srcset="{data["portrait_display"]["srcset"]}" sizes="(max-width: 259px) calc(100vw - 54px), 206px" alt="{escape(copy["portrait_alt"])}" width="900" height="1200" decoding="async" fetchpriority="high">',
              f'<figcaption>{escape(copy["portrait_caption"])}</figcaption></figure></div>']
    parts.extend(brand_bios(data, lang))
    parts.extend(brand_identity(data, lang))
    if lang == 'en':
        films = copy['film_tests']
        parts.append(f'<section class="profile-resources" id="film-tests" aria-labelledby="film-tests-title">'
                     f'<h2 id="film-tests-title">{escape(films["heading"])}</h2>'
                     f'<p>{escape(films["intro"])}</p><ul>')
        for film in films['items']:
            parts.append(f'<li><a href="{escape(film["path"], quote=True)}">{escape(film["label"])}</a>'
                         f' ({escape(film["length"])})</li>')
        parts.append('</ul></section>')
    parts += [f'<section class="profile-resources quick-facts" aria-labelledby="press-facts-title"><h2 id="press-facts-title">{escape(copy["facts_heading"])}</h2><dl class="quick-facts-list">']
    parts.extend(f'<div><dt>{mixed(fact["label"], lang)}</dt><dd>{mixed(fact["value"], lang)}</dd></div>' for fact in copy['facts'])
    parts.append('</dl>')
    if lang == 'en':
        parts.extend([
            f'<h3 id="founder-roles">{escape(sources["heading"])}</h3>',
            f'<p><a href="{escape(sources["team_url"], quote=True)}">{escape(sources["team_label"])}</a> '
            f'{escape(sources["titles"])}</p>',
            f'<p><a href="{escape(sources["launch_url"], quote=True)}">{escape(sources["launch_label"])}</a> '
            f'{escape(sources["contribution"])}</p>',
        ])
    parts[-1] += '</section>'
    parts += [f'<section class="profile-resources" id="press-resources" aria-labelledby="press-resources-title"><h2 id="press-resources-title">{escape(copy["resources_heading"])}</h2><p>{escape(copy["resources_intro"])}</p><div class="profile-downloads">']
    parts.extend(f'<a href="{resource["path"]}" download>{mixed(copy["resource_labels"][resource["id"]], lang)}</a>' for resource in data['resources'])
    parts += ['</div></section>', f'<section class="profile-resources" id="original-work" aria-labelledby="original-work-title"><h2 id="original-work-title">{escape(copy["original_work_heading"])}</h2><p>{escape(copy["original_work_intro"])}</p><ul>']
    for asset in data['original_work']:
        entry = copy['original_work_entries'][asset['id']]
        parts.append(f'<li><p><strong>{mixed(entry["title"], lang)}</strong></p><p>{mixed(entry["description"], lang)}</p><p>')
        parts.append(' · '.join(f'<a href="{escape(link["url"], quote=True)}">{mixed(entry["link_labels"][link["id"]], lang)}</a>' for link in asset['links']))
        if lang == 'en' and asset['id'] == 'workflow':
            check = entry['reconciliation']
            release = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-reconciliation-v1.0.0/'
            parts.extend([
                f'</p><p>{escape(check["answer"])}</p><p>',
                f'<a href="/studies/ai-retry-cost/#order">{escape(check["source"])}</a> · '
                f'<a href="{release}observations.csv">{escape(check["data"])}</a> · '
                f'<a href="{release}Samadi-Retry-Reconciliation-1.0.zip">{escape(check["kit"])}</a>',
            ])
        parts.append('</p></li>')
    parts += ['</ul></section>', f'<section class="profile-resources" id="press-contact" aria-labelledby="press-contact-title"><h2 id="press-contact-title">{escape(copy["contact_heading"])}</h2><p>{escape(copy["contact_copy"])} <a href="mailto:{data["email"]}" dir="ltr">{data["email"]}</a>.</p></section>',
              f'<section class="profile-resources" aria-labelledby="press-context-title"><h2 id="press-context-title">{escape(copy["context_heading"])}</h2><ul>']
    for link in copy['context_links']:
        context = mixed(link['context'], lang) + ' ' if link.get('context') else ''
        parts.append(f'<li>{context}<a href="{link["path"]}">{mixed(link["label"], lang)}</a></li>')
    parts += ['</ul></section>',
              f'<footer class="editorial-footer"><nav aria-label="{escape(copy["context_heading"])}"><a href="{copy["context_links"][0]["path"]}">{escape(copy["footer_about"])}</a> · <a href="/ideas.html">{escape(data["brand"]["labels"][lang]["idea_link"])}</a> · <a href="/studies/">{escape(data["brand"]["labels"][lang]["data_link"])}</a> · <a href="{copy["home_path"]}#contact">{escape(copy["footer_contact"])}</a></nav><p>{escape(copy["portrait_caption"])}</p></footer>',
              '</main>', '</body>', '</html>']
    from enrich_metadata import enrich
    return enrich(ROOT / copy['path'].lstrip('/'), '\n'.join(parts) + '\n')[0]


def main():
    check = '--check' in sys.argv
    data = json.loads((ROOT / 'locales/press.json').read_text())
    validate(data)
    changed = 0
    for lang in ('en', 'fa', 'ar'):
        path = ROOT / data['pages'][lang]['path'].lstrip('/')
        original = path.read_text() if path.exists() else None
        content = build(data, lang)
        if content == original:
            continue
        changed += 1
        print(('MISSING ' if check else 'Built ') + path.relative_to(ROOT).as_posix())
        if not check:
            if (path.read_text() if path.exists() else None) != original:
                raise RuntimeError(f'{path}: changed concurrently; preserve the other edit')
            path.write_text(content)
    if check and changed:
        raise SystemExit(1)
    print('PASS press pages: EN/FA/AR, approved English bios and existing public resources; '
          + ('no changes needed' if not changed else f'{changed} pages built'))


if __name__ == '__main__':
    main()
