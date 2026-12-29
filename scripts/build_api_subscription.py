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
LIMITS = 'rollover-fees.csv'
CARRY_SOURCE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/rollover-v1.0.0/examples/rollover/'
CARRY_ZIP = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/rollover-v1.0.0/Samadi-API-Rollover-1.0.zip'
ORDERS_SHA = '914eadbdccddd802fe320f0df82ff46652438148301ed80bfe41ea1b5aa8fefd'
DIGEST = '342caf1f0cf5b35de6566fec1b083873d84a366cb14b003ba34f050400791bf6'
RELEASE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/monthly-usage-v1.0.0'
SOURCE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/monthly-usage-v1.0.0/examples/monthly-usage/'
DOWNLOAD = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/monthly-usage-v1.0.0/Samadi-AI-Monthly-Usage-1.0.zip'
GUIDES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def render(root, config, lang, series, limits, js):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    guide = SOURCE + GUIDES[lang]
    carry_guide = CARRY_SOURCE + GUIDES[lang]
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
                dateModified=config['modified'], citation=[guide, RELEASE, carry_guide], softwareVersion='1.1')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    intro = f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e("lead")} <a href="#example">{e("leadlink")}</a> · <a href="#rollover">{e("carryLink")}</a></p>
<p class="note">{byline}</p></div>"""
    choices = ''.join(f'<option value="{value}">{e(k)}</option>'
                      for k, value in [('busy', '6'), ('even', '0'), ('tie', '4'), ('pairs', 'pairs'),
                                       ('low', 'low'), ('high', 'high'), ('custom', 'custom')])
    fields = ''.join(f'<label for="{key}">{e(key)}</label>'
                     f'<input id="{key}" value="{num(value)}" type="text" inputmode="{mode}" '
                     'aria-describedby="limits problem" autocomplete="off">'
                     for key, value, mode in [('fee', '150', 'decimal'), ('cap', '1000', 'numeric'),
                                              ('extra', '0.30', 'decimal'), ('rate', '0.20', 'decimal')])
    months = ''.join(f'<label for="m{i}">{e("each")} {num(i+1)}'
                     f'<input id="m{i}" type="text" inputmode="numeric" autocomplete="off" '
                     'aria-describedby="month-note limits problem"></label>' for i in range(12))
    attrs = ' '.join(f'data-{key}="{escape(d[key])}"' for key in ['planwin', 'paywin', 'draw', 'none', 'gain', 'loss', 'empty'])
    bills = ''.join(f'<div class="bill"><div>{e(k)}<bdi id="{k}" dir="ltr"></bdi></div>'
                    f'<meter max="1000" min="0" value="0" aria-label="{e(k)}" aria-hidden="true" id="{k}-bar"></meter></div>'
                    for k in ('metered', 'subscription'))
    metrics = ''.join(f'<div><dt>{e(k)}</dt><dd><bdi dir="ltr" id="{k}"></bdi></dd></div>'
                      for k in ['requests', 'over', 'lost', 'charge', 'premium'])
    rules = ''
    for key in ('old', 'new'):
        rules += f"""<div class="rule">
<h3>{e(key)}</h3>
<p>{e("maxExtra")}<strong><bdi id="{key}-limit" dir="ltr"></bdi><span id="{key}-never"></span></strong></p>
<p>{e("annualFee")} <bdi id="{key}-bill" dir="ltr"></bdi></p>
<p class="effect"><span id="{key}-effect"></span> <bdi id="{key}-amount" dir="ltr"></bdi></p>
</div>"""
    rollover = f"""<section class="extra" id="carry">
