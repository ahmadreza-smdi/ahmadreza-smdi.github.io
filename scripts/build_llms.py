"""Build a curated /llms.txt and a complete /llms-full.txt from the public site.

English pages come first and carry the descriptions; Persian and Arabic entry points are listed
under Optional. Titles and descriptions are read from the pages themselves, so the file stays in
step with the site. Run with --check to validate both outputs and description lengths.
"""
from pathlib import Path
from answer_resources import HEAD_LINKS, PAGES, markdown, mirror_path
from seo_document import Document, public_url
from html.parser import HTMLParser
import html
import json
import re
import sys
from xml.etree import ElementTree
from build_feed import PageMetadata, publication_time

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://a-samadi.com/'
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
SUMMARY = json.loads((ROOT / 'locales/brand-layer.json').read_text())['identity']['brand_line']['en']
NOTES = ''
PROFILES = [
    ('GitHub', 'https://github.com/ahmadreza-smdi', 'Ahmadreza Samadi’s public GitHub profile, connecting his repositories with the personal website.'),
    ('YouTube', 'https://www.youtube.com/@ahmadreza-samadi', 'Ahmadreza Samadi’s YouTube channel, connecting published explainer films with his personal website.'),
    ('DEV', 'https://dev.to/ahmadreza_smdi', 'Ahmadreza Samadi’s DEV profile, connecting published technical writing with his personal website.'),
    ('LinkedIn', 'https://www.linkedin.com/in/ahmadreza-samadi', 'Professional profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Instagram', 'https://www.instagram.com/ahmadreza.samadi/', 'Instagram profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Crunchbase', 'https://www.crunchbase.com/person/ahmadreza-samadi', 'Crunchbase profile listed in the biography; public access and its website backlink remain unverified.'),
    ('Peerlist', 'https://peerlist.io/ahmadrezasmdi', 'Peerlist profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Product Hunt', 'https://www.producthunt.com/@ahmadreza_samadi', 'Product Hunt profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Wellfound', 'https://wellfound.com/u/ahmadreza-samadi', 'Wellfound profile listed by Ahmadreza Samadi as an official account on his biography page.'),
]
# Primary destinations are intentionally stable as the complete catalogue grows.
CORE_PATHS = (
    '', 'about.html', 'press.html', 'ideas.html', 'work/', 'writing/',
    'work/appraiva.html', 'work/royal-abraj.html', 'work/oxfam-novib.html', 'work/mci.html',
    'topics/business-systems-dubai.html', 'topics/ai-real-estate.html', 'topics/tech-explained.html',
    'tools/before-you-build-ai.html', 'writing/start-with-the-decision.html',
    'writing/business-ai-evaluation-cases.html', 'writing/ai-cost-per-verified-result.html',
    'writing/ai-human-review-real-estate.html', 'writing/ai-agent-safety-boundaries.html',
    'studies/', 'studies/rent-own-2026/', 'studies/rent-burden/',
    'tools/rental-cash-flow.html', 'tools/dubai-purchase-cost.html', 'tools/valuation-range.html',
    'tools/dubai-rental-yield.html', 'writing/ai-home-value-estimates.html',
    'writing/which-dubai-property-source.html', 'writing/avm-vs-appraisal.html',
    'writing/property-data-enrichment.html',
)
GROUPS = ('Profile', 'Work', 'Tools', 'Writing', 'Topics', 'Studies', 'Films', 'Explainers')
RESOURCE_DESCRIPTIONS = {
    'AI workflow cost ledger': 'AI workflow cost ledger includes retries, failed attempts and caller-defined acceptance; the workbook and worked examples are fictional.',
    'ACS2024 metro rent burden': 'ACS2024 metro rent-burden data with a CSV, chart, method and limits; not a property-level estimate.',
}


# Complete, reviewed source sentences from the two existing frozen companion
# descriptions longer than 30 words. Match the entire source string so changed
# or unknown copy still fails closed. Nothing is listed before its page exists.
REVIEWED_DESCRIPTION_SENTENCES = {
    'Mira, a fictional building manager, sees a high energy bill and wants new equipment. Instead of choosing a machine from one number, she asks for the building assets and operations to be assessed.':
        'Mira, a fictional building manager, sees a high energy bill and wants new equipment.',
    'In a fictional dispatch library, adding more helpers does not shorten the queue: every independent task waits for the same key. The illustration asks where work must be coordinated and where it can proceed independently.':
        'In a fictional dispatch library, adding more helpers does not shorten the queue: every independent task waits for the same key.',
}

# The frozen watch renderer prepends exactly this phrase to the same source.
for _source, _sentence in list(REVIEWED_DESCRIPTION_SENTENCES.items()):
    REVIEWED_DESCRIPTION_SENTENCES['Watch the English film: ' + _source] = 'Watch the English film: ' + _sentence
