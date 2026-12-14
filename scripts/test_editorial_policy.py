"""Each deliberately broken example must be rejected, entirely offline."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.error import URLError

from check_editorial_policy import check_hub, check_persian, check_route, check_sources, prose_digest
from check_site_live import probe
from seo_document import Document, SITE, public_url


class EditorialPolicy(unittest.TestCase):
    def test_noindex_in_sitemap(self):
        doc = Document('<meta name="robots" content="noindex,follow">')
        with self.assertRaisesRegex(ValueError, "noindex URL"):
            check_route("writing/example.html", doc, {SITE + "writing/example.html"}, {})

    def test_protected_routes(self):
        doc = Document('<meta name="googlebot" content="noindex">')
        for path in ["fa/index.html", "ar/about.html", "watch/weekly-short.html", "fa/watch/weekly-test.html",
                     "studies/explorer.html", "tools/dubai-rental-yield.html", "topics/example.html",
                     "ar/press.html", "work/example.html", "writing/index.html"]:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "protected"):
                check_route(path, doc, set(), {})

    def test_broken_targets(self):
        path, url = "writing/source.html", SITE + "writing/target.html"
        doc = Document(f'<link rel="canonical" href="{url}">')
        sitemap = {url, public_url(path)}
        check_route(path, doc, sitemap, {url: (200, True, url)})
        for status in [{}, {url: (404, True, url)}, {url: (200, False, url)}, {url: (200, True, SITE)}]:
            with self.subTest(status=status), self.assertRaises(ValueError):
                check_route(path, doc, sitemap, status)

    def test_directory_target_in_live_reader(self):
        class Reader:
            def __init__(self, responses):
                self.responses = iter(responses)

            def get(self, url):
                self.url = url
                value = next(self.responses)
                if value is None:
                    raise URLError("transport")
                return value, {}, b"reviewed page"

        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_bytes(b"reviewed page")
            failed = Reader([404])
            self.assertFalse(probe(root, "index.html", failed, directory=True)["pass_check"])
            self.assertEqual(failed.url.split("?")[0], SITE)
            self.assertFalse(probe(root, "index.html", Reader([503]), directory=True)["pass_check"])
            recovered = probe(root, "index.html", Reader([None, 200]), directory=True)
            self.assertEqual(recovered["first_transport_error"], "URLError")
            self.assertTrue(recovered["pass_check"])
            with self.assertRaises(URLError):
                probe(root, "index.html", Reader([None, None]), directory=True)

    def test_hub_mismatch(self):
        items = [{"@type": "ListItem", "position": i, "url": SITE + name, "name": name}
                 for i, name in enumerate(["one", "two"], 1)]
        collection = {"@type": "CollectionPage", "mainEntity": {
            "@type": "ItemList", "numberOfItems": 2, "itemListElement": items}}
        links = '<a data-topic-resource="a" href="/one">one</a><a data-topic-resource="b" href="/two">two</a>'
        page = '<script type="application/ld+json">' + json.dumps(collection) + '</script>' + links
        self.assertEqual(check_hub(Document(page)), 2)
        for broken in [links, page.replace("/one\"", "/missing\"", 1), page.replace(">two<", ">other<"),
                       page.replace('"position": 1', '"position": 2'), page.replace("ItemList", "Thing")]:
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                check_hub(Document(broken))

    def test_persian(self):
        html = '<html lang="fa"><title>کار</title><body><p>یکی</p><q lang="ar">عربي</q></body></html>'
        check_persian(Document(html))
        for bad in (html.replace("یکی", "يکی"), html.replace("یکی", "یكی"),
                    html.replace("کار", "كار"), html.replace("<p>", '<p aria-label="ي">')):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Persian"):
                check_persian(Document(bad))

    def test_citation_scope(self):
        link = '<a href="https://example.org/proof">Reference</a>'
        html = f"<main><p>Example. {link}</p></main>"
        source = Document(html)
        record = {"references": ["https://example.org/proof"], "prose_sha256": prose_digest(source),
                  "passages": [{"sha256": sha256(source.tags("p")[0].text().encode()).hexdigest(),
                                "sources": ["https://example.org/proof"]}]}
        check_sources(source, record)
        for broken in (html.replace(link, ""), html.replace("proof", "unrelated"),
                       html.replace("<a ", "<a hidden "), html.replace(link, "Reference").replace("</p>", "</p>"+link),
                       html.replace("</main>", "<p>New claim</p></main>")):
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                check_sources(Document(broken), record)


if __name__ == "__main__":
    unittest.main()