<h2>{e("heading")}</h2>
<div class="quote"><label for="addon">{e('feeAddon')}</label>
<input id="addon" type="text" inputmode="decimal" autocomplete="off" value="{num(0)}" aria-describedby="carry-hint limits carry-problem"></div>
<p class="note" id="carry-hint">{e("explainAddon")}</p>
<div aria-live="polite" aria-atomic="true">
<p id="carry-problem" hidden>{e("carryError")}</p>
<div id="carry-result"><p class="baseline">{e('best')} <bdi id="baseline" dir="ltr"></bdi></p>
<div class="choices">{rules}</div><p class="note">{e('carryNote')}</p></div>
</div>
<a href="#inputs">{e('toinputs')}</a> · <a href="#rollover">{e('carryLink')}</a>
</section>"""
    rollrows = ''
    for label, old_limit, new_limit in limits:
        amounts = ''.join(f'<td><bdi dir="ltr">{num(v) if v else "—"}</bdi></td>'
                          for v in (old_limit, new_limit))
        rollrows += f'<tr><th scope="row">{e(label)}</th>{amounts}</tr>\n'
    rollhead = ''.join(f'<th scope="col">{e(k)}</th>' for k in ('colPattern', 'colOld', 'colNew'))
    worked = f"""<section id="rollover"><h2 id="carry-title">{e("question")}</h2>
<p>{e("answer")}</p><p>{e("reason")}</p>
<p>{e("rule")}</p>
<table class="rolltable" data-markdown-table aria-labelledby="carry-title">
<thead><tr>{rollhead}</tr></thead><tbody>{rollrows}</tbody></table>
<p>{e("derive")}</p>
<p>{e("fileKey")}</p>
<p>{e("citeCarry")} <a href="{SITE+ROUTE+LIMITS}">{e('allFees')}</a> · <a href="{carry_guide}">{e('carryGuide')}</a></p>
<p><a href="{CARRY_ZIP}">{e('carryData')}</a></p>
</section>"""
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
</div><a class="jump" href="#inputs">{e('toinputs')}</a></section>{rollover}</div>"""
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
{worked}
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


def order_limits(source):
    """Price a monthly add-on against the cheaper option without rollover."""
    require(sha256(source).hexdigest() == ORDERS_SHA, 'Verify the rollover data release')
    cases = list(csv.DictReader(io.StringIO(source.decode('utf-8'))))
    require(len(cases) == len({row['order'] for row in cases}) == 924, 'Count month orders')
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['order', 'reset_usd', 'metered_usd', 'lower_without_rollover_usd',
                     'expiring_first_annual_usd', 'fresh_first_annual_usd',
                     'max_monthly_addon_expiring_first_usd', 'max_monthly_addon_fresh_first_usd'])
    compare = {}
    for case in cases:
        order = case['order']
        require(len(order) == 12 and order.count('L') == order.count('H') == 6, 'Month order')
        require(case['reset_usd'] == '2700.00' and case['metered_usd'] == '2400.00' and
                case['annual_requests'] == '12000', 'Check the two baseline quotes')
        budget = min(270000, 240000)
        annual, limits = [], []
        for priority in ('expiring', 'fresh'):
            price = 180000 + int(case[priority+'_first_excess']) * 30
            require(case[priority+'_first_usd'] == f'{price//100}.00' and price % 100 == 0,
                    'Check the study bill')
            annual.append(case[priority+'_first_usd'])
            cents = (budget-price)//12
            limits.append('' if cents < 0 else f'{cents//100}.{cents%100:02d}')
        compare[order] = limits
        writer.writerow([order, case['reset_usd'], case['metered_usd'], '2400.00', *annual, *limits])
    examples = [('busy', 'LH'*6), ('low', 'L'*6+'H'*6), ('high', 'H'*6+'L'*6), ('pairs', 'LLHH'*3)]
    return [(label, *compare[key]) for label, key in examples], out.getvalue().encode()


def outputs(root):
    config = json.loads((root / 'locales/api-subscription.json').read_text(encoding='utf-8'))
    series, table = fee_table((root / 'scripts/fixtures/monthly-usage.csv').read_bytes())
    js = (root / ROUTE / 'bill.js').read_text(encoding='utf-8')
    limits, charges = order_limits((root / 'scripts/fixtures/api-rollover-orders.csv').read_bytes())
    out = {ROUTE + TABLE: table, ROUTE + LIMITS: charges}
    for lang, prefix in LANG.items():
        out[prefix + ROUTE + 'index.html'] = render(root, config, lang, series, limits, js).encode()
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
    print('Checked seven subscription limits, 924 rollover orders and three calculator pages.')
