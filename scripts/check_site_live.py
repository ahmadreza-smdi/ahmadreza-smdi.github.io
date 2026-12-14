"""Manual read-only release check. Requires --live; public requests are serialized and anonymous."""

import argparse
from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import build_opener, Request, HTTPRedirectHandler

from seo_document import Document, SITE, public_url
from redirect_stubs import inspect as inspect_stub, locale as stub_locale
from check_internal_links import protected
from site_resources import inventory

ROOT = Path(__file__).resolve().parents[1]


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Reader:
    def __init__(self, interval=1.12):
        self.next = 0.0
        self.interval = max(1.0, interval)
        self.opener = build_opener(NoRedirects())

    def read(self, url, consume):
        if (
            urlsplit(url).hostname != urlsplit(SITE).hostname
            or urlsplit(url).scheme != "https"
        ):
            raise ValueError("Only the public website is permitted")
        time.sleep(max(0, self.next - time.monotonic()))
        self.next = time.monotonic() + self.interval
        headers = {"User-Agent": "Website-Review/1.0", "Accept-Encoding": "identity"}
        req = Request(url, headers=headers)
        try:
            with self.opener.open(req, timeout=30) as response:
                return (
                    response.status,
                    dict(response.headers.items()),
                    consume(response),
                )
        except HTTPError as exc:
            code = exc.code
            exc.close()
            return code, {}, consume(BytesIO())

    def get(self, url):
        return self.read(url, lambda response: response.read())

    def checksum(self, url):
        return self.read(url, stream_hash)


def stream_hash(stream):
    digest = sha256()
    total = 0
    while chunk := stream.read(256 * 1024):
        total += len(chunk)
        digest.update(chunk)
    return total, digest.hexdigest()


def excluded_files(root):
    # This repository's _config.yml uses a simple explicit block list. Refuse patterns or aliases.
    paths = []
    in_list = False
    for line in (root / "_config.yml").read_text().splitlines():
        if line == "exclude:":
            in_list = True
            continue
        if in_list and not line.strip():
            continue
        if in_list and line.lstrip().startswith("#"):
            continue
        if in_list and not line.startswith(" "):
            in_list = False
        if not in_list:
            continue
        m = re.fullmatch(r"  - ([A-Za-z0-9._/-]+)", line)
        if not m:
            raise ValueError("Unrecognized Pages exclusion; review the literal paths")
        rel = m[1].rstrip("/")
        p = root / rel
        if Path(rel).is_absolute() or ".." in Path(rel).parts or protected(rel):
            raise ValueError("Unsafe exclusion")
        if p.is_dir():
            paths.extend(
                q.relative_to(root).as_posix()
                for q in p.rglob("*")
                if q.is_file()
                and not q.is_symlink()
                and not protected(q.relative_to(root))
            )
        else:
            paths.append(rel)
    return sorted(set(paths))


def normalized_html(data):
    # Remove only the site's two documented, non-visible CDN directives; keep every other byte.
    return data.replace(b"<!--email_off-->", b"").replace(b"<!--/email_off-->", b"")


def committed_csv(root, rel):
    """Use Git's published bytes only when the working copy differs solely by CRLF."""
    local = (root / rel).read_bytes()
    if b"\r\n" not in local:
        return local, "checkout"
    blob = subprocess.run(
        ["git", "cat-file", "blob", "HEAD:" + rel], cwd=root, capture_output=True
    )
    if (
        blob.returncode == 0
        and local != blob.stdout
        and local.replace(b"\r\n", b"\n") == blob.stdout
    ):
        return blob.stdout, "committed CSV (working copy uses CRLF)"
    return local, "checkout"


