"""Build or check the localized topic hubs from their public locale data.

The reading destinations and their current headings come from existing pages.
These are CollectionPages, so they do not create articles or publication dates.
"""

import argparse
from follow_blocks import enrich_follow
from build_author_boxes import STYLESHEET as AUTHOR_STYLES
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "locales/topic-hubs.json"
BASE = "https://a-samadi.com/"
IMAGE = BASE + "assets/img/ahmadreza-samadi-og.jpg"
LOCALES = {"en": "en_US", "fa": "fa_IR", "ar": "ar_AE"}
LABELS = {
    "en": {
        "name": "Ahmadreza Samadi", "home": "Home", "writing": "Writing",
        "skip": "Skip to content", "breadcrumb": "Breadcrumb", "by": "By",
        "english": "Read the English original", "author": "About the author",
        "related": "Related pages", "all_writing": "All writing",
        "profiles": "Official profiles", "contact": "Get in touch →",
        "position": "Technology Entrepreneur", "next": "Continue reading",
        "image_alt": "Ahmadreza Samadi, Dubai-based founder and technical executive",
    },
    "fa": {
        "name": "احمدرضا صمدی", "home": "صفحه اصلی", "writing": "نوشته‌ها",
        "skip": "رفتن به محتوا", "breadcrumb": "مسیر صفحه", "by": "نوشته",
        "english": "مطالعه نسخه اصلی انگلیسی", "author": "درباره نویسنده",
        "related": "صفحه‌های مرتبط", "all_writing": "همه نوشته‌ها",
        "profiles": "صفحه‌های رسمی", "contact": "تماس ←",
        "position": "کارآفرین فناوری", "next": "ادامه مطالعه",
        "image_alt": "تصویر احمدرضا صمدی",
    },
    "ar": {
        "name": "أحمدرضا صمدي", "home": "الرئيسية", "writing": "المقالات",
        "skip": "انتقل إلى المحتوى", "breadcrumb": "مسار الصفحة", "by": "بقلم",
        "english": "اقرأ النسخة الإنجليزية الأصلية", "author": "عن الكاتب",
        "related": "صفحات ذات صلة", "all_writing": "جميع المقالات",
        "profiles": "الحسابات الرسمية", "contact": "تواصل معي ←",
        "position": "رائد أعمال تقني", "next": "تابع القراءة",
        "image_alt": "صورة أحمدرضا صمدي",
    },
}


class Heading(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.inside = False
        self.parts = []
        self.canonical = None
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "h1":
            self.inside = True
        if tag == "br" and self.inside:
            self.parts.append(" ")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")

    def handle_endtag(self, tag):
        if tag == "h1":
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)

    @property
    def title(self):
        return " ".join("".join(self.parts).split())


def local_prefix(language):
    return "" if language == "en" else language + "/"


def resource(data, key, language):
    paths = data["resources"][key]["paths"]
    destination_language = language if language in paths else "en"
    relative = paths[destination_language]
    source = ROOT / relative
    if not source.is_file():
        raise ValueError(f"Missing reading destination: {relative}")
    metadata = Heading(source.read_text())
    if metadata.canonical != BASE + (relative[:-10] if relative.endswith("/index.html") else relative) or not metadata.title:
        raise ValueError(f"Invalid reading destination: {relative}")
    return {"url": BASE + relative, "href": "/" + relative,
            "title": metadata.title, "language": destination_language}


def tagged_link(destination, key, label):
    language = ' hreflang="en"' if destination["language"] == "en" else ""
    return (f'<a href="{escape(destination["href"], quote=True)}"'
            f' data-topic-resource="{escape(key, quote=True)}"{language}>'
            f'{escape(label)}</a>')


def identifier_check(copy):
    if "identifier_check" not in copy:
        return ""
    item = copy["identifier_check"]
    return (
        f'<section aria-labelledby="property-search-heading">\n'
        f'<h2 id="property-search-heading">{escape(item["heading"])}</h2>\n'
        f'<p>{escape(item["text"])} '
        f'<a href="/studies/ai-property-id-search/">{escape(item["label"])}</a></p></section>\n'
    )


