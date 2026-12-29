"""Embed the same publication identity readers get from a study's individual RIS file."""
from datetime import datetime
from html import escape, unescape
import re

SITE = 'https://a-samadi.com/'
FIELDS = ('DC.title', 'DC.creator', 'DC.language', 'DC.identifier', 'DCTERMS.issued')
FORMAT = 'application/x-research-info-systems'


def unique(values, name):
    if len(values) != 1 or not values[0]:
        raise ValueError(f'Expected a single {name}')
    return values[0]


def without_citation(page):
    """Remove only our generated tags when using a study as another study's template."""
    for name in FIELDS:
        page = re.sub(r'<meta name="' + re.escape(name) + r'" content="[^"]+">\n', '', page)
    return re.sub(r'<link rel="describedby" type="' + FORMAT + r'" href="https://a-samadi\.com/(?:fa/|ar/)?studies/[a-z0-9-]+/samadi-[a-z0-9-]+\.ris">\n', '', page)


def with_citation(page, filename, reference):
    page = without_citation(page)
    head, body = page.split('</head>')
    lines = reference.strip().splitlines()

    def field(name):
        return unique([line[6:] for line in lines if line.startswith(name+'  - ')], name)

    author, title, lang, url, year = (field(k) for k in ('AU', 'TI', 'LA', 'UR', 'PY'))
    if (author != 'Samadi, Ahmadreza' or field('TY') != 'ELEC' or lang not in ('en', 'fa', 'ar')
            or lines[-1] != 'ER  -' or not re.fullmatch(r'\d{4}', year)):
        raise ValueError('Check the RIS identity, publication year and type')
    prefix = '' if lang == 'en' else lang + '/'
    slug = url.rstrip('/').split('/')[-1]
    if (url != SITE + prefix + 'studies/' + slug + '/'
            or filename != f'samadi-{slug}-{lang}.ris'
            or f'<html lang="{lang}"' not in head
            or f'<link rel="canonical" href="{url}"' not in head
            or f'href="{url + filename}"' not in body):
        raise ValueError('Citation must describe the visible language, page and download')
    displayed = unescape(unique(re.findall(r'<title>(.*?)</title>', head), 'page title')).split(' | ')[0]
    if displayed != title:
        raise ValueError('Title differs from the published citation')
    # Preserve the precision of the original evidence. Never use an edit date as a publication date.
    dates = set(re.findall(r'"datePublished":\s*"([^"]+)"', head))
    issued = year
    if dates:
        issued = datetime.fromisoformat(unique(list(dates), 'publication date')).date().isoformat()
        if issued[:4] != year:
            raise ValueError('Page publication date differs from RIS year')
    # RIS keeps the family name first. Readers use DC.creator as a display name.
    creator = unique(re.findall(r'<meta name="author" content="([^"]+)">', head), 'page author')
    names = {'en': 'Ahmadreza Samadi', 'fa': 'احمدرضا صمدی', 'ar': 'أحمدرضا صمدي'}
    byline = f'<p class="by"><a href="{SITE}{prefix}about.html">{escape(creator)}</a>'
    if creator != names[lang] or body.count(byline) != 1:
        raise ValueError('Study author must match the visible byline in this language')
    data = (title, creator, lang, url, issued)
    tags = ''.join(f'<meta name="{key}" content="{escape(value)}">\n'
                   for key, value in zip(FIELDS, data))
    tags += f'<link rel="describedby" type="{FORMAT}" href="{url + filename}">\n'
    return head + tags + '</head>' + body
