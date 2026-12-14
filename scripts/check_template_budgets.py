"""Enforce transfer estimates and verify the last measured in-app long tasks offline."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import re

from check_internal_links import site_pages
from check_page_quality import page_weight
from seo_document import Document
from site_resources import resolve, LITERAL

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "scripts/fixtures/template-budgets.json"


def template(path):
    relative = re.sub(r"^(?:fa|ar)/", "", path)
    special = {
        "index.html": "home", "studies/index.html": "studies index",
        "studies/explorer.html": "interactive study explorer",
        "studies/rent-own-2026/embed.html": "study embed",
        "tools/before-you-build-ai.html": "decision guide",
    }
    if relative in special:
        return special[relative]
    if relative in {"404.html", "about.html", "press.html", "ideas.html", "speaking.html", "now.html"}:
        return Path(relative).stem
    for folder in ("work", "carousels", "writing"):
        if relative == folder + "/index.html":
            return folder + " index"
    for prefix, family in [
        ("watch/weekly-", "weekly film"), ("watch/embed/", "film embed"), ("watch/", "film"),
        ("tools/embed/", "calculator embed"), ("tools/", "calculator"), ("topics/", "topic hub"),
        ("writing/", "article"), ("work/", "case study"), ("studies/", "study"),
        ("carousels/", "carousel"),
    ]:
        if relative.startswith(prefix):
            return family
    raise ValueError(f"Assign a measured template for {path}")


def digest(data):
    return sha256(data).hexdigest()


@lru_cache(maxsize=256)
def asset(root, path):
    file = root / path
    if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to(root):
        raise ValueError(f"Missing or unsafe dependency {path}")
    return file.read_bytes()


def dependencies(root, path, doc):
    """Capture local executable code and styles, including imported modules."""
    files = {}
    embedded = set()
    queue = []
    for el in doc.elements:
        if el.tag == "script" and el.get("type") not in ("", "module", "text/javascript", "application/javascript"):
            continue
        if el.tag == "link" and "stylesheet" in el.get("rel").split():
            ref = el.get("href")
        elif el.tag in {"style", "script"}:
            ref = el.get("src")
            if not ref:
                embedded.add(digest(el.content().encode()))
        else:
            continue
        if ref:
            target = resolve(path, ref)
            if target:
                queue.append(target)
    while queue:
        target = queue.pop()
        if target in files:
            continue
        data = asset(root, target)
        files[target] = digest(data)
        if target.endswith((".js", ".mjs")):
            for ref in LITERAL.findall(data.decode()):
                if ref.split("?")[0].endswith((".mjs", ".js")):
                    child = resolve(target, ref)
                    if child and (root / child).is_file():
                        queue.append(child)
    return set(files.values()) | embedded


def inventory(root):
    sizes, code, html = {}, defaultdict(set), {}
    for file in site_pages(root):
        p = file.relative_to(root).as_posix()
        raw = file.read_bytes()
        doc = Document(raw.decode())
        group = template(p)
        sizes[p] = page_weight(root, p, doc)
        # The explorer starts its deferred full dataset even without user input.
        if p == "studies/explorer.html":
            sizes[p] += len(asset(root, "studies/explorer/data.js"))
        code[group].update(dependencies(root, p, doc))
        if group == "topic hub":
            # The hand-run weekly generator appends reviewed navigation links.
            # These still count toward bytes, and the hub generator checks them.
            raw = re.sub(rb'<section aria-labelledby="weekly-videos">.*?</section>', b"", raw, flags=re.S)
        html[p] = digest(raw)
    signatures = {k: digest("\n".join(sorted(values)).encode()) for k, values in code.items()}
    return sizes, signatures, html


def validate(limits, sizes, signatures, html):
    if set(signatures) != set(limits):
        raise ValueError("template coverage changed")
    for path, size in sizes.items():
        rule = limits[template(path)]
        if not 0 < size <= rule["max_bytes"]:
            raise ValueError(f"{path} initial bytes {size} exceed {rule['max_bytes']}")
    for key, rule in limits.items():
        if rule["code_sha256"] != signatures[key]:
            raise ValueError(f"{key} code or styles changed, remeasure in the in-app browser")
        if not rule["samples"] or not 0 < rule["max_task_ms"] <= 300:
            raise ValueError(f"{key} has no sample or invalid task budget")
        for path, sample in rule["samples"].items():
            if path not in sizes or template(path) != key or html[path] != sample["html_sha256"]:
                raise ValueError(f"{path} sample is stale")
            tasks = sample["longest_task_ms"]
            if len(tasks) != 5 or any(type(t) not in (float, int) or not math.isfinite(t)
                                      or not 0 <= t <= rule["max_task_ms"] for t in tasks):
                raise ValueError(f"{path} requires five runs inside the long-task budget")


if __name__ == "__main__":
    limits = json.loads(FIXTURE.read_text())
    sizes, signatures, html = inventory(ROOT)
    validate(limits, sizes, signatures, html)
    print(f"PASS {len(sizes)} static weights and {len(limits)} measured template budgets")