def listing_review(copy):
    """Populate the worked example from the same public table readers download."""
    item = copy.get("listing_review")
    if item is None:
        return ""
    import csv
    from hashlib import sha256
    from io import StringIO

    data = (ROOT / item["table"].lstrip("/")).read_bytes()
    if sha256(data).hexdigest() != item["digest"]:
        raise ValueError("Recheck the listing examples against the updated comparison")
    rows = list(csv.DictReader(StringIO(data.decode("utf-8"))))
    values = {}
    for language in ("en", "fa"):
        row, = [r for r in rows if r["language"] == language and r["first_pair"] == "balcony+bathroom"]
        fields = {k: int(v) for k, v in row.items() if k not in ("language", "first_pair")}
        fields["held"] = fields["files"] - fields["four_retained"]
        values[language] = fields
    lines = [escape(item[k].format(**values)) for k in ("rule", "english", "persian", "cost")]
    links = [f'<a href="{escape(item[key], quote=True)}">{escape(item[key + "_label"])}</a>'
             for key in ("study", "archive", "table")]
    return (
        '<section aria-labelledby="listing-review">\n'
        f'<h2 id="listing-review">{escape(item["heading"])}</h2>\n'
        f'<p>{lines[0]}</p>\n<p>{lines[1]} {links[0]}</p>\n'
        f'<p>{lines[2]} {links[1]}</p>\n<p>{lines[3]} {links[2]}</p>\n</section>\n'
    )


