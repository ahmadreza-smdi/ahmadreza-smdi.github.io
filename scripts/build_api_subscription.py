"""Build API subscription fee ceilings using the seven versioned examples."""
import argparse
import csv
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
ROUTE = 'tools/ai-api-cost-calculator/'
START = 'tools/ai-document-sample/'
TABLE = 'fee-limits.csv'
DIGEST = '342caf1f0cf5b35de6566fec1b083873d84a366cb14b003ba34f050400791bf6'
RELEASE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/monthly-usage-v1.0.0'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/monthly-usage-v1.0.0/examples/monthly-usage/'
DOWNLOAD = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/monthly-usage-v1.0.0/Samadi-AI-Monthly-Usage-1.0.zip'
GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def render(root, config, lang, series, js):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    guide = SOURCE + GUIDES[lang]
    template = (root / prefix / START / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Calculator template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Calculator title and author')
    pre, script, rest = pre.partition('<script type="application/ld+json">')
    raw, end, extra = rest.partition('</script>')
    meta = json.loads(raw)
    tool, crumb = meta['@graph']
    require(tool['url'] == here + ROUTE, 'Calculator canonical')
    pre = pre.replace(escape(tool['description']), e('desc'))
    pre = pre.replace(re.search(r'<title>(.*?)</title>', pre).group(1), e('title') + ' | ' + escape(author))
    old = crumb['itemListElement'][-1]['name']
    crumb['itemListElement'][-1]['name'] = d['short']
    extra = extra.replace(escape(old), e('short'))
    extra = re.sub(r'(<a class="skip" href="#main">)[^<]+', lambda m: m[1]+e('skip'), extra)
    tail = re.sub(r'(<a href="#main">)[^<]+', lambda m: m[1]+e('back'), tail)
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, RELEASE], softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    intro = f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e("lead")} <a href="#example">{e("leadlink")}</a></p>
<p class="note">{byline}</p></div>"""
    choices = ''.join(f'<option value="{value}">{e(k)}</option>'
                      for k, value in [('busy', '6'), ('even', '0'), ('tie', '4'), ('custom', 'custom')])
    fields = ''.join(f'<label for="{key}">{e(key)}</label>'
                     f'<input id="{key}" value="{num(value)}" type="text" inputmode="{mode}" '
                     'aria-describedby="limits problem" autocomplete="off">'
                     for key, value, mode in [('fee', '150', 'decimal'), ('cap', '1000', 'numeric'),
                                              ('extra', '0.30', 'decimal'), ('rate', '0.20', 'decimal')])
    months = ''.join(f'<label for="m{i}">{e("each")} {num(i+1)}'
                     f'<input id="m{i}" type="text" inputmode="numeric" autocomplete="off" '
                     'aria-describedby="month-note limits problem"></label>' for i in range(12))
    attrs = ' '.join(f'data-{key}="{escape(d[key])}"' for key in ['planwin', 'paywin', 'draw', 'none'])
    bills = ''.join(f'<div class="bill"><div>{e(k)}<bdi id="{k}" dir="ltr"></bdi></div>'
                    f'<meter max="1000" min="0" value="0" aria-label="{e(k)}" aria-hidden="true" id="{k}-bar"></meter></div>'
                    for k in ('metered', 'subscription'))
    metrics = ''.join(f'<div><dt>{e(k)}</dt><dd><bdi dir="ltr" id="{k}"></bdi></dd></div>'
                      for k in ['requests', 'over', 'lost', 'charge', 'premium'])
    widget = f"""<div id="api" class="pair" data-digits="{digits}" {attrs} hidden>
