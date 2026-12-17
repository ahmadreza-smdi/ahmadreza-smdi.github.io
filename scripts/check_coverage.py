"""Offline publication invariants. The separate live suite verifies actual HTTP responses."""
from collections import defaultdict
from datetime import date, datetime
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin, urldefrag
from zoneinfo import ZoneInfo

from answer_resources import PAGES, markdown, mirror_path
from check_internal_links import site_pages
from enrich_metadata import visible_trail
from seo_document import Document, SITE, nodes, public_url
from site_structure import DOCUMENT_DECISION_PAGES, COMPANIES, LOCKS, PERSON_ID, identity

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "270ba5364bcc737a7f57063e0c7f42a97a395eda"
LOCK_DIGEST = "7548331c9fea6a563f905b2aa39a9db59aa2c2b5ebc69b0fac7c212825c1586c"
HOMES = {"index.html", "fa/index.html", "ar/index.html"}
COMPANY_IDS = {name: SITE + "#" + slug for name, slug, *_ in COMPANIES}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def blob(raw):
    return sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def freeze(path, raw, record, today, exception=None):
    if not record or today >= date.fromisoformat(record["until"]):
        return False
    value = blob(raw)
    if value != record["blob"]:
        require(exception and exception.get("page") == path
                and exception.get("previous") == record["blob"]
                and exception.get("corrected") == value
                and exception.get("source", "").startswith("https://")
                and exception.get("fact") and date.fromisoformat(exception["date"]) <= today,
                f"protected bytes changed on {path}")
    return True


def graph(doc):
    return [item for block in doc.blocks() for item in nodes(json.loads(block))]


def breadcrumbs(path, text, items, destinations, held):
    trails = [n.get("itemListElement") for n in items if n.get("@type") == "BreadcrumbList"]
    shown = visible_trail(text, public_url(path))
    if not trails and not shown and (path in HOMES or held):
        return
    require(trails == [shown] and len(shown) > 1, "missing or conflicting visible breadcrumb")
    for position, row in enumerate(shown, 1):
        require(row.get("@type") == "ListItem" and row["position"] == position
                and row["name"].strip() and row["item"] in destinations,
                "invalid breadcrumb position, label or destination")


def languages(group, actual, canonical):
    expected = {}
    if len(group) > 1:
        require("en" in group, "missing default language")
        expected = dict(group, **{"x-default": group["en"]})
    for url in group.values():
        require(actual.get(url) == expected, f"missing self, default or return link at {url}")
        require(set(expected.values()) <= canonical, "noncanonical language link")


def person(items, held=False, path=None):
    own = [n for n in items if n.get("@id") == PERSON_ID]
    people = [n for n in items if n.get("@type") == "Person"]
    require(own and (people or held), "missing personal identity")
    for node in people:
        require(node.get("@id") == PERSON_ID and node.get("name") == "Ahmadreza Samadi",
                "conflicting personal identity")
        if path in DOCUMENT_DECISION_PAGES:
            require(not {"jobTitle", "worksFor", "affiliation"} & node.keys(), "unexpected employer metadata")
        for key, expected in identity(path).items():
            if held and key not in node:
                continue
            actual = node.get(key)
            if key == "sameAs":
                require(isinstance(actual, list) and sorted(actual) == sorted(expected), "profile list")
            else:
                require(actual == expected, f"identity or role order mismatch in {key}")
    for node in items:
        name = node.get("name")
        if node.get("@type") == "Organization" and name in COMPANY_IDS:
            require(node.get("@id") == COMPANY_IDS[name], f"conflicting company ID for {name}")
        if node.get("@id") in COMPANY_IDS.values() and name:
            require(name in COMPANY_IDS and node["@id"] == COMPANY_IDS[name], "misnamed company")


def mirror(path, source, actual):
    require(actual == markdown(source, path), "Markdown facts or approved visible copy changed")


def content(doc):
    def read(node):
        if isinstance(node, str):
            yield node
        elif (node.tag not in {"script", "style", "time", "template", "noscript", "svg", "nav", "footer"}
              and "hidden" not in node.attrs and node.get("aria-hidden") != "true"):
            if node.tag == "img":
                yield node.get("alt")
            for item in node.children:
                yield from read(item)
    return " ".join(
        " ".join(part for main in doc.tags("main") for part in read(main)).split())


