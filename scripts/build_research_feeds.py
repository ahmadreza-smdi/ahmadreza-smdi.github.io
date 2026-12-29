"""Build the three business AI Atom feeds from canonical study pages and sitemap revisions."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
ATOM = "http://www.w3.org/2005/Atom"
TYPE = "application/atom+xml"
LABELS = {
    "en": ("Ahmadreza Samadi", "Business AI research",
           "Studies, tests and a buyer’s guide for teams using AI at work."),
    "fa": ("احمدرضا صمدی", "پژوهش‌های هوش مصنوعی در کسب‌وکار",
           "پژوهش‌ها، آزمون‌ها و راهنمای خرید برای تیم‌هایی که در کارشان از هوش مصنوعی استفاده می‌کنند."),
    "ar": ("أحمدرضا صمدي", "أبحاث الذكاء الاصطناعي في الأعمال",
           "دراسات واختبارات ودليل شراء للفرق التي تستخدم الذكاء الاصطناعي في العمل."),
}


# These studies use the localized property-search shell or the adoption article.
# Other designs retain their existing reader and measurement baselines.
FOLLOW_STUDIES = {
    "ai-document-accuracy",
    "ai-retry-cost",
    "ai-cost-per-resolution", "ai-property-id-search", "ai-time-savings",
    "ai-repeat-purchase", "ai-vendor-scorecard", "ai-multilingual-search-evaluation",
    "ai-adoption-gap", "ai-construction-eu", "ai-real-estate-eu", "ai-transport-storage-eu",
}
REFERENCES = {
    "en": ("Cite this study (RIS)", "Reference collection including this page (RIS)"),
    "fa": ("استناد به این پژوهش (RIS)", "مجموعهٔ منابع شامل این صفحه (RIS)"),
    "ar": ("مرجع هذه الدراسة (RIS)", "مجموعة المراجع التي تضم هذه الصفحة (RIS)"),
}


def reference(root, doc, url, lang):
    """Return one verified reference or the collection that includes this page."""
    directory = "studies/business-ai/"
    group = SITE + directory + "sources-" + lang + ".ris"
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    related = {a.get("href") for a in doc.tags("a") if a.get("href").endswith(".ris")}
    if slug == "ai-document-conflicts" and not related:
        related.add(group)
    if len(related) != 1:
        raise ValueError(f"Review the citation choices on {url}")
    dest, = related
    if not dest.startswith(SITE) or not re.fullmatch(r"[a-z0-9/-]+\.ris", dest[len(SITE):]):
        raise ValueError(f"Use a local RIS citation for {url}")
    path = root / dest[len(SITE):]
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Missing citation for {url}")
    records = path.read_text(encoding="utf-8-sig").strip().split("\n\n")
    matching = [r.splitlines() for r in records if "UR  - " + url in r.splitlines()]
    if len(matching) != 1 or (dest != group and len(records) != 1):
        raise ValueError(f"Expected one matching reference for {url}")
    lines, = matching
    if (lines[0] != "TY  - ELEC" or lines[-1] != "ER  -"
            or [s for s in lines if s.startswith("AU  - ")] != ["AU  - Samadi, Ahmadreza"]
            or [s for s in lines if s.startswith("LA  - ")] != ["LA  - " + lang]
            or [s for s in lines if s.startswith("UR  - ")] != ["UR  - " + url]):
        raise ValueError(f"Check the author, language and address of {url}")
    return dest, REFERENCES[lang][int(dest == group)]


def add_author(parent, name, prefix):
    author = ET.SubElement(parent, "author")
    ET.SubElement(author, "name").text = name
    ET.SubElement(author, "uri").text = SITE + prefix + "about.html"


def iso(value):
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


def render(root, lang, sitemap):
    name, title, subtitle = LABELS[lang]
    prefix = "" if lang == "en" else lang + "/"
    hub = SITE + prefix + "studies/business-ai/"
    feed_url = hub + "feed.xml"
    resources = {}
    for item in sitemap.findall("{*}url"):
        url = item.findtext("{*}loc", "")
        if not re.fullmatch(re.escape(SITE + prefix) + r"studies/(?:ai-[a-z0-9-]+|business-ai(?:-[a-z0-9-]+)?)/", url):
            continue
        if url in resources:
            raise ValueError(f"Duplicate feed entry {url}")
        stamp = datetime.fromisoformat(item.findtext("{*}lastmod", "").replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError(f"Study revision needs a timezone for {url}")
        page = root / url.removeprefix(SITE) / "index.html"
        doc = Document(page.read_text(encoding="utf-8"))
        if (not doc.indexable() or [e.get("href") for e in doc.links("canonical")] != [url]
                or [e.get("lang") for e in doc.tags("html")] != [lang] or doc.meta("author") != [name]):
            raise ValueError(f"Review language, author or canonical address for {url}")
        heading, = doc.tags("h1")
        description, = doc.meta("description")
        if not heading.text().strip() or not description.strip():
            raise ValueError(f"Missing heading or description for {url}")
        slug = url.rstrip('/').rsplit('/', 1)[-1]
        if url == hub or slug in FOLLOW_STUDIES:
            discover = [e.get("href") for e in doc.links("alternate") if e.get("type") == TYPE]
            links = [e for e in doc.tags("a") if e.get("href") == feed_url and e.text().strip()]
            if discover != [feed_url] or len(links) != 1:
                raise ValueError(f"Missing or ambiguous feed link at {url}")
        resources[url] = (stamp.astimezone(timezone.utc), heading.text().strip(), description.strip(),
                          reference(root, doc, url, lang))
    if hub not in resources or len(resources) < 2:
        raise ValueError(f"Missing guide or studies for {lang}")
    rows = sorted(sorted(resources), key=lambda url: resources[url][0], reverse=True)
    feed = ET.Element("feed", {"xmlns": ATOM, "xml:lang": lang})
    ET.SubElement(feed, "id").text = feed_url
    ET.SubElement(feed, "title").text = f"{title} · {name}"
    ET.SubElement(feed, "subtitle").text = subtitle
    ET.SubElement(feed, "updated").text = iso(resources[rows[0]][0])
    ET.SubElement(feed, "link", href=feed_url, rel="self", type=TYPE)
    ET.SubElement(feed, "link", href=hub, rel="alternate", type="text/html")
    library = {
        "en": "Business AI references in English (RIS)",
        "fa": "منابع فارسی هوش مصنوعی در کسب‌وکار (RIS)",
        "ar": "مراجع الذكاء الاصطناعي للأعمال بالعربية (RIS)",
    }
    ET.SubElement(feed, "link", href=SITE + "studies/business-ai/references-" + lang + ".ris",
                  rel="related", type="application/x-research-info-systems",
                  hreflang=lang, title=library[lang])
    add_author(feed, name, prefix)
    for url in rows:
        updated, heading, summary, (citation, label) = resources[url]
        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "id").text = url
        ET.SubElement(entry, "title").text = heading
        ET.SubElement(entry, "updated").text = iso(updated)
        ET.SubElement(entry, "link", href=url, rel="alternate", type="text/html", hreflang=lang)
        add_author(entry, name, prefix)
        ET.SubElement(entry, "link", href=citation, rel="related", hreflang=lang, title=label)
        ET.SubElement(entry, "summary").text = summary
    ET.indent(feed, "  ")
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True) + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify feed bytes without writing")
    args = parser.parse_args()
    sitemap = ET.parse(ROOT / "sitemap.xml")
    outputs = {}
    for lang in LABELS:
        path = ROOT / ("" if lang == "en" else lang) / "studies/business-ai/feed.xml"
        outputs[path] = render(ROOT, lang, sitemap)
    for path, data in outputs.items():
        if path.is_symlink() or path != path.resolve():
            raise ValueError(f"Unsafe feed destination {path}")
        original = path.read_bytes() if path.exists() else None
        if original != data:
            if args.check:
                parser.error(f"Missing or stale research feed {path.relative_to(ROOT)}")
            if (path.read_bytes() if path.exists() else None) != original:
                raise RuntimeError(f"Concurrent feed edit at {path}")
            path.write_bytes(data)
        print(f"{path.relative_to(ROOT)} · {len(ET.fromstring(data).findall('{*}entry'))} entries")


if __name__ == "__main__":
    main()
