"""Build English article/carousel RSS entries and their existing film links."""

import argparse
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
from html.parser import HTMLParser
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://a-samadi.com/"
FEED_URL = BASE + "writing/feed.xml"
ATOM = "http://www.w3.org/2005/Atom"
DC = "http://purl.org/dc/elements/1.1/"
ET.register_namespace("atom", ATOM)
ET.register_namespace("dc", DC)


# These directory articles predate the feed template. Use the completion
# time of their first confirmed site build, never creation or rebuild time.
# No other article can inherit one of these dates.
FIRST_RELEASE = {
    BASE + "writing/buying-ai-document-tools/": "2026-12-17T10:58:31Z",
    BASE + "writing/compare-two-documents/": "2026-12-17T10:58:31Z",
    BASE + "writing/when-not-to-use-ai/": "2026-12-17T11:57:12Z",
}


class PageMetadata(HTMLParser):
    def __init__(self, path):
        self.load(path.read_text())

    @classmethod
    def from_text(cls, text):
        instance = cls.__new__(cls)
        instance.load(text)
        return instance

    def load(self, text):
        super().__init__()
        self.language = None
        self.canonicals = []
        self.feed_links = []
        self.records = []
        self.json_buffer = None
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.language = attrs.get("lang")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if (tag == "link" and attrs.get("rel") == "alternate"
                and attrs.get("type") == "application/rss+xml"):
            self.feed_links.append(attrs.get("href"))
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.json_buffer = ""

    def handle_data(self, data):
        if self.json_buffer is not None:
            self.json_buffer += data

    def handle_endtag(self, tag):
        if tag == "script" and self.json_buffer is not None:
            schema = json.loads(self.json_buffer)
            self.records.extend(schema.get("@graph", [schema]))
            self.json_buffer = None

    def record(self, kind, canonical, require_feed=True):
        records = [item for item in self.records if item.get("@type") == kind]
        if (self.language != "en" or self.canonicals != [canonical]
                or (self.feed_links != [FEED_URL] if require_feed else self.feed_links not in ([], [FEED_URL]))
                or len(records) != 1):
            raise ValueError(f"Invalid English metadata or RSS discovery link: {canonical}")
        record = records[0]
        if record.get("url") != canonical or record.get("inLanguage") != "en":
            raise ValueError(f"Inconsistent structured-data URL or language: {canonical}")
        return record

    def published_article(self, canonical):
        """Resolve the three dated directory pages for both RSS and Ask."""
        release = FIRST_RELEASE.get(canonical)
        record = self.record("Article", canonical, require_feed=release is None)
        if release is None:
            return record
        if (not record.get("dateCreated")
                or publication_time(record["dateCreated"]) > publication_time(release)
                or ("datePublished" in record and
                    publication_time(record["datePublished"]) != publication_time(release))):
            raise ValueError("Review the article's first release: " + canonical)
        author = record.get("author")
        authors = [r for r in self.records if r.get("@type") == "Person"
                   and r.get("@id") == BASE + "#person"]
        if (author != {"@id": BASE + "#person"} or len(authors) != 1
                or authors[0].get("name") != "Ahmadreza Samadi"
                or authors[0].get("url") != BASE + "about.html"):
            raise ValueError("Invalid directory article author: " + canonical)
        person = {k: v for k, v in authors[0].items() if k != "@context"}
        return dict(record, author=person, datePublished=release)


def publication_time(value):
    # RSS requires a time. Date-only source values use midnight UTC without
    # claiming a more precise publication time than the source provides.
    if len(value) == 10:
        return datetime.combine(date.fromisoformat(value), time(), timezone.utc)
    published = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if published.tzinfo is None:
        raise ValueError(f"Publication datetime needs a timezone: {value}")
    return published.astimezone(timezone.utc)


