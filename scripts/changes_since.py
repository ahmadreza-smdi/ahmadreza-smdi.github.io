"""Print a daily CSV of changes on the published branch. Reads only local Git objects."""
import argparse
import csv
from collections import defaultdict
from datetime import date, datetime
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote
from zoneinfo import ZoneInfo

from check_internal_links import protected
from seo_document import Document, public_url
from site_resources import resolve


ROOT = Path(__file__).resolve().parents[1]
LOCKS = ROOT / "scripts/fixtures/release-locks.json"
TZ = ZoneInfo("Asia/Tehran")
CODE = (".js", ".mjs", ".css")
FIELDS = ("population_count", "url", "publish_date", "path", "change_types",
          "site_commits", "january", "february", "shared_files", "events")
CODE_REF = re.compile(
    r"""(?:["']|url\(\s*|@import\s+)([^"'\s()<>]+\.(?:m?js|css)(?:[?#][^"'\s()<>]*)?)""",
    re.I,
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def history(ref):
    head = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()
    lines = git("log", "--reverse", "--first-parent", "--format=%H %cI", head)
    for line in lines.splitlines():
        commit, iso = line.split()
        yield commit, datetime.fromisoformat(iso).astimezone(TZ)


def tree(commit):
    result = {}
    for row in git("ls-tree", "-rz", commit).split("\0"):
        if not row:
            continue
        meta, path = row.split("\t", 1)
        result[path] = meta.split()[2]
    return result


def page(path):
    return path.endswith(".html") and not protected(path)


def loadable(path):
    return (page(path) or path.endswith(CODE)) and not protected(path) and not any(
        "credential" in x.casefold() for x in Path(path).parts
    )


def fingerprint(obj):
    return sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def describe(path, raw):
    """Separate visible text and destinations from head data and template code."""
    fields = {}
    refs = set()
    if page(path):
        doc = Document(raw)
        info = doc.snapshot(path)
        fields["title/description"] = fingerprint([info["title"], info["description"]])
        fields["structured data"] = fingerprint([json.loads(b) for b in doc.blocks()])
        bodies = doc.tags("body") or [doc.root]
        visible = [b.text() for b in bodies]
        scaffold = []
        for el in doc.elements:
            tag = el.tag
            if tag == "script" and el.get("type").lower() == "application/ld+json":
                continue
            if tag == "title" or (tag == "meta" and el.get("name") == "description"):
                continue
            if tag == "script":
                refs.add(el.get("src"))
            if tag == "link" and set(el.get("rel").lower().split()) & {
                "stylesheet", "modulepreload", "preload"
            }:
                refs.add(el.get("href"))
            if tag in {"style", "script"}:
                refs.update(CODE_REF.findall(el.content()))
            if el.within(lambda e: e.tag == "body"):
                for attr in ("alt", "aria-label", "placeholder", "title", "href"):
                    if el.get(attr) and tag != "link":
                        visible.append((tag, attr, el.get(attr)))
            attrs = {k: v for k, v in el.attrs.items()
                     if k not in {"alt", "aria-label", "placeholder", "title"}
                     and not (tag == "a" and k == "href")}
            scaffold.append((tag, attrs, el.content() if tag in {"style", "script"} else ""))
        fields["body text"] = fingerprint(visible)
        fields["template/CSS/JS"] = fingerprint(scaffold)
    else:
        refs.update(CODE_REF.findall(raw))
    targets = {resolve(path, ref) for ref in refs}
    return fields, frozenset(t for t in targets if t and t.endswith(CODE))


class Objects:
    """Batch Git reads. Only open HTML, CSS or JS. Cache small signatures by path and OID."""
    def __enter__(self):
        self.proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        return self

    def __exit__(self, *args):
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait()
        self.read.cache_clear()

    @lru_cache(maxsize=32768)
    def read(self, path, oid):
        if not loadable(path):
            raise ValueError("unexpected resource type")
        self.proc.stdin.write((oid + "\n").encode("ascii"))
        self.proc.stdin.flush()
        got, kind, size = self.proc.stdout.readline().decode().split()
        if got != oid or kind != "blob":
            raise ValueError("Git object mismatch")
        raw = self.proc.stdout.read(int(size))
        if self.proc.stdout.read(1) != b"\n":
            raise ValueError("missing blob terminator")
        return describe(path, raw.decode("utf-8"))


def dependencies(files, read):
    """Map each page to its direct and indirect code, with cycle protection."""
    result = {}
    for path in sorted(files):
        if not page(path):
            continue
        used = set()
        pending = [path]
        while pending:
            origin = pending.pop()
            for dep in read(origin, files[origin])[1]:
                if dep in files and dep not in used and loadable(dep):
                    used.add(dep)
                    pending.append(dep)
        result[path] = used
    return result


def compare(before, after, previous_deps, current_deps, read):
    modified = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    code = {p for p in modified if p.endswith(CODE)}
    for path in sorted(modified | current_deps.keys()):
        shared = (previous_deps.get(path, set()) | current_deps.get(path, set())) & code
        kinds = set()
        if shared:
            kinds.add("template/CSS/JS")
        if path in modified:
            if path not in after:
                kinds.add("removed path")
            elif path not in before:
                kinds.add("new page" if page(path) else "new file")
            elif page(path) and loadable(path):
                a, b = read(path, before[path])[0], read(path, after[path])[0]
                kinds.update(k for k in a if a[k] != b[k])
                if a == b:
                    kinds.add("template/CSS/JS")
            elif path.endswith(CODE):
                kinds.add("template/CSS/JS")
            else:
                kinds.add("file")
        if kinds:
            yield path, sorted(kinds), sorted(shared), path in modified


def report(since, until, ref="origin/site"):
    grouped = defaultdict(list)
    locks = json.loads(LOCKS.read_text())
    previous = None
    before, previous_deps = {}, {}
    with Objects() as objects:
        for commit, when in history(ref):
            if since <= when.date() <= until:
                if previous is not None and before is None:
                    before = tree(previous)
                    previous_deps = dependencies(before, objects.read)
                after = tree(commit)
                current_deps = dependencies(after, objects.read)
                for path, kinds, shared, direct in compare(
                    before, after, previous_deps, current_deps, objects.read
                ):
                    grouped[(when.date(), path)].append(dict(
                        commit=commit, time=when.isoformat(), types=kinds, direct=direct, shared=shared
                    ))
                before, previous_deps = after, current_deps
            else:
                before = None
            previous = commit
    for (day, path), events in sorted(grouped.items()):
        until_date = locks.get(path, {}).get("until")
        url = public_url(quote(path, safe="/._-"))
        yield (len(grouped), url, day.isoformat(), path,
               " | ".join(sorted({k for e in events for k in e["types"]})),
               " ".join(e["commit"] for e in events),
               int(until_date == "2027-01-06"), int(until_date == "2027-02-02"),
               " ".join(sorted({s for e in events for s in e["shared"]})),
               json.dumps(events, separators=(",", ":"), ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", type=date.fromisoformat, required=True)
    parser.add_argument("--until", type=date.fromisoformat, default=date.max)
    parser.add_argument("--ref", default="origin/site")
    args = parser.parse_args()
    if args.since > args.until:
        parser.error("--since must not follow --until")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(report(args.since, args.until, args.ref))


if __name__ == "__main__":
    main()