def compare(root, rel, reader, want_absent=False, *, directory=False):
    p = root / rel
    if (
        protected(rel)
        or Path(rel).is_absolute()
        or ".." in Path(rel).parts
        or p.is_symlink()
    ):
        raise ValueError("Unapproved public verification path")
    if directory and (want_absent or Path(rel).name != "index.html"):
        raise ValueError("Expected a public directory index")
    endpoint = public_url(rel) if directory else SITE + quote(rel, safe="/._-")
    url = endpoint + "?v=" + secrets.token_hex(6)
    if want_absent:
        status, _, _ = reader.get(url)
        return dict(
            path=rel, url=url, status=status, mode="excluded", pass_check=status == 404
        )
    stub_result = {}
    source = "checkout"
    reference = None
    if p.suffix.lower() == ".csv":
        reference, source = committed_csv(root, rel)
    if p.stat().st_size > 650000 and p.suffix.lower() not in (
        ".html",
        ".js",
        ".mjs",
        ".css",
        ".json",
    ):
        status, _, (size, live_digest) = reader.checksum(url)
        if reference is None:
            with p.open("rb") as stream:
                expected_size, expected_digest = stream_hash(stream)
        else:
            expected_size, expected_digest = (
                len(reference),
                sha256(reference).hexdigest(),
            )
        mode = "complete file (streamed)"
        same = compare_ok = size == expected_size and live_digest == expected_digest
    else:
        status, _, data = reader.get(url)
        if reference is None:
            reference = p.read_bytes()
        size, live_digest = len(data), sha256(data).hexdigest()
        expected_size, expected_digest = len(reference), sha256(reference).hexdigest()
        same = data == reference
        compare_ok = same or (
            p.suffix == ".html" and normalized_html(reference) == normalized_html(data)
        )
        mode = "complete file"
        if p.suffix == ".html" and b"redirect-stub" in reference:
            page = Document(reference.decode("utf-8"))
            errors = inspect_stub(root, rel, page)
            if errors is not None:
                if not errors:
                    target = page.links("canonical")[0].get("href")
                    target_status, _, body = reader.get(target + "?v=" + secrets.token_hex(6))
                    html = Document(body.decode("utf-8", errors="replace")).tags("html")
                    if target_status != 200 or not html or html[0].get("lang").split("-")[0] != stub_locale(rel):
                        errors.append("live target did not return HTTP 200 in the expected language")
                    stub_result["redirect_target_status"] = target_status
                stub_result["redirect_errors"] = errors
                compare_ok = compare_ok and not errors
    return dict(
        path=rel,
        url=url,
        status=status,
        mode=mode,
        bytes=size,
        expected_bytes=expected_size,
        sha256=live_digest,
        reference_sha256=expected_digest,
        reference=source,
        raw_equal=same,
        pass_check=status == 200 and compare_ok,
        **stub_result,
    )


def probe(root, rel, reader, absent=False, directory=False):
    # Keep the first transport error in the receipt. Never retry an HTTP
    # failure or a content mismatch, and never treat a timeout as a 404.
    try:
        return compare(root, rel, reader, absent, directory=directory)
    except (OSError, URLError) as exc:
        result = compare(root, rel, reader, absent, directory=directory)
        result["first_transport_error"] = type(exc).__name__
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if not args.live:
        print("SKIP: public verification requires --live")
        return 0
    pg, resources, refs, missing = inventory(ROOT)
    excluded = excluded_files(ROOT)
    overlap = set(excluded) & resources
    if missing or overlap:
        raise SystemExit(
            f"FAIL local reachability: {len(missing)} broken references, {len(overlap)} exclusions in use"
        )
    findings = []
    reader = Reader()
    checks = [(p, True, False) for p in excluded] + [(p, False, False) for p in sorted(resources)]
    # Directory canonicals can fail separately from their physical files.
    checks.extend((p, False, True) for p in sorted(pg) if Path(p).name == "index.html")
    for rel, absent, directory in checks:
        try:
            r = probe(ROOT, rel, reader, absent, directory)
        except (OSError, ValueError, URLError) as exc:
            r = dict(path=rel, pass_check=False, error=type(exc).__name__)
        findings.append(r)
        if args.json and (
            len(findings) % 20 == 0
            or not r["pass_check"]
            or len(findings) == len(checks)
        ):
            target = args.json.with_suffix(".partial")
            target.write_text(
                json.dumps(
                    {"records": findings, "finished": len(findings) == len(checks)},
                    indent=2,
                )
                + "\n"
            )
            target.replace(args.json)
        if not r["pass_check"]:
            print("FAIL public route", rel, r.get("status", r.get("error")), flush=True)
    bad = sum(not r["pass_check"] for r in findings)
    print(
        f"{'FAIL' if bad else 'PASS'} live website: {len(pg)} pages, {len(resources) - len(pg)} resources, {len(excluded)} exclusions, {len(checks)} requests, {bad} differences"
    )
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