<section class="sheet" id="inputs"><h2>{e('setup')}</h2>
<label for="preset">{e('reset')}</label>
<select id="preset" autocomplete="off" aria-describedby="hint">{choices}</select>
<p id="hint" class="note">{e('hint')}</p>
<div class="prices">{fields}</div>
<p id="limits" class="note">{e('limits')}</p>
<h3>{e('volume')}</h3><p id="month-note">{e('monthnote')}</p>
<div class="months">{months}</div><p class="note">{e('privacy')}</p>
<a class="jump" href="#summary">{e('toresult')}</a></section>
<section class="summary" id="summary" tabindex="-1"><h2>{e('ceiling')}</h2>
<div role="status" aria-live="polite" aria-atomic="true">
<p id="problem" hidden>{e('error')}</p>
<div id="result"><p id="captext"><bdi id="ceiling" dir="ltr"></bdi><span id="impossible"></span></p>
<p id="rounding" class="hint">{e('round')}</p>
<h3>{e('compare')}</h3>{bills}
<p class="choice"><span id="outcome"></span> <bdi dir="ltr" id="difference"></bdi></p>
<dl>{metrics}</dl><p class="hint">{e("pool")}</p></div>
</div><a class="jump" href="#inputs">{e('toinputs')}</a></section></div>"""
    headings = ''.join(f'<th scope="col">{e("col"+str(i))}</th>' for i in range(1, 5))
    rows = ''
    for busy, excess, bill, limit in series:
        row = ''.join(f'<td><bdi dir="ltr">{num(v)}</bdi></td>' for v in (excess, bill, limit))
        rows += f'<tr><th scope="row">{num(busy)}</th>{row}</tr>\n'
    explanation = f"""<div class="explain">
<section id="example"><h2 id="cases">{e('why')}</h2>
<p>{e('spec')}</p>
<p>{e('example')}</p>
<p>{e('rows')}</p>
<table data-markdown-table aria-labelledby="cases">
<thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>
<p>{e('cite')} <a href="{SITE+ROUTE+TABLE}">{e('download')}</a> · <a href="{guide}">{e('source')}</a></p>
</section>
<section id="method"><h2>{e('how')}</h2>
<p>{e('formula')}</p><p>{e('limit')}</p>
<p>{e('offline')} <a href="{DOWNLOAD}">{e('kit')}</a></p>
<p><a href="{here}tools/ai-duplicate-charges/">{e('audit')}</a> · <a href="{here}tools/">{e('more')}</a></p>
</section></div>"""
    pre = pre.replace("script-src 'none'", "script-src 'self'")
    js_path = ('../../../' if prefix else '../../') + ROUTE + 'bill.js'
    js_hash = sha256(js.encode()).hexdigest()[:12]
    assets = (f'<link rel="stylesheet" href="/{ROUTE}bill.css">\n'
              f'<script defer src="{js_path}?v={js_hash}"></script>\n')
    return (pre + assets + script + graph + end + extra + intro + '\n' + widget +
            '\n' + explanation + '\n</div>\n' + mark + tail)


def fee_table(raw):
    """Validate the published fictional bills, then solve for the monthly fee in cents."""
    require(sha256(raw).hexdigest() == DIGEST, 'Review source edition')
    examples = list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))
    require(len(examples) == 7, 'Expected seven annual patterns')
    entries = []
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow(['busy_months', 'quiet_months', 'ordinary_months', 'requests', 'excess',
                  'usage_bill_usd', 'subscription_bill_usd', 'max_monthly_fee_usd'])
    for k, example in enumerate(examples):
        months = [500, 1500] * k + [1000] * (12-2*k)
        total = sum(months)
        excess = sum(max(0, n-1000) for n in months)
        cost = total * 20
        plan = 12 * 15000 + excess * 30
        limit = (cost - excess * 30) // 12
        for key, value in [('requests', total), ('excess', excess), ('unused', excess),
                           ('busy_months', k), ('quiet_months', k), ('ordinary_months', 12-2*k)]:
            require(int(example[key]) == value, 'Review demand pattern')
        require(example['metered'] == f'{cost//100}.00' and example['subscription'] == f'{plan//100}.00',
                'Check subscription and metered charges')
        require(cost % 100 == plan % 100 == 0, 'Review table precision')
        price = f'{limit//100}.{limit%100:02d}'
        entries.append((k, excess, plan//100, price))
        out.writerow([k, k, 12-2*k, total, excess, cost//100, plan//100, price])
    return entries, buf.getvalue().encode()


def outputs(root):
    config = json.loads((root / 'locales/api-subscription.json').read_text(encoding='utf-8'))
    series, table = fee_table((root / 'scripts/fixtures/monthly-usage.csv').read_bytes())
    js = (root / ROUTE / 'bill.js').read_text(encoding='utf-8')
    out = {ROUTE + TABLE: table}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, lang, series, js).encode()
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, blob in outputs(ROOT).items():
        target = ROOT / name
        if args.write:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(blob)
        elif not target.is_file() or target.read_bytes() != blob:
            raise SystemExit('Rebuild after reviewing ' + name)
    print('Checked seven subscription limits and three calculator pages.')
