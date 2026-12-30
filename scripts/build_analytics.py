"""Install the guarded Cloudflare analytics loader on canonical, indexable site pages.

The sitemap is the public-page allowlist. Player embeds, 404 and verification documents
remain unmeasured. The loader itself permits only a-samadi.com and www.a-samadi.com,
so local previews and the direct GitHub hostname cannot report visits. Run --check before
publication; this script does not change Cloudflare account settings or collect test visits.
"""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from check_internal_links import site_pages
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
TAG = '<script src="/js/site-analytics.js?v=20261009-analytics1" defer></script>'
LOADER = re.compile(r'<script\s+src="/js/site-analytics\.js(?:\?[^\"]*)?"\s+defer\s*></script>')
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = None
        self.robots = ''
        self.analytics = []
        self.direct_beacons = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'link' and values.get('rel') == 'canonical':
            self.canonical = values.get('href')
        if tag == 'meta' and values.get('name', '').lower() == 'robots':
            self.robots = values.get('content', '').lower()
        if tag == 'script':
            source = urlsplit(values.get('src', ''))
            if source.path.endswith('/site-analytics.js'):
                self.analytics.append(values)
            if 'data-cf-beacon' in values or source.netloc == 'static.cloudflareinsights.com':
                self.direct_beacons.append(values)


# The research comparison runs offline. Enforce the owner's no-tracking requirement
# even if the installer is run again after a future sitemap refresh.
PRIVATE_COMPARISONS = {
    prefix + folder + '/index.html': (ROOT / folder / script).resolve()
    for prefix in ('', 'fa/')
    for folder, script in (
        ('studies/business-ai-adoption', 'compare.js'),
        ('writing/compare-two-documents', '../../studies/ai-document-conflicts/copy.js'),
        ('tools/ai-agent-cost-calculator', '../ai-agent-cost-calculator/cost.js'),
        ('tools/ai-document-test', '../../studies/ai-document-conflicts/test.js'),
    )
}

PRIVATE_COMPARISONS["tools/review-ai-answers/index.html"] = (ROOT / "tools/review-ai-answers/review.js").resolve()

PRIVATE_COMPARISONS["studies/ai-instruction-test/index.html"] = (ROOT / "studies/ai-instruction-test/test-en.js").resolve()
PRIVATE_COMPARISONS["fa/studies/ai-instruction-test/index.html"] = (ROOT / "studies/ai-instruction-test/test-fa.js").resolve()
PRIVATE_COMPARISONS["ar/studies/ai-instruction-test/index.html"] = (ROOT / "studies/ai-instruction-test/test-ar.js").resolve()

PRIVATE_COMPARISONS["ar/tools/compare-ai-offers/index.html"] = (ROOT / "ar/tools/compare-ai-offers/compare.js").resolve()

PRIVATE_COMPARISONS["ar/tools/ai-support-retest/index.html"] = (ROOT / "tools/ai-support-retest/screen.js").resolve()
PRIVATE_COMPARISONS["fa/tools/ai-support-retest/index.html"] = (ROOT / "tools/ai-support-retest/screen.js").resolve()
PRIVATE_COMPARISONS["tools/ai-support-retest/index.html"] = (ROOT / "tools/ai-support-retest/screen.js").resolve()
for prefix in ('', 'fa/', 'ar/'):
    PRIVATE_COMPARISONS[prefix + 'tools/ai-review-capacity/index.html'] = (ROOT / 'tools/ai-review-capacity/capacity.js').resolve()
    PRIVATE_COMPARISONS[prefix + 'tools/ai-tool-error-rate/index.html'] = (ROOT / 'tools/ai-tool-error-rate/rates.js').resolve()
    PRIVATE_COMPARISONS[prefix + 'tools/ai-api-cost-calculator/index.html'] = (ROOT / 'tools/ai-api-cost-calculator/bill.js').resolve()

def public_pages():
    pages = {}
    for item in ElementTree.parse(ROOT / 'sitemap.xml').findall('s:url/s:loc', NS):
        url = item.text
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or parsed.netloc != 'a-samadi.com' or parsed.query or parsed.fragment:
            raise ValueError(f'Unexpected canonical sitemap URL: {url}')
        relative = parsed.path.lstrip('/')
        if not relative or relative.endswith('/'):
            relative += 'index.html'
        path = ROOT / relative
        if not path.is_file() or path.suffix != '.html' or ROOT not in path.resolve().parents:
            raise ValueError(f'Missing or invalid public HTML page: {url}')
        if path in pages:
            raise ValueError(f'Duplicate sitemap page: {url}')
        pages[path] = url
    return pages


