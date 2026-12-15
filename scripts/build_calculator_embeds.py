"""Keep attributed, unmeasured calculator embeds aligned with their primary pages."""
from pathlib import Path
import html
import re,sys
ROOT=Path(__file__).resolve().parent.parent
def outbound_links(text):
    def replace(match):
        tag=match[0]
        href=re.search(r'\bhref="([^"]*)"',tag)
        if not href or html.unescape(href[1]).startswith('#'):return tag
        if not re.match(r'^(?:https?://|/|\.?\.?/)',html.unescape(href[1])):return tag
        tag=re.sub(r'\s+target="[^"]*"','',tag)
        rel=re.search(r'\s+rel="([^"]*)"',tag)
        tokens=html.unescape(rel[1]).split() if rel else []
        identity='me' in tokens
        tokens=[token for token in tokens if token!='me']
        if 'noopener' not in tokens:tokens.append('noopener')
        if identity:tokens.append('me')
        if rel:tag=tag[:rel.start()]+tag[rel.end():]
        return tag[:-1]+' target="_blank" rel="'+html.escape(' '.join(tokens),quote=True)+'">'
    return re.sub(r'<a\b[^>]*>',replace,text)
def embedded(source,stem):
    if 'data-share' not in source or 'data-print-inputs' not in source:raise ValueError('Primary calculator lacks sharing controls')
    from site_structure import GENERATED, TRAIL
    source = GENERATED.sub("", TRAIL.sub("", source))
    result=source.replace('class="property-calculator"','class="property-calculator calculator-embed"')
    result=re.sub(r'(<title>)(.*?)(</title>)',lambda m:m[1]+m[2]+' (embed)'+m[3],result,count=1)
    # Give a stand-alone embed its own preview while keeping the calculator identical.
    descriptions = {
        'rental-cash-flow': 'Embedded rental cash flow calculator. Enter annual rent, property expenses, debt payments and invested cash in AED to review a rental scenario.',
        'valuation-range': 'Embedded valuation range checker. Compare two to five estimates for the same property and review the median, range and spread.',
        'dubai-purchase-cost': 'Embedded Dubai purchase cost calculator. Review the fees and cash needed for a completed residential purchase using your own transaction details.',
    }
    if stem in descriptions:
        result = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*(")',
                        lambda m: m[1] + html.escape(descriptions[stem], quote=True) + m[2], result)
    if 'calculator-embed' not in result:result=re.sub(r'<body\b([^>]*class=")',r'<body\1calculator-embed ',result,count=1)
    result=re.sub(r'<meta name="robots" content="[^"]*">','<meta name="robots" content="noindex,follow">',result)
    result=re.sub(r'<script src="/js/site-analytics.js[^\"]*" defer></script>','',result)
    result=result.replace('</main>',f'<p class="embed-attribution">Calculator by <a href="/about.html">Ahmadreza Samadi</a> · <a href="/tools/{stem}.html">Full calculator and sources</a>. Your inputs are not independently verified facts or quotes.</p></main>',1)
    if 'site-analytics.js' in result or 'data-cf-beacon' in result:raise ValueError('Embed must not contain analytics')
    from enrich_metadata import enrich
    path = ROOT / 'tools' / 'embed' / (stem + '.html')
    return enrich(path, outbound_links(result))[0]
def main():
    check='--check' in sys.argv;changed=[]
    for stem in ['rental-cash-flow','dubai-purchase-cost','valuation-range']:
        primary=ROOT/'tools'/f'{stem}.html';destination=ROOT/'tools/embed'/f'{stem}.html';result=embedded(primary.read_text(),stem)
        old=destination.read_text() if destination.exists() else None
        if old!=result:
            changed.append(stem)
            if not check:
                if destination.exists() and destination.read_text()!=old:raise RuntimeError('Concurrent embed edit')
                destination.parent.mkdir(exist_ok=True);destination.write_text(result)
    if check and changed:raise SystemExit('STALE calculator embeds: '+', '.join(changed))
    print('PASS calculator embeds:3; '+str(len(changed))+' changes')
if __name__=='__main__':main()