def revision(previous, current):
    def dates(doc):
        return sorted((n.get("@id", ""), n.get("@type", ""), n["dateModified"])
                      for n in graph(doc) if "dateModified" in n)
    if dates(previous) != dates(current):
        require(content(previous) != content(current), "dateModified changed without content")


def history_check(paths):
    """Inspect each committed transition after the audited corrections and the working copy."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True)
    require(BASELINE in git("rev-list", "--first-parent", "HEAD").splitlines(),
            "audited date baseline missing from local history")
    patch = git("log", "--reverse", "--first-parent", "--no-renames", "--raw", "--no-abbrev",
                "--format=+%H", BASELINE + "..HEAD", "--", *sorted(paths))
    count = 0
    for line in patch.splitlines():
        if line.startswith("+"):
            commit = line[1:]
        if not line.startswith(":"):
            continue
        meta, path = line.split("\t", 1)
        _, _, before, after, status = meta.split()
        if status == "M" and path in paths:
            try:
                revision(Document(git("cat-file", "blob", before)), Document(git("cat-file", "blob", after)))
            except ValueError as exc:
                raise ValueError(f"{path} in {commit}: {exc}") from exc
            count += 1
    for path in git("diff", "--diff-filter=M", "--name-only", "HEAD", "--", *sorted(paths)).splitlines():
        try:
            revision(Document(git("show", "HEAD:" + path)), Document((ROOT / path).read_text()))
        except ValueError as exc:
            raise ValueError(f"{path} in working tree: {exc}") from exc
        count += 1
    return count



def main():
    today = datetime.now(ZoneInfo("Asia/Tehran")).date()
    manifest = ROOT / "scripts/fixtures/release-locks.json"
    require(sha256(manifest.read_bytes()).hexdigest() == LOCK_DIGEST, "release lock manifest changed")
    exceptions = json.loads((ROOT / "scripts/fixtures/factual-corrections.json").read_text())
    require(set(exceptions) <= set(LOCKS), "unknown frozen correction")
    held = set()
    for path, record in LOCKS.items():
        if freeze(path, (ROOT / path).read_bytes(), record, today, exceptions.get(path)):
            held.add(path)
    paths = {p.relative_to(ROOT).as_posix() for p in site_pages(ROOT)}
    available = {public_url(p) for p in paths}
    canonical = {public_url(p) for p in PAGES}
    require(canonical <= available, "missing canonical destination")
    groups = defaultdict(dict)
    actual = {}
    for path in sorted(paths):
        source = (ROOT / path).read_text()
        doc = Document(source)
        url = public_url(path)
        items = graph(doc)
        try:
            breadcrumbs(path, source, items, available, path in held)
            person(items, path in held, path)
            if path in DOCUMENT_DECISION_PAGES:
                require(not re.search(r"Appraiva|Royal[ -]Abraj|اپرایوا|رویال ابراج", source, re.I),
                        "unexpected company claims in document decision pages")
            about = {SITE + p for p in ("about.html", "fa/about.html", "ar/about.html")}
            require(any(urldefrag(urljoin(url, a.get("href")))[0] in about and a.get("href")
                        and a.text() and not a.within(lambda parent: "hidden" in parent.attrs
                                                       or parent.tag in ("template", "noscript"))
                        for a in doc.tags("a")), "missing direct About link")
            links = [e for e in doc.links("alternate") if e.get("hreflang")]
            actual[url] = {link.get("hreflang"): link.get("href") for link in links}
            require(len(actual[url]) == len(links), "duplicate language alternate")
            if url not in canonical:
                require(not doc.indexable() and not links, "noncanonical page in language family")
                continue
            require(doc.indexable() and [el.get("href") for el in doc.links("canonical")] == [url],
                    "canonical page no longer indexable at its URL")
            lang = path[:2] if path.startswith(("fa/", "ar/")) else "en"
            require(doc.tags("html")[0].get("lang") == lang, "wrong document language")
            groups[re.sub("^(?:fa|ar)/", "", path)][lang] = url
            mirror(path, source, (ROOT / mirror_path(path)).read_text())
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
    for group in groups.values():
        languages(group, actual, canonical)
    count = history_check(paths)
    print(f"PASS coverage: {len(paths)} navigation and identity checks, {len(groups)} language groups, "
          f"{len(PAGES)} mirrors, {len(held)} active holds, {count} HTML revision comparisons")


if __name__ == "__main__":
    main()
