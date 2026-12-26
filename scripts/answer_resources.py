"""Machine-readable companions to existing public HTML. No network or third-party dependencies."""
import json
import re
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree
from check_internal_links import protected
from seo_document import Document, Element, public_url, nodes
from readiness import MODULES, refine_record, semantics

ROOT = Path(__file__).resolve().parents[1]
# These established head links are independent of directory discovery.
HEAD_LINKS = tuple(json.loads((ROOT / 'locales/markdown-pages.json').read_text()))


def public_pages(root):
    paths = []
    for el in ElementTree.parse(root / "sitemap.xml").findall("{*}url/{*}loc"):
        url = el.text or ""
        rel = url.removeprefix(public_url("index.html"))
        path = rel + "index.html" if not rel or rel.endswith("/") else rel
        if (not re.fullmatch(r"(?:[a-z0-9-]+/)*[a-z0-9-]+\.html", path)
                or protected(path) or public_url(path) != url or path in paths):
            raise ValueError("Unexpected mirror source: " + path)
        paths.append(path)
    return tuple(paths)


PAGES = public_pages(ROOT)
if not set(HEAD_LINKS).issubset(PAGES):
    raise ValueError("Existing Markdown alternate lost its canonical source")
REVISIONS = {path: revision['modified'] for revision in json.loads((ROOT / 'locales/page-revisions.json').read_text())
             for path in revision['paths']}
PERSON = 'https://a-samadi.com/#person'
PORTRAIT = 'https://a-samadi.com/assets/img/ahmadreza-samadi-hero.jpg'
DESCRIPTION = 'Dubai-based technology entrepreneur who builds AI products around real business problems as Co-Founder & CTO at Appraiva and leads Royal Abraj Group as Co-Founder & CEO.'
NAME = 'Ahmadreza Samadi'
MARKDOWN_LINK = re.compile(r'<link rel="alternate" type="text/markdown" href="[^"]+"\s*/?>')
SCHEMA = re.compile(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)', re.S)
BLOCKS = set('address article aside blockquote dd details div dl dt fieldset figcaption figure form legend label h1 h2 h3 h4 h5 h6 header li main ol p pre section summary table tbody td th thead tr ul'.split())
SKIP = set('script style template noscript nav footer button input select textarea svg canvas video audio iframe'.split())
def mirror_path(path):
    return Path(path).with_suffix('.md').as_posix()

def machine_head(text, path):
    """Merge the same identifying evidence into every typed declaration. Bare IDs are references."""
    def upgrade(match):
        graph = json.loads(match[2])
        changed = False
        for node in list(nodes(graph)):
            if refine_record(node,path):
                changed = True
            page_url = public_url(path)
            identifier = node.get('@id', '')
            if (path in REVISIONS and node.get('@type') in ('WebPage','CollectionPage','ProfilePage','ItemPage','AboutPage')
                    and isinstance(identifier, str) and identifier.partition('#')[0] == page_url
                    and node.get('dateModified') != REVISIONS[path]):
                node['dateModified'] = REVISIONS[path]
                changed = True
            if node.get('@id') != PERSON or node.get('@type') != 'Person':
                continue
            image = node.get('image', {})
            if not isinstance(image, dict) or image.get('url') not in (None, PORTRAIT):
                raise ValueError(f'{path}: conflicting portrait')
            # Photo identity is independent of ownership or reuse terms.
            fields = {'@type':'ImageObject','@id':'https://a-samadi.com/#portrait','url':PORTRAIT,
                      'contentUrl':PORTRAIT,'name':NAME,'caption':'Ahmadreza Samadi in a dark suit',
                      'width':900,'height':1200}
            if any(image.get(k) != v for k,v in fields.items()) or node.get('disambiguatingDescription') != DESCRIPTION:
                node['image'] = {**image, **fields}
                node['disambiguatingDescription'] = DESCRIPTION
                changed = True
        if not changed:
            return match[0]
        value = json.dumps(graph, ensure_ascii=False, indent=2)
        return match[1]+'\n'+value+'\n'+match[3]
    head, sep, body = text.partition('</head>')
    if not sep:
        return text
    head = SCHEMA.sub(upgrade, head)
    if path in HEAD_LINKS:
        link = f'<link rel="alternate" type="text/markdown" href="/{mirror_path(path)}">'
        if MARKDOWN_LINK.search(head):
            head = MARKDOWN_LINK.sub(link, head)
        else:
            head += link+'\n'
    else:
        head = MARKDOWN_LINK.sub('', head) if MARKDOWN_LINK.search(head) else head
    return semantics(head+sep+body,path)

