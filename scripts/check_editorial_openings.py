"""Check the reviewed answer, supporting links and source revision on edited articles."""
from datetime import datetime
import json
from pathlib import Path
import subprocess

from check_brand import HYPE, inspect_page
from seo_document import Document, nodes

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "locales/editorial-review.json"


def opening_checks(source, record, commit):
    doc = Document(source)
    paragraphs = [el for el in doc.tags("p") if el.get("class") == "lead"]
    if len(paragraphs) != 1:
        raise ValueError("Expected one direct-answer lead")
    lead = paragraphs[0]
    citation_elements = [el for el in doc.tags("a") if el.within(lambda parent: parent is lead)]
    text = lead.text()
    for link in citation_elements:
        text = text.replace(link.text(), "", 1)
    if not 1 <= len(text.split()) <= 60:
        raise ValueError("Direct-answer lead exceeds 60 words or is empty")
    if [el.get("href") for el in citation_elements] != record["sources"]:
        raise ValueError("Opening citation links differ from the reviewed source list")
    articles = [node for block in doc.blocks() for node in nodes(json.loads(block))
                if node.get("@type") == "Article"]
    date = record["modified"]
    if len(articles) != 1 or articles[0].get("dateModified") != date:
        raise ValueError("Article modification timestamp differs from its reviewed revision")
    # Some articles cite additional references below the opening. Compare
    # both the structured list and the visible links with the reviewed URLs.
    expected = record["article_citations"]
    if articles[0].get("citation", []) != expected:
        raise ValueError("Article citations differ from the reviewed source list")
    # Two guide templates put their references after the article, inside main.
    bodies = doc.tags("main")
    if len(bodies) != 1:
        raise ValueError("Expected one main region")
    linked = {a.get("href") for a in doc.tags("a") if a.within(lambda el: el is bodies[0])}
    if set(expected + record["sources"]) - linked:
        raise ValueError("A reviewed citation is missing from the article body")
    if HYPE.search(bodies[0].text()):
        raise ValueError("Unapproved hype in article prose")
    if datetime.fromisoformat(date) > datetime.fromisoformat(commit):
        raise ValueError("Article dateModified is later than its source commit")


def main():
    review = json.loads(MANIFEST.read_text())
    for page, record in review.items():
        source = (ROOT / page).read_text()
        commit = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", "--", page], cwd=ROOT, text=True
        ).strip()
        try:
            opening_checks(source, record, commit)
            for finding in inspect_page(page, source)[-1]:
                if finding.rule == "BR-HYPE":
                    raise ValueError("Unapproved hype in the edited page")
        except ValueError as error:
            raise SystemExit(f"{page}: {error}") from error
    print(f"PASS: {len(review)} reviewed openings, citation lists and source dates")


if __name__ == "__main__":
    main()