def install(text):
    if len(LOADER.findall(text)) > 1:
        raise ValueError('Duplicate analytics loaders')
    if LOADER.search(text):
        return LOADER.sub(lambda _: TAG, text)
    if '</head>' not in text:
        raise ValueError('Missing head closing tag')
    return text.replace('</head>', '\n' + TAG + '\n</head>', 1)


def main():
    check = '--check' in sys.argv
    pages = public_pages()
    changed = 0
    if not (ROOT / 'js/site-analytics.js').is_file():
        raise ValueError('Missing guarded analytics loader')
    for path, url in pages.items():
        original = path.read_text()
        head = Head()
        head.feed(original.partition('</head>')[0])
        if head.canonical != url or 'noindex' in head.robots:
            raise ValueError(f'{path}: sitemap page must be self-canonical and indexable')
        if head.direct_beacons:
            raise ValueError(f'{path}: remove a duplicate direct beacon before installing the guarded loader')
        if len(head.analytics) > 1:
            raise ValueError(f'{path}: duplicate analytics loaders')
        if head.analytics and len(LOADER.findall(original)) != 1:
            raise ValueError(f'{path}: analytics must use the local deferred loader')
        if path.relative_to(ROOT).as_posix() in {
            "studies/ai-document-conflicts/index.html", "fa/studies/ai-document-conflicts/index.html",
            "studies/ai-summary-missing-clauses/index.html", "fa/studies/ai-summary-missing-clauses/index.html",
            "studies/ai-adoption-gap/index.html", "fa/studies/ai-adoption-gap/index.html",
            "studies/ai-citation-stability/index.html", "fa/studies/ai-citation-stability/index.html", "ar/studies/ai-citation-stability/index.html",
            "studies/ai-booking-confirmations/index.html", "fa/studies/ai-booking-confirmations/index.html", "ar/studies/ai-booking-confirmations/index.html",
            "tools/rag-hit-rate/index.html", "fa/tools/rag-hit-rate/index.html", "ar/tools/rag-hit-rate/index.html",
            "tools/ai-duplicate-charges/index.html", "fa/tools/ai-duplicate-charges/index.html", "ar/tools/ai-duplicate-charges/index.html",
            "tools/ai-document-sample/index.html", "fa/tools/ai-document-sample/index.html", "ar/tools/ai-document-sample/index.html",
            "tools/ai-sql-join-check/index.html", "fa/tools/ai-sql-join-check/index.html", "ar/tools/ai-sql-join-check/index.html",
            "tools/ai-chat-handoff/index.html", "fa/tools/ai-chat-handoff/index.html", "ar/tools/ai-chat-handoff/index.html",
            "tools/index.html", "fa/tools/index.html", "ar/tools/index.html",
            "tools/ai-inventory-check/index.html", "fa/tools/ai-inventory-check/index.html", "ar/tools/ai-inventory-check/index.html",
            "tools/ai-use-by-firm-size/index.html", "fa/tools/ai-use-by-firm-size/index.html", "ar/tools/ai-use-by-firm-size/index.html",
            "tools/ai-use-by-technology/index.html", "fa/tools/ai-use-by-technology/index.html", "ar/tools/ai-use-by-technology/index.html",
            "tools/compare-ai-models/index.html", "fa/tools/compare-ai-models/index.html", "ar/tools/compare-ai-models/index.html",
            "tools/compare-review-queues/index.html", "fa/tools/compare-review-queues/index.html", "ar/tools/compare-review-queues/index.html",
            "tools/mrr-calculator/index.html", "fa/tools/mrr-calculator/index.html", "ar/tools/mrr-calculator/index.html",
            "tools/ai-agent-review-budget/index.html", "fa/tools/ai-agent-review-budget/index.html", "ar/tools/ai-agent-review-budget/index.html",
            "tools/business-ai-data/index.html", "fa/tools/business-ai-data/index.html", "ar/tools/business-ai-data/index.html",
            "tools/ai-pilot-checklist/index.html", "fa/tools/ai-pilot-checklist/index.html", "ar/tools/ai-pilot-checklist/index.html",
            "studies/ai-vendor-scorecard/index.html", "fa/studies/ai-vendor-scorecard/index.html", "ar/studies/ai-vendor-scorecard/index.html",
            "studies/ai-multilingual-search-evaluation/index.html", "fa/studies/ai-multilingual-search-evaluation/index.html", "ar/studies/ai-multilingual-search-evaluation/index.html",
            "studies/ai-repeat-purchase/index.html", "fa/studies/ai-repeat-purchase/index.html", "ar/studies/ai-repeat-purchase/index.html",
            "studies/ai-time-savings/index.html", "fa/studies/ai-time-savings/index.html", "ar/studies/ai-time-savings/index.html",
            "studies/ai-cost-per-resolution/index.html", "fa/studies/ai-cost-per-resolution/index.html", "ar/studies/ai-cost-per-resolution/index.html",
            "studies/ai-retry-cost/index.html", "fa/studies/ai-retry-cost/index.html", "ar/studies/ai-retry-cost/index.html",
            "studies/ai-document-accuracy/index.html", "fa/studies/ai-document-accuracy/index.html", "ar/studies/ai-document-accuracy/index.html",
            "studies/ai-property-id-search/index.html", "fa/studies/ai-property-id-search/index.html", "ar/studies/ai-property-id-search/index.html",
            "studies/ai-real-estate-eu/index.html", "fa/studies/ai-real-estate-eu/index.html", "ar/studies/ai-real-estate-eu/index.html",
            "studies/ai-construction-eu/index.html", "fa/studies/ai-construction-eu/index.html", "ar/studies/ai-construction-eu/index.html",
            "studies/ai-transport-storage-eu/index.html", "fa/studies/ai-transport-storage-eu/index.html", "ar/studies/ai-transport-storage-eu/index.html",
            "studies/business-ai/index.html", "fa/studies/business-ai/index.html", "ar/studies/business-ai/index.html",
            "writing/buying-ai-document-tools/index.html", "writing/when-not-to-use-ai/index.html",
        }:
            if head.analytics or re.search(r'<script\b[^>]*\bsrc=', original, re.I):
                raise ValueError(f'{path}: unexpected script on a static research page')
            continue
        if path.relative_to(ROOT).as_posix() in PRIVATE_COMPARISONS:
            scripts = re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', original, re.I)
            expected = PRIVATE_COMPARISONS[path.relative_to(ROOT).as_posix()]
            if head.analytics or len(scripts) != 1:
                raise ValueError(f'{path}: comparison pages must load only the local comparison script')
            src = scripts[0]
            # Both localized calculators share a cached script. Require the
            # published URL to match the current bytes on every release.
            if expected in (ROOT / 'tools/ai-agent-cost-calculator/cost.js', ROOT / 'tools/ai-review-capacity/capacity.js', ROOT / 'tools/ai-tool-error-rate/rates.js', ROOT / 'tools/ai-api-cost-calculator/bill.js'):
                version = sha256(expected.read_bytes()).hexdigest()[:12]
                src, _, query = src.partition('?')
                if query != 'v=' + version:
                    raise ValueError(f'{path}: update {expected.name}?v={version}')
            if (path.parent / src).resolve() != expected:
                raise ValueError(f'{path}: comparison pages must load only the local comparison script')
            continue
        updated = install(original)
        if updated != original:
            changed += 1
            print(('MISSING ' if check else 'Updated ') + path.relative_to(ROOT).as_posix() + ': analytics loader')
            if not check:
                if path.read_text() != original:
                    raise RuntimeError(f'{path}: changed concurrently; preserve the other edit')
                path.write_text(updated)
    excluded = 0
    for path in site_pages(ROOT):
        if path in pages or any(part in ('.git', 'node_modules') for part in path.relative_to(ROOT).parts):
            continue
        excluded += 1
        if 'site-analytics.js' in path.read_text() or 'data-cf-beacon' in path.read_text():
            raise ValueError(f'{path}: nonpublic page must not contain analytics')
    if check and changed:
        raise SystemExit(1)
    print(f'PASS analytics: {len(pages)} canonical indexable pages, {excluded} other HTML pages excluded; '
          + ('no changes needed' if not changed else f'{changed} updated'))


if __name__ == '__main__':
    main()