def _render(data, hub, language):
    copy = hub["locales"][language]
    labels = LABELS[language]
    prefix = local_prefix(language)
    canonical = BASE + hub["paths"][language]
    biography = BASE + prefix + "about.html"
    urls = {code: BASE + path for code, path in hub["paths"].items()}
    alternates = [f'<link rel="alternate" hreflang="{code}" href="{urls[code]}">'
                  for code in ("en", "fa", "ar")]
    alternates.append(f'<link rel="alternate" hreflang="x-default" href="{urls["en"]}">')
    weekly = ""
    if language in {"en", "fa"}:
        index = ROOT / "locales/weekly-videos.json"
        items = json.loads(index.read_text()) if index.exists() else {}
        default = local_prefix(language) + "topics/tech-explained.html"
        entries = [editions[language] for editions in items.values() if language in editions
                   and editions[language].get("hub", default) == hub["paths"][language]]
        if entries:
            heading = "Weekly videos" if language == "en" else "ویدیوهای هفتگی"
            links = "".join(
                f'<li><a href="{escape(item["path"])}">{escape(item["title"])}</a></li>'
                for item in reversed(entries)
            )
            weekly = f'<section aria-labelledby="weekly-videos"><h2 id="weekly-videos">{heading}</h2><ul>{links}</ul></section>'
    rtl_head = ""
    if language != "en":
        rtl_head = ('<link rel="preload" as="font" type="font/woff2" '
                    'href="/assets/fonts/vazirmatn-arabic-wght.woff2" crossorigin>\n'
                    '<link rel="stylesheet" href="/css/rtl.css?v=20261009-lagoon4">\n')
    other_locales = "\n".join(
        f'<meta property="og:locale:alternate" content="{LOCALES[code]}">'
        for code in ("en", "fa", "ar") if code != language)

    destinations = {key: resource(data, key, language) for key in hub["ordered_resources"]}
    for key, label in copy.get("link_labels", {}).items():
        destinations[key]["title"] = label
    names = {copy["case_study"]["resource"]: copy["case_study"]["label"],
             copy["film"]["resource"]: copy["film"]["label"],
             copy["apply"]["resource"]: copy["apply"]["label"]}
    for card in copy["reading_path"]:
        names[card["resource"]] = destinations[card["resource"]]["title"]
    for key in hub.get("additional_resources", []):
        names[key] = destinations[key]["title"]
    # Mirror the visible curated path, including localized article order.
    # Weekly videos have their own registry and a separate navigation section.
    film_key = copy["film"]["resource"]
    names[film_key] = copy["film"]["label"]
    additional_keys = [key for key in hub.get("additional_resources", []) if key != film_key]
    featured = copy.get("featured", [])
    if not set(featured) <= set(additional_keys):
        raise ValueError("A featured entry is missing from the hub")
    additional_keys = featured + [key for key in additional_keys if key not in featured]
    for key in additional_keys:
        if language != "en" and destinations[key]["language"] == "en":
            names[key] += " (" + ("انگلیسی" if language == "fa" else "بالإنجليزية") + ")"
    reading = [copy["case_study"]["resource"],
               *(card["resource"] for card in copy["reading_path"]),
               *additional_keys, film_key, copy["apply"]["resource"]]
    if len(set(reading)) != len(reading) or set(reading) != set(hub["ordered_resources"]):
        raise ValueError("The visible reading path must cover every resource exactly once")
    page = {
        "@type": "CollectionPage", "@id": canonical + "#page", "url": canonical,
        "name": copy["title"], "description": copy["description"], "inLanguage": language,
        "author": {"@type": "Person", "@id": BASE + "#person",
                   "name": "Ahmadreza Samadi", "url": biography},
        "about": [{"@id": BASE + "#person"},
                  *([{"@id": BASE + ("#appraiva" if hub["id"] == "ai-real-estate" else "#royal-abraj")}] if hub.get("kind") != "explainer" else [])],
        "isPartOf": {"@id": BASE + "#website"},
        "image": {"@id": BASE + "#portrait"},
        "primaryImageOfPage": {"@id": BASE + "#portrait"},
        "mainEntity": {
            "@type": "ItemList", "@id": canonical + "#reading-path",
            "itemListOrder": "https://schema.org/ItemListOrderAscending",
            "numberOfItems": len(reading),
            "itemListElement": [
                {"@type": "ListItem", "position": index,
                 "url": destinations[key]["url"], "name": names[key]}
                for index, key in enumerate(reading, 1)
            ],
        },
    }
    if language == "en":
        page["workTranslation"] = [{"@id": urls[code] + "#page"} for code in ("fa", "ar")]
    else:
        page["translationOfWork"] = {"@id": urls["en"] + "#page"}
    schema = {"@context": "https://schema.org", "@graph": [page, {
        "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": labels["home"], "item": BASE + prefix},
            {"@type": "ListItem", "position": 2, "name": labels["writing"], "item": BASE + prefix + "writing/"},
            {"@type": "ListItem", "position": 3, "name": copy["heading"], "item": canonical},
        ],
    }]}

    case = copy["case_study"]
    context = "\n".join(f'<p>{escape(paragraph)}</p>' for paragraph in copy["context"])
    if "method" in copy:
        href, label = copy["method"]
        context += f'<p><a href="{escape(href, quote=True)}">{escape(label)}</a></p>'
    questions = "\n".join(f'<li>{escape(question)}</li>' for question in copy["questions"])
    cards = []
    numerals = "0123456789" if language == "en" else ("۰۱۲۳۴۵۶۷۸۹" if language == "fa" else "٠١٢٣٤٥٦٧٨٩")
    for index, card in enumerate(copy["reading_path"], 1):
        key = card["resource"]
        number = str(index).translate(str.maketrans("0123456789", numerals))
        cards.append(f'''<article aria-labelledby="resource-{key}">
<p class="eyebrow">{number} · {escape(card["question"])}</p>
<h2 id="resource-{key}">{tagged_link(destinations[key], key, destinations[key]["title"])}</h2>
<p>{escape(card["summary"])}</p>
</article>''')
    film = copy["film"]
    playlist = hub.get("video_playlist")
    playlist_html = ""
    if playlist is not None:
        allowed_playlists = {
            "tech-explained": {"url": "https://www.youtube.com/playlist?list=PLOY3oVQEP8UQ", "title": "Tech Explained"},
            "ai-real-estate": {"url": "https://www.youtube.com/playlist?list=PLVy10T3UbjJ0", "title": "AI × Property"},
        }
        if playlist != allowed_playlists.get(hub["id"]):
            raise ValueError("Unknown owned playlist; verify its source before adding it")
        playlist_html = ('\n<p><a href="' + escape(playlist["url"], quote=True)
                         + '" hreflang="en"><bdi>' + escape(playlist["title"])
                         + ' · YouTube</bdi></a></p>')
    lead_html = escape(copy["lead"])
    if "photo_test_phrase" in copy:
        phrase = copy["photo_test_phrase"]
        if hub["id"] != "ai-real-estate" or language != "en" or not phrase or copy["lead"].count(phrase) != 1:
            raise ValueError("Review the unique photo exercise phrase in the property introduction")
        destination = "studies/business-ai/"
        guide = (ROOT / destination / "index.html").read_text()
        if Heading(guide).canonical != BASE + destination or guide.count('id="photo-test"') != 1:
            raise ValueError("Missing property photo test in the buyer’s guide")
        before, after = copy["lead"].split(phrase)
        lead_html = (f'{escape(before)}<a href="{BASE}{destination}#photo-test">'
                     f'{escape(phrase)}</a>{escape(after)}')
    apply = copy["apply"]
    exercise_html = ""
    if "exercise" in apply:
        exercise = apply["exercise"]
        relative = exercise["path"]
        if relative != prefix + "studies/ai-instruction-test/index.html":
            raise ValueError(f"Unexpected exercise path: {relative}")
        source = Heading((ROOT / relative).read_text())
        url = BASE + relative[:-10]
        if source.canonical != url or not source.title or not exercise["label"].strip():
            raise ValueError(f"Invalid exercise destination: {relative}")
        exercise_html = (f'\n<p><a href="{escape(url, quote=True)}">'
                         f'{escape(exercise["label"])}</a></p>')
    other_hub = next(item for item in data["hubs"] if item["id"] == copy["cross_hub"]["hub"])
    cross = copy["cross_hub"]
    original_link = ""
    if language != "en":
        original_link = (f'<p class="byline"><a href="/{hub["paths"]["en"]}" '
                         f'hreflang="en" data-locale-primary="en">{escape(labels["english"])}</a></p>\n')
    additional = ""
    if hub.get("additional_resources"):
        heading = hub["all_articles_heading"][language]
        links = []
        for key in additional_keys:
            destination = destinations[key]
            label = names[key]
            links.append("<li>" + tagged_link(destination, key, label) + "</li>")
        additional = '<section aria-labelledby="topic-complete-heading"><h2 id="topic-complete-heading">' + escape(heading) + '</h2><ul>' + "\n".join(links) + '</ul></section>'
    other_topics = []
    for candidate in data["hubs"]:
        if candidate["id"] != hub["id"] and candidate["id"] != cross["hub"]:
            other_topics.append('<p><a data-hub-navigation href="/' + candidate["paths"][language] + '">' + escape(candidate["locales"][language]["heading"]) + '</a></p>')
    direction = '' if language == "en" else ' dir="rtl"'
    discovery_labels = {
        'en': ('Signature ideas', 'Property Decision Data'),
        'fa': ('ایده‌های اصلی (انگلیسی)', 'داده‌های تصمیم‌گیری ملکی (انگلیسی)'),
        'ar': ('الأفكار الرئيسية (بالإنجليزية)', 'بيانات القرار العقاري (بالإنجليزية)'),
    }[language]
    discovery = ('<p data-brand-discovery="v1"><a href="/ideas.html">' + escape(discovery_labels[0]) +
                 '</a> · <a href="/studies/">' + escape(discovery_labels[1]) + '</a></p>')
    # Keep the explanation and its readings together, ahead of the full directory.
    entry_start, entry_end = ("", "")
    if "identifier_check" in copy:
        if hub["id"] != "ai-real-estate" or language != "en":
            raise ValueError("Check the language of the property search link")
        entry_start, entry_end = '<div class="entry-content">\n', '</div>\n'
    body_class = "editorial-body topic-hub" + (" persian-page" if language == "fa" else " arabic-page" if language == "ar" else "")
    return f'''<!doctype html>
<html lang="{language}"{direction}>
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="Ahmadreza Samadi">
<title>{escape(copy["title"])}</title>
<meta name="description" content="{escape(copy["description"], quote=True)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}">
{chr(10).join(alternates)}
<link rel="alternate" type="application/rss+xml" title="Ahmadreza Samadi — English writing" href="https://a-samadi.com/writing/feed.xml">
<link rel="icon" type="image/svg+xml" href="/assets/brand/favicon.svg">
{rtl_head}<link rel="stylesheet" href="/css/site.css?v=20261009-writing1">
{AUTHOR_STYLES}
<meta property="og:type" content="website"><meta property="og:site_name" content="Ahmadreza Samadi">
<meta property="og:title" content="{escape(copy["title"], quote=True)}">
<meta property="og:description" content="{escape(copy["description"], quote=True)}">
<meta property="og:url" content="{canonical}"><meta property="og:locale" content="{LOCALES[language]}">
{other_locales}
<meta property="og:image" content="{copy.get('image', IMAGE)}"><meta property="og:image:alt" content="{escape(copy.get("image_alt", labels["image_alt"]), quote=True)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(copy["title"], quote=True)}">
<meta name="twitter:description" content="{escape(copy["description"], quote=True)}">
<meta name="twitter:image" content="{copy.get('image', IMAGE)}"><meta name="twitter:image:alt" content="{escape(copy.get("image_alt", labels["image_alt"]), quote=True)}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, indent=2)}</script>
<script src="/js/site-analytics.js?v=20261009-analytics1" defer></script>
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">{escape(labels["skip"])}</a>
<header class="editorial-header"><a href="/{prefix}"><img src="/assets/brand/ahmadreza-samadi-mark-azure.svg" alt="" width="44" height="28">{escape(labels["name"])} / {escape(labels["home"])}</a></header>
<main id="main" class="editorial">
<nav class="byline" aria-label="{escape(labels["breadcrumb"], quote=True)}"><a href="/{prefix}">{escape(labels["home"])}</a> / <a href="/{prefix}writing/">{escape(labels["writing"])}</a> / <span aria-current="page">{escape(copy["heading"])}</span></nav>
<p class="eyebrow">{escape(copy["eyebrow"])}</p>
{entry_start}<h1>{escape(copy["heading"])}</h1>
<p class="lead">{lead_html}</p>
<p class="byline">{escape(labels["by"])} <a rel="author" href="/{prefix}about.html">{escape(labels["name"])}</a></p>
{original_link}{identifier_check(copy)}{listing_review(copy)}<section aria-labelledby="topic-context-heading">
<h2 id="topic-context-heading">{escape(copy["context_heading"])}</h2>
{context}
<p>{tagged_link(destinations[case["resource"]], case["resource"], case["label"])}: {escape(case["summary"])}</p>
</section>
<nav aria-labelledby="topic-questions-heading">
<h2 id="topic-questions-heading">{escape(copy["questions_heading"])}</h2>
<ul>{questions}</ul>
</nav>
<h2 id="reading-path">{escape(copy["reading_heading"])}</h2>
{chr(10).join(cards)}
{entry_end}{additional}
{weekly}<section aria-labelledby="topic-film-heading">
<h2 id="topic-film-heading">{escape(film["heading"])}</h2>
<p>{escape(film["summary"])}</p>
<p>{tagged_link(destinations[film["resource"]], film["resource"], film["label"])}</p>{playlist_html}
</section>
<section aria-labelledby="topic-apply-heading">
<h2 id="topic-apply-heading">{escape(apply["heading"])}</h2>
<p>{escape(apply["summary"])}</p>
<p>{tagged_link(destinations[apply["resource"]], apply["resource"], apply["label"])}</p>{exercise_html}
</section>
<section aria-labelledby="topic-next-heading">
<h2 id="topic-next-heading">{escape(labels["next"])}</h2>
<p><a data-hub-navigation href="/{other_hub["paths"][language]}">{escape(cross["label"])}</a>: {escape(cross["summary"])}</p>
{chr(10).join(other_topics)}
</section>
<aside class="article-author" aria-labelledby="article-author-title">
<h2 id="article-author-title">{escape(labels["author"])}</h2>
<p>{escape(copy["author_bio"])}</p>
<p class="article-author__name"><a href="/{prefix}about.html" rel="author">{escape(labels["name"])}</a></p>
</aside>
<footer class="editorial-footer"><nav aria-label="{escape(labels["related"], quote=True)}"><a href="/{prefix}writing/">{escape(labels["all_writing"])}</a> · <a href="/{prefix}about.html#official-profiles">{escape(labels["profiles"])}</a></nav>{discovery}<p>{escape(labels["name"])} · {escape(labels["position"])}</p><a href="/{prefix}#contact">{escape(labels["contact"])}</a></footer>
</main>
</body>
</html>
'''


