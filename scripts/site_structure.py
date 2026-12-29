"""Shared public trails and linked identity for the hand-run metadata builders."""
import html
import json
from pathlib import Path
import re

from identity_links import verified_profiles
from seo_document import Document, SITE, nodes, public_url

ROOT = Path(__file__).resolve().parents[1]
LOCKS = json.loads((ROOT / "scripts/fixtures/release-locks.json").read_text())
LANG = {
    "en": ("Breadcrumb", "Home", "Writing"),
    "fa": ("مسیر صفحه", "خانه", "نوشته‌ها"),
    "ar": ("مسار التنقل", "الرئيسية", "المقالات"),
}
PERSON_ID = SITE + "#person"
COMPANIES = [
    ("Appraiva", "appraiva", "Co-Founder & CTO", None),
    ("Royal Abraj Group", "royal-abraj", "Co-Founder & CEO", "2022"),
]
TRAIL = re.compile(r'<!-- path:start -->.*?<!-- path:end -->', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
GENERATED = re.compile(r'<!-- local-graph:start -->.*?<!-- local-graph:end -->', re.S)
PROFILES = verified_profiles()


def identity():
    return {
        "alternateName": ["Ahmad Samadi"],
        "sameAs": list(PROFILES),
        "jobTitle": [f"{role}, {company}" for company, _, role, _ in COMPANIES],
        "worksFor": [
            {"@type": "OrganizationRole", "roleName": role, **({"startDate": start} if start else {}),
             "worksFor": {"@id": SITE + "#" + slug}}
            for _, slug, role, start in COMPANIES
        ],
    }


def roles_with_employers(roles):
    """Expand only the public fields approved for a translated biography."""
    source = (ROOT / "about.html").read_text(encoding="utf-8")
    fields = ("@type", "@id", "name", "url", "description")
    companies = {}
    for match in SCHEMA.finditer(source):
        for node in json.loads(match[2]).get("@graph", []):
            if node.get("@type") != "Organization":
                continue
            key = node["@id"]
            if key in companies:
                raise ValueError("Duplicate employer in source biography")
            companies[key] = {field: node[field] for field in fields}
    expanded = []
    for role in roles:
        ref = role["worksFor"]
        if set(ref) != {"@id"} or ref["@id"] not in companies:
            raise ValueError("Expected one known employer reference")
        expanded.append({**role, "worksFor": companies[ref["@id"]]})
    return expanded


def schema_block(node):
    body = json.dumps({"@context": "https://schema.org", **node}, ensure_ascii=False, indent=2)
    return ('<!-- local-graph:start --><script type="application/ld+json">\n'
            + body.replace("</", "<\\/") + '\n</script><!-- local-graph:end -->')


def localized_source(source):
    """Keep the English guide's additional navigation out of the older locked translations."""
    def strip(match):
        graph = json.loads(match[2])
        changed = False
        for node in nodes(graph):
            if node.get("@type") == "WebApplication":
                changed |= node.pop("dateModified", None) is not None
            if node.get("@type") == "Person" and node.get("@id") == PERSON_ID:
                for key in identity():
                    changed |= node.pop(key, None) is not None
        if not changed:
            return match[0]
        return match[1] + "\n" + json.dumps(graph, ensure_ascii=False, indent=2) + "\n" + match[3]
    return SCHEMA.sub(strip, GENERATED.sub("", TRAIL.sub("", source)))


def add_identity(text, path):
    if path in LOCKS:
        return text
    seen = False

    def fill(match):
        nonlocal seen
        graph = json.loads(match[2])
        changed = False
        for node in nodes(graph):
            if node.get("@type") != "Person" or node.get("@id") != PERSON_ID:
                continue
            seen = True
            for key, value in identity().items():
                if key not in node:
                    node[key] = value
                    changed = True
        if not changed:
            return match[0]
        return match[1] + "\n" + json.dumps(graph, ensure_ascii=False, indent=2) + "\n" + match[3]

    text = SCHEMA.sub(fill, text)
    if seen:
        return text
    person = {"@type": "Person", "@id": PERSON_ID, "name": "Ahmadreza Samadi",
              "url": SITE + "about.html", **identity()}
    return text.replace("</head>", schema_block(person) + "</head>", 1)


def add_trail(text, path, visible_trail):
    """Retain authored trails. Only use existing parents with real destinations."""
    if path in LOCKS or path in ("index.html", "ar/index.html", "fa/index.html"):
        return text
    url = public_url(path)
    existing = visible_trail(text, url)
    if not existing:
        lang = path[:2] if path.startswith(("ar/", "fa/")) else "en"
        prefix = "/" if lang == "en" else "/" + lang + "/"
        base = path.removeprefix(prefix.lstrip("/"))
        nav, home, writing = LANG[lang]
        doc = Document(text)
        title = doc.snapshot(path)["title"].split(" | ")[0]
        titles = {
            "404.html": "Page not found", "now.html": "Now", "press.html": "Press",
            "tools/before-you-build-ai.html": "Before you build the AI",
            "tools/rental-cash-flow.html": "Rental cash flow",
            "tools/valuation-range.html": "Valuation range",
            "ar/work/oxfam-novib.html": "Oxfam Novib",
        }
        current = html.escape(titles.get(path, title))
        crumbs = [f'<a href="{prefix}">{home}</a>']
        if base.startswith("watch/embed/"):
            full = re.search(r'<p>(<a href="/watch/[^"]+" target="_top">Full transcript and sources</a>)', text)
            if not full:
                raise ValueError("Missing player attribution in " + path)
            links = '<a href="/" target="_top">Home</a> / ' + full[1]
            span = f'<span role="navigation" aria-label="{nav}">{links}</span>'
            text = text.replace(full[0], "<p>" + span, 1)
        else:
            main = re.search(r'<main\b[^>]*>', text)
            if not main:
                raise ValueError("No main element in " + path)
            start = end = main.end()
            if path in ("tools/rental-cash-flow.html", "tools/before-you-build-ai.html"):
                # These two layouts render links in the surrounding text weight.
                crumbs[0] = '<a href="/" style="text-decoration:underline">Home</a>'
            if base.startswith("watch/weekly-"):
                parent = re.match(r'\s*<nav class="byline"[^>]*>(<a href="[^"]+">.+?</a>)</nav>',
                                  text[start:])
                if not parent:
                    raise ValueError("Missing weekly topic in " + path)
                crumbs.append(parent[1])
                end += parent.end()
            elif base.startswith("watch/"):
                crumbs.append(f'<a href="{prefix}writing/">{writing}</a>')
            elif base.startswith("carousels/") and base != "carousels/index.html":
                crumbs.append('<a href="/carousels/">Carousels</a>')
            elif base.startswith("work/") and base != "work/index.html":
                name = {"ar": "أعمال مختارة", "fa": "پروژه‌های منتخب", "en": "Selected work"}[lang]
                crumbs.append(f'<a href="{prefix}work/">{name}</a>')
            elif base.startswith("tools/embed/"):
                primary = doc.snapshot(path)["canonical"]
                current = ('<a href="' + html.escape(primary) + '" target="_blank" rel="noopener">'
                           + html.escape(title.removesuffix(" (embed)")) + '</a>')
                crumbs[0] = '<a href="/" target="_blank" rel="noopener">Home</a>'
            crumbs.append(current)
            markup = f'<nav class="byline" aria-label="{nav}">' + " / ".join(crumbs) + '</nav>'
            text = text[:start] + "<!-- path:start -->" + markup + "<!-- path:end -->" + text[end:]
    if '"BreadcrumbList"' not in text:
        items = visible_trail(text, url)
        if len(items) < 2:
            raise ValueError("Incomplete navigation for " + path)
        trail = {"@type": "BreadcrumbList", "@id": url + "#breadcrumbs", "itemListElement": items}
        text = text.replace("</head>", schema_block(trail) + "</head>", 1)
    return text