def build_feed():
    hub = PageMetadata(ROOT / "writing/index.html").record(
        "CollectionPage", BASE + "writing/"
    )
    articles = []
    films = {}
    for path in sorted((ROOT / "watch").glob("*.html")):
        canonical = BASE + "watch/" + path.name
        metadata = PageMetadata(path)
        if metadata.language != "en" or metadata.canonicals != [canonical]:
            raise ValueError(f"Invalid film canonical/language: {canonical}")
        videos = [r for r in metadata.records if r.get("@type") == "VideoObject"]
        if len(videos) != 1 or not videos[0].get("contentUrl"):
            raise ValueError(f"Missing unique film source: {canonical}")
        media = videos[0]["contentUrl"]
        if media in films:
            raise ValueError(f"Duplicate film source: {canonical}")
        films[media] = canonical
    for path in sorted((ROOT / "writing").glob("*.html")):
        if path.name == "index.html":
            continue
        canonical = BASE + "writing/" + path.name
        metadata = PageMetadata(path)
        article = metadata.record("Article", canonical)
        for field in ("headline", "description", "datePublished"):
            if not isinstance(article.get(field), str) or not article[field].strip():
                raise ValueError(f"Missing {field}: {canonical}")
        # The frozen hub carries the shorter declaration. Require its entire
        # author record and permit only the exact expanded role/profile set.
        from site_structure import identity
        author = hub["author"]
        if article.get("author") not in (author, {**author, **identity()}):
            raise ValueError(f"Inconsistent existing author: {canonical}")
        related = sorted({films[r["contentUrl"]] for r in metadata.records
                          if r.get("@type") == "VideoObject" and r.get("contentUrl") in films})
        articles.append((publication_time(article["datePublished"]), article, related))
    if not articles:
        raise ValueError("No English articles found")
    for path in sorted((ROOT / "carousels").glob("*.html")):
        if path.name == "index.html":
            continue
        canonical = BASE + "carousels/" + path.name
        gallery = PageMetadata(path).record("CollectionPage", canonical, require_feed=False)
        for field in ("name", "description", "datePublished"):
            if not isinstance(gallery.get(field), str) or not gallery[field].strip():
                raise ValueError(f"Missing {field}: {canonical}")
        if any(gallery.get("author", {}).get(key) != hub["author"].get(key)
               for key in ("@id", "name")):
            raise ValueError(f"Inconsistent carousel author: {canonical}")
        articles.append((publication_time(gallery["datePublished"]),
                         dict(gallery, headline=gallery["name"]), []))
    articles.sort(key=lambda item: (-item[0].timestamp(), item[1]["url"]))

    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    for tag, value in (
        ("title", hub["name"]),
        ("link", hub["url"]),
        ("description", hub["description"]),
        ("language", "en"),
        (f"{{{DC}}}creator", hub["author"]["name"]),
    ):
        ET.SubElement(channel, tag).text = value
    ET.SubElement(channel, f"{{{ATOM}}}link", {
        "href": FEED_URL, "rel": "self", "type": "application/rss+xml"
    })
    ET.SubElement(channel, f"{{{ATOM}}}link", {
        "href": BASE + "studies/business-ai/feed.xml", "rel": "related",
        "type": "application/atom+xml", "hreflang": "en",
        "title": "Business AI research by Ahmadreza Samadi",
    })
    for published, article, related in articles:
        item = ET.SubElement(channel, "item")
        for tag, value in (
            ("title", article["headline"]),
            ("link", article["url"]),
            ("description", article["description"]),
            (f"{{{DC}}}creator", article["author"]["name"]),
            ("pubDate", format_datetime(published, usegmt=True)),
        ):
            ET.SubElement(item, tag).text = value
        ET.SubElement(item, "guid", {"isPermaLink": "true"}).text = article["url"]
        for url in related:
            ET.SubElement(item, f"{{{ATOM}}}link", {
                "href": url, "rel": "related", "type": "text/html"
            })
    ET.indent(rss, space="  ")
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True) + b"\n", len(articles)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the saved feed is stale")
    args = parser.parse_args()
    content, count = build_feed()
    target = ROOT / "writing/feed.xml"
    if args.check:
        if not target.is_file() or target.read_bytes() != content:
            raise SystemExit("RSS feed is missing or stale; run python3 scripts/build_feed.py")
        print(f"PASS RSS: {count} English articles/carousels; source metadata and related films match")
    else:
        target.write_bytes(content)
        print(f"Built writing/feed.xml with {count} English articles/carousels")


if __name__ == "__main__":
    main()