def render(data, hub, language):
    from enrich_metadata import enrich
    return enrich(ROOT / hub['paths'][language], _render(data, hub, language))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--backup-root", type=Path, default=ROOT.parent.parent / "Backups",
                        help="Private backup directory outside the public repository")
    args = parser.parse_args()
    backup_root = args.backup_root.resolve()
    if backup_root == ROOT or ROOT in backup_root.parents:
        raise ValueError("Backups must remain outside the public repository")
    data = json.loads(DATA.read_text())
    if data.get("primary_language") != "en":
        raise ValueError("Topic hubs must retain English as the original")
    pages = []
    for hub in data["hubs"]:
        if set(hub["paths"]) != {"en", "fa", "ar"} or set(hub["locales"]) != {"en", "fa", "ar"}:
            raise ValueError(f"Missing locale: {hub['id']}")
        for language in ("en", "fa", "ar"):
            path = ROOT / hub["paths"][language]
            expected_prefix = local_prefix(language) + "topics/"
            if not hub["paths"][language].startswith(expected_prefix) or path.suffix != ".html":
                raise ValueError(f"Unexpected generated path: {path}")
            current = path.read_text() if path.exists() else None
            pages.append((path, current, enrich_follow(render(data, hub, language))))
    changed = [(path, current, expected) for path, current, expected in pages if current != expected]
    if args.check:
        for path, _, _ in changed:
            print(f"STALE {path.relative_to(ROOT)}")
        if changed:
            raise SystemExit(1)
        print(f"PASS topic hubs: {len(pages)} generated pages match their locale data and current reading destinations")
        return
    # Back up changed, existing outputs outside the public repository before replacing them.
    existing = [(path, current) for path, current, _ in changed if current is not None]
    if existing:
        backup = backup_root / ("topic-hubs-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
        for path, current in existing:
            saved = backup / path.relative_to(ROOT)
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(current)
            if saved.read_text() != current:
                raise RuntimeError(f"Failed backup: {saved}")
        print(f"Backed up {len(existing)} changed pages to {backup}")
    for path, current, expected in changed:
        if (path.read_text() if path.exists() else None) != current:
            raise RuntimeError(f"Concurrent edit: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(expected)
        print(f"Built {path.relative_to(ROOT)}")
    print(f"PASS topic hubs: {len(pages)} pages, {len(changed)} written")


if __name__ == "__main__":
    main()
