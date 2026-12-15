"""Verify local weekly watch pages against their copied source captions."""
import json
from pathlib import Path

from add_weekly_video import ROOT, SITE
from seo_document import Document, nodes


def pages(root):
    index = root / "locales/weekly-videos.json"
    if not index.exists():
        return {}
    return {
        row["path"].lstrip("/"): (slug, lang, editions)
        for slug, editions in json.loads(index.read_text()).items()
        for lang, row in editions.items()
    }


def check(root=ROOT):
    registry = pages(root)
    actual = {p.relative_to(root).as_posix()
              for folder in ("watch", "fa/watch")
              for p in (root / folder).glob("weekly-*.html")}
    if actual != set(registry):
        raise ValueError("Weekly page inventory differs from its registry")
    for path, (slug, lang, editions) in registry.items():
        source = root / "assets/weekly" / slug / "transcripts.json"
        expected = json.loads(source.read_text())[lang]
        doc = Document((root / path).read_text())
        details = [el for el in doc.tags("details") if "watch-transcript" in el.get("class").split()]
        visible = [p.text() for p in doc.tags("p") if p.within(lambda el: el in details)]
        films = [node for block in doc.blocks() for node in nodes(json.loads(block))
                 if node.get("@type") == "VideoObject"]
        if len(details) != 1 or visible != expected or len(films) != 1 or films[0].get("transcript") != " ".join(expected):
            raise ValueError(f"{path}: transcript or VideoObject differs from the copied source")
        links = {el.get("href") for el in doc.tags("a")}
        expected_links = {films[0]["sameAs"]}
        if "subjectOf" in films[0]:
            expected_links.add(films[0]["subjectOf"]["url"])
        hub = editions[lang].get("hub", ("fa/" if lang == "fa" else "") + "topics/tech-explained.html")
        if "/" + hub not in links or f'href="/{path}"' not in (root / hub).read_text():
            raise ValueError(f"{path}: weekly hub link is missing")
        if not expected_links <= links:
            raise ValueError(f"{path}: public post link is missing")
        if len(editions) > 1:
            targets = {el.get("hreflang"): el.get("href") for el in doc.links("alternate")}
            for code, edition in editions.items():
                if targets.get(code) != SITE + edition["path"]:
                    raise ValueError(f"{path}: missing {code} alternate")
    print(f"PASS: {len(registry)} weekly pages match their source captions and public links")


if __name__ == "__main__":
    check()
