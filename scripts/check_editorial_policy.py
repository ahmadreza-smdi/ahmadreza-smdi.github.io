"""Offline evidence, indexing and topic checks for reviewed public pages."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin
from xml.etree import ElementTree

from check_editorial_openings import opening_checks
from check_internal_links import site_pages
from check_page_quality import APPROVED_ARABIC_NAME, persian_typography
from seo_document import Document, SITE, nodes, public_url

ROOT = Path(__file__).resolve().parents[1]
REVIEWED = ROOT / "scripts/fixtures/reviewed-sources.json"


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def protected_page(path):
    route = re.sub(r"^(?:ar|fa)/", "", path)
    if "/embed/" in route or route == "studies/rent-own-2026/embed.html":
        return False
    return route.startswith(("topics/", "tools/", "work/", "studies/", "watch/weekly-")) or route in {
        "index.html", "about.html", "now.html", "press.html", "speaking.html",
        "ideas.html", "writing/index.html", "carousels/index.html",
    }


def check_route(path, doc, sitemap, target_status):
    url = public_url(path)
    if not doc.indexable():
        require(url not in sitemap, "noindex URL in sitemap")
        require(not protected_page(path), "noindex on protected page")
    else:
        require(url in sitemap, "indexable URL missing from sitemap")
    canonicals = doc.links("canonical")
    if path == "404.html" and not canonicals and not doc.indexable():
        return
    require(len(canonicals) == 1, "expected one canonical link")
    target = canonicals[0].get("href")
    require(target in target_status, "canonical target is missing")
    status, indexable, canonical = target_status[target]
    require(status == 200, "canonical target did not return 200")
    require(indexable and target in sitemap, "canonical target is not indexable")
    require(canonical == target, "canonical chain")


def check_hub(doc):
    collections = [n for block in doc.blocks() for n in nodes(json.loads(block))
                   if n.get("@type") == "CollectionPage"]
    require(len(collections) == 1, "expected one CollectionPage")
    reading = collections[0].get("mainEntity", {})
    require(reading.get("@type") == "ItemList", "missing reading list")
    links = [a for a in doc.tags("a") if a.get("data-topic-resource")]
    expected = [{"@type": "ListItem", "position": i, "url": urljoin(SITE, a.get("href")), "name": a.text()}
                for i, a in enumerate(links, 1)]
    require(expected and all(x["name"] and x["url"].startswith(SITE) for x in expected),
            "incomplete topic anchor")
    require(len({e["url"] for e in expected}) == len(expected), "topic link repeated")
    require(reading.get("numberOfItems") == len(expected)
            and reading.get("itemListElement") == expected, "topic links and ItemList differ")
    return len(expected)


def check_persian(doc):
    require(not persian_typography(doc), "incorrect Persian body letters")
    texts = [tag.text() for tag in doc.tags("title")]
    for el in doc.elements:
        if el.within(lambda node: node.get("lang").split("-")[0] == "ar"):
            continue
        texts.extend(el.get(key) for key in ("alt", "aria-label", "placeholder", "title"))
    for key in ("description", "og:description", "og:title", "og:image:alt",
                "twitter:title", "twitter:description", "twitter:image:alt"):
        texts.extend(doc.meta(key))
    require(not re.search("[يك]", "\n".join(texts).replace(APPROVED_ARABIC_NAME, "")),
            "incorrect Persian letters in metadata or labels")


def prose_digest(doc):
    # Scope the record to prose, not navigation, positions in hubs or presentation.
    prose = [(el.tag, el.text()) for el in doc.elements
             if el.tag in {"p", "li", "h1", "h2", "h3", "blockquote", "dd", "figcaption"}
             and el.within(lambda n: n.tag == "main")
             and not el.within(lambda n: n.tag in {"footer", "nav", "aside"}
                               or "article-hubs" in n.get("class").split())]
    return sha256(json.dumps(prose, ensure_ascii=False).encode()).hexdigest()


def check_sources(doc, review):
    anchors = [a for a in doc.tags("a") if a.within(lambda el: el.tag == "main")
               and not a.within(lambda el: "hidden" in el.attrs or el.get("aria-hidden") == "true")
               and a.text().strip()]
    urls = {a.get("href") for a in anchors}
    require(review["references"] and set(review["references"]) <= urls,
            "reviewed fact is missing a visible reference")
    for evidence in review["passages"]:
        matches = [el for el in doc.tags("p") if sha256(el.text().encode()).hexdigest() == evidence["sha256"]]
        require(len(matches) == 1, "reviewed factual paragraph changed")
        adjacent = [a.get("href") for a in anchors if a.within(lambda n: n is matches[0])]
        require(adjacent == evidence["sources"], "fact and inline evidence separated")
    require(prose_digest(doc) == review["prose_sha256"],
            "new or changed prose needs evidence review")


def main():
    reviewed = json.loads(REVIEWED.read_text())
    sitemap = {e.findtext("{*}loc") for e in ElementTree.parse(ROOT / "sitemap.xml").getroot()}
    docs = {f.relative_to(ROOT).as_posix(): Document(f.read_text()) for f in site_pages(ROOT)}
    # Offline status models a direct file on the static host. The --live suite
    # tests HTTP and response bytes, including directory-form canonicals.
    destinations = {}
    for p, doc in docs.items():
        targets = [a.get("href") for a in doc.links("canonical")]
        destinations[public_url(p)] = (200, doc.indexable(), targets[0] if len(targets) == 1 else "")
    require(set(reviewed) <= set(docs), "reviewed source page missing")
    hub_links = 0
    for p, doc in docs.items():
        try:
            check_route(p, doc, sitemap, destinations)
            if p.startswith("fa/"):
                check_persian(doc)
            if re.match(r"^(?:(?:ar|fa)/)?topics/", p):
                hub_links += check_hub(doc)
            if p in reviewed:
                record = reviewed[p]
                check_sources(doc, record)
                if "opening" in record:
                    stamp = subprocess.check_output(
                        ["git", "log", "-1", "--format=%cI", "--", p], cwd=ROOT, text=True
                    ).strip()
                    opening_checks((ROOT / p).read_text(), record["opening"], stamp)
        except ValueError as error:
            raise SystemExit(f"{p}: {error}") from error
    print(f"PASS {len(docs)} routes, {len(reviewed)} source reviews, {hub_links} topic entries")


if __name__ == "__main__":
    main()