def markdown(text, path, *, metadata=True):
    """Transcribe main-content blocks and inline links. Exclude private-scope operator material."""
    document = Document(text)
    roots = document.tags('main')
    if len(roots) != 1:
        raise ValueError(f'{path}: expected one main element')
    url = public_url(path)
    lines = []
    def inline(node):
        if isinstance(node,str):
            return node
        if node.tag in SKIP or 'hidden' in node.attrs or node.get('aria-hidden') == 'true' or MODULES.intersection(node.get('class').split()):
            return ''
        label = ''.join(inline(ch) for ch in node.children)
        if node.tag == 'a' and label.strip() and node.get('href'):
            dest = urljoin(url,node.get('href'))
            if dest.startswith(('https://','mailto:')):
                return '['+label.strip()+']('+dest.replace(' ','%20').replace(')','%29')+')'
        if node.tag == 'br':
            return ' '
        return label
    def emit(text, prefix=''):
        value = ' '.join(text.split())
        if value:
            lines.append(prefix+value)
    def visit(node):
        if node.tag in SKIP or 'hidden' in node.attrs or node.get('aria-hidden') == 'true' or MODULES.intersection(node.get('class').split()):
            return
        if (node.get('aria-labelledby') == 'raia-title' or
                node.tag == 'p' and re.search(r'\braia\b', node.text(), re.I)):
            return
        if node.tag == 'p' and path.endswith('about.html') and any(el.tag == 'a' and ('#raia-title' in el.get('href') or 'build-ai-run-a-business.html' in el.get('href')) for el in descendants(node)):
            return
        if path.endswith('work/royal-abraj.html') and node.get('class') == 'lead':
            return
        if node.tag == 'table' and 'data-markdown-table' in node.attrs:
            # Only explicit, rectangular, single-header tables support this conversion.
            rows = []
            for item in descendants(node):
                if ('hidden' in item.attrs or item.get('aria-hidden') == 'true'
                        or 'colspan' in item.attrs or 'rowspan' in item.attrs):
                    raise ValueError(f'{path}: unsupported table visibility or span')
                if item.tag == 'caption':
                    emit(inline(item))
                if item.tag == 'tr':
                    cells = [c for c in item.children if isinstance(c, Element) and c.tag in ('td', 'th')]
                    if not cells or (not rows and any(c.tag != 'th' for c in cells)):
                        raise ValueError(f'{path}: missing table header or cells')
                    rows.append([' '.join(inline(c).split()).replace('|', r'\|') for c in cells])
            if len(rows) < 2 or any(len(row) != len(rows[0]) for row in rows):
                raise ValueError(f'{path}: nonrectangular or empty table')
            rows.insert(1, ['---'] * len(rows[0]))
            lines.append('\n'.join('| ' + ' | '.join(row) + ' |' for row in rows))
            return
        if node.tag.startswith('h') and node.tag[1:].isdigit():
            emit(inline(node), '#' * int(node.tag[1:])+' ')
            return
        buf = []
        prefix = '- ' if node.tag == 'li' else ''
        skip_operator = False
        for child in node.children:
            if path.endswith('writing/build-ai-run-a-business.html') and isinstance(child,Element):
                if child.tag == 'h2':
                    skip_operator = child.get('id') == 'operator'
                if skip_operator:
                    continue
            if isinstance(child,Element) and child.tag in BLOCKS:
                emit(''.join(buf),prefix);buf.clear()
                visit(child)
            else:
                buf.append(inline(child))
        emit(''.join(buf),prefix)
    visit(roots[0])
    # Standalone text mirrors can point readers to these sections of the HTML.
    # Keep the catalogue excerpt, menus, hidden activities and other pages unchanged.
    if metadata:
        fragments = {
            'tools/review-ai-answers/index.html': ('delivery', 'leave', 'payroll', 'findings'),
            **{locale + 'studies/ai-instruction-test/index.html': ('example', 'scoring', 'files')
               for locale in ('', 'fa/', 'ar/')},
        }.get(path, ())
        if fragments:
            def excluded(el):
                return ('hidden' in el.attrs or el.get('aria-hidden') == 'true'
                        or el.tag in SKIP - {'nav'} or MODULES.intersection(el.get('class').split()))
            content = list(descendants(roots[0]))
            links = []
            for fragment in fragments:
                anchors = [el for el in content if el.tag == 'a' and el.get('href') == '#' + fragment
                           and el.within(lambda a: a.tag == 'nav') and not el.within(excluded)]
                targets = [el for el in document.elements if el.get('id') == fragment]
                if (len(anchors) != 1 or len(targets) != 1 or targets[0] not in content
                        or targets[0].within(excluded) or not inline(anchors[0])):
                    raise ValueError(f'{path}: review the section link to #{fragment}')
                links.append(inline(anchors[0]))
            emit(' · '.join(links))

    # Keep editorial, web page and media dates distinct. No inferred dates.
    body = '\n\n'.join(lines) + '\n'
    if re.search(r'\braia\b', body, re.I):
        raise ValueError("Unreviewed material in mirror: " + path)
    if not metadata or not document.links("canonical"):
        return body
    record = document.snapshot(path)
    if record["canonical"] != url or not document.indexable():
        raise ValueError("Mirror requires a self-canonical public page: " + path)
    facts = {"canonical": url, "language": document.tags("html")[0].get("lang"),
             "title": record["title"]}
    dated = []
    for block in document.blocks():
        for item in nodes(json.loads(block)):
            if item.get("@type") == "Person" and item.get("@id") == PERSON:
                facts["person"] = {k: item[k] for k in ("@id", "name", "alternateName", "jobTitle")
                                   if k in item}
            dates = {k: item[k] for k in ("datePublished", "dateModified", "uploadDate") if item.get(k)}
            if dates:
                dated.append({"entity": item.get("@id", item.get("@type")), **dates})
    if dated:
        facts["dates"] = dated
    front = [key + ": " + json.dumps(value, ensure_ascii=False) for key, value in facts.items()]
    return "---\n" + "\n".join(front) + "\n---\n\n" + body

def descendants(node):
    for child in node.children:
        if isinstance(child,Element):
            yield child
            yield from descendants(child)