REVIEWED_DESCRIPTION_SENTENCES[
    'Watch the English film: Zara, a fictional research coordinator, receives an AI-generated result. A polished answer alone does not explain which assumptions support it, what was checked, or what its limitations mean.'
] = 'Watch the English film: Zara, a fictional research coordinator, receives an AI-generated result.'


class PublicResourceParser(HTMLParser):
    """Read only visible list items in the existing public-tools-data block."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.item = None
        self.in_link = False
        self.resources = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'div':
            if self.depth:
                self.depth += 1
            elif 'public-tools-data' in (attrs.get('class') or '').split():
                self.depth = 1
        if not self.depth:
            return
        if tag == 'li':
            if self.item is not None:
                raise ValueError('Nested public resource list item')
            self.item = {'text': [], 'label': [], 'url': None}
        elif tag == 'a' and self.item is not None:
            href = attrs.get('href', '')
            if href.startswith('https://github.com/ahmadreza-smdi/'):
                if self.item['url'] is not None:
                    raise ValueError('Multiple public code links in one resource')
                self.item['url'] = href
                self.in_link = True

    def handle_data(self, text):
        if self.depth and self.item is not None:
            self.item['text'].append(text)
            if self.in_link:
                self.item['label'].append(text)

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag == 'a':
            self.in_link = False
        elif tag == 'li' and self.item is not None:
            item = self.item
            self.item = None
            if item['url']:
                label = re.sub(r'\s+', ' ', ''.join(item['label'])).strip()
                text = re.sub(r'\s+', ' ', ''.join(item['text'])).strip()
                if not label or not text.startswith(label):
                    raise ValueError('Public resource must begin with its linked label')
                description = text[len(label):].lstrip(' —–-:')
                if not description:
                    raise ValueError('Public resource description is missing')
                if any(url == item['url'] for _, url, _ in self.resources):
                    raise ValueError('Duplicate public resource URL')
                self.resources.append((label, item['url'], description))
        elif tag == 'div':
            self.depth -= 1


def public_resources(text):
    parser = PublicResourceParser()
    parser.feed(text)
    parser.close()
    if parser.depth or parser.item is not None:
        raise ValueError('Incomplete public resource block')
    return parser.resources


def page_for(url):
    relative = url.replace(BASE, '', 1)
    return ROOT / (relative + 'index.html' if relative == '' or relative.endswith('/') else relative)


def meta(text, name):
    match = re.search(r'<meta\s+name="' + name + r'"\s+content="([^"]*)"', text)
    return html.unescape(match[1]).strip() if match else ''


def title(text):
    match = re.search(r'<title>([^<]*)</title>', text)
    value = html.unescape(match[1]).strip() if match else ''
    return re.sub(r'\s*\|\s*Ahmadreza Samadi$', '', value)


def entries():
    tree = ElementTree.parse(ROOT / 'sitemap.xml')
    for loc in tree.getroot().findall('s:url/s:loc', NS):
        url = loc.text.strip()
        page = page_for(url)
        if page.is_file():
            yield url, page.read_text()


def section(url):
    path = url.replace(BASE, '', 1)
    if path.startswith(('fa/', 'ar/')):
        return None
    if path in ('', 'about.html'):
        return 'Profile'
    if path.startswith('work/'):
        return 'Work'
    if path.startswith('tools/'):
        return 'Tools'
    if path.startswith('watch/'):
        return 'Films'
    if path.startswith('topics/'):
        return 'Topics'
    if path.startswith('writing/'):
        return 'Writing'
    if path.startswith('studies/'):
        return 'Studies'
    if path.startswith('carousels/'):
        return 'Explainers'
    return 'Profile'


def description(value, url):
    """Keep complete source descriptions; never silently truncate a factual qualification."""
    value = REVIEWED_DESCRIPTION_SENTENCES.get(value, value)
    count = len(value.split())
    if not 10 <= count <= 30:
        raise ValueError(f'{url}: description must have 10–30 words; found {count}')
    return value


def entry(label, url, copy, film=None):
    suffix = f' (article + [film]({film}))' if film else ''
    return f'- [{label}]({url}){suffix}: {description(copy, url)}'


def recent_companions(pages, limit=12):
    """Keep the latest published film articles and carousel galleries discoverable.

    Selection uses original metadata dates, never the build clock or an unpublished
    schedule. Paired watch links remain beside their article in the curated map.
    """
    candidates = []
    for url, text in pages.items():
        if not url.startswith((BASE + 'writing/', BASE + 'carousels/')) or not url.endswith('.html'):
            continue
        metadata = PageMetadata.from_text(text)
        kind = 'Article' if url.startswith(BASE + 'writing/') else 'CollectionPage'
        records = [r for r in metadata.records if r.get('@type') == kind]
        if kind == 'Article' and not any(r.get('@type') == 'VideoObject' for r in metadata.records):
            continue
        if len(records) != 1 or not records[0].get('datePublished'):
            raise ValueError('Missing dated companion metadata: ' + url)
        candidates.append((publication_time(records[0]['datePublished']), url))
    candidates.sort(key=lambda item: (-item[0].timestamp(), item[1]))
    return {url for _, url in candidates[:limit]}


def catalogue(pages, curated):
    groups = {name: [] for name in GROUPS}
    chosen = {BASE + path for path in CORE_PATHS}
    missing = chosen - pages.keys()
    if missing:
        raise ValueError('Missing curated destinations: ' + ', '.join(sorted(missing)))
    if curated:
        chosen.update(recent_companions(pages))
        chosen.update(url for url in pages if url.startswith(BASE + "watch/weekly-"))
    priority = {BASE + path: index for index, path in enumerate(CORE_PATHS)}
    ordered = sorted(pages, key=lambda url: priority.get(url, len(priority)))
    for url in ordered:
        text = pages[url]
        name = section(url)
        if name and (not curated or url in chosen):
            label = {BASE: 'Homepage', BASE + 'about.html': 'Biography'}.get(url) or title(text)
            film = None
            if curated and url.startswith(BASE + 'writing/'):
                links = re.findall(r'<a\b[^>]*href="(/watch/[^"#?]+\.html)"', text)
                film = next((BASE.rstrip('/') + path for path in links if BASE.rstrip('/') + path in pages), None)
            groups[name].append(entry(label, url, meta(text, 'description'), film))
    bio = Document(pages[BASE+'about.html'])
    identity = next(e.text() for e in bio.tags('p') if e.get('class') == 'lead')
    lines = ['# Ahmadreza Samadi', '', f'> {SUMMARY}', '', identity, '']
    for name, items in groups.items():
        if items:
            lines += [f'## {name}', '', *items, '']
    if not curated:
        resources = public_resources(pages[BASE+'about.html'])
        if resources:
            lines += ['## Public code and data', '', *[entry(label, url, copy) for label, url, copy in resources], '']
    lines += ['## Official profiles', '']
    profile_nodes = [a for a in bio.tags('a') if 'me' in a.get('rel').split()
                     and a.get('href').startswith('https://')
                     and a.within(lambda e: e.get('id') == 'official-profiles')]
    for label, url, _ in PROFILES:
        anchor = next((a for a in profile_nodes if a.get('href').rstrip('/') == url.rstrip('/')), None)
        if anchor:
            lines += [f'* [{anchor.text()}]({url})']
    lines += ['', '## Page and Markdown directory', '']
    linked = set(re.findall(r'\]\((https://a-samadi\.com/[^)]*)\)', '\n'.join(lines)))
    for path in sorted(PAGES):
        doc = Document(pages[public_url(path)])
        original = path[3:] if path.startswith(('fa/','ar/')) else path
        original_doc = Document(pages[public_url(original)]) if public_url(original) in pages else doc
        label = original_doc.tags('h1')[0].text() or original_doc.tags('title')[0].text()
        if path.startswith(('fa/', 'ar/')):
            label += ' ('+('Persian' if path.startswith('fa/') else 'Arabic')+')'
        canonical = public_url(path)
        if canonical in linked:
            lines.append(f'* [{label} · Markdown]({BASE}{mirror_path(path)})')
        else:
            lines.append(f'* [{label}]({canonical}) · [Markdown]({BASE}{mirror_path(path)})')
    if curated:
        lines += ['', '## Optional', '', f'* [Full site catalogue]({BASE}llms-full.txt)', '']
    else:
        lines += ['', '## Published passages', '']
        for path in HEAD_LINKS:
            if path.startswith(('fa/','ar/')):
                continue
            # Keep the English catalogue English. Locale mirrors are linked above.
            excerpt = markdown(pages[public_url(path)], path, metadata=False)
            # Inline links already have an entry in the catalogue. Preserve their visible wording.
            excerpt = re.sub(r'\[([^\]]+)\]\((?:[^()]+|\([^()]*\))*\)', r'\1', excerpt)
            lines += [excerpt.replace('\n- ', '\n• ').strip(), '']
    return '\n'.join(lines)


def build():
    pages = dict(entries())
    return {'llms.txt': catalogue(pages, curated=True), 'llms-full.txt': catalogue(pages, curated=False)}


def main():
    outputs = build()
    if '--check' in sys.argv:
        stale = [name for name, content in outputs.items()
                 if not (ROOT / name).is_file() or (ROOT / name).read_text() != content]
        if stale:
            print('MISSING or out of date: ' + ', '.join(stale) + ' (run python3 scripts/build_llms.py)')
            sys.exit(1)
        print('PASS llms.txt and llms-full.txt: current; all descriptions contain 10–30 words')
        return
    for name, content in outputs.items():
        (ROOT / name).write_text(content)
        print(f'Wrote {name} ({len(content):,} characters)')


if __name__ == '__main__':
    main()
