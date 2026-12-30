"""Build the three chat handoff pages, the reviewed window counts and offline worksheets."""
import argparse
import base64
import csv
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from seo_document import Document, SITE

ROOT = Path(__file__).resolve().parents[1]
LANG = {'en': '', 'fa': 'fa/', 'ar': 'ar/'}
START = 'tools/ai-document-sample/'
ROUTE = 'tools/ai-chat-handoff/'
TABLE = 'decision-windows.csv'
KIT = 'Samadi-Chat-Handoff-1.0.zip'
STUDY = 'studies/ai-instruction-test/'
ARTICLE = 'writing/why-ai-loses-earlier-chat-context.html'
METHOD = 'https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/blob/main/scripts/build_chat_handoff.py'
DIGEST = 'c147fd95d026a222623531afb76877d60c7f85180bc3ec9cb8be9ced65c3f6dd'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def measure(answers):
    """Count visibility of the final directive, never a model's answer."""
    records = []
    for row in answers:
        if row['view'] != 'full':
            continue
        msg, state = row['message'], row['expected']
        require(msg == 'NONE' or re.fullmatch('M[1-8]', msg), 'Unexpected source message')
        require((msg == 'NONE') == (state == 'CHECK'), 'Unresolved task')
        for n in range(1, 9):
            present = msg != 'NONE' and int(msg[1:]) >= 9 - n
            records.append((row['job'], row['history'], n, state, msg, int(present)))
    require(len({r[:3] for r in records}) == len(records) == 64, 'Expected eight distinct histories')
    return sorted(records)


def evidence(root):
    blob = (root / STUDY / 'handoff-test.zip').read_bytes()
    require(sha256(blob).hexdigest() == DIGEST, 'Original test kit changed')
    baseline = None
    with ZipFile(io.BytesIO(blob)) as arc:
        for lang in LANG:
            key = (root / STUDY / ('answers-' + lang + '.csv')).read_bytes()
            require(key == arc.read('Samadi-Handoff-Test/answer-keys/' + lang + '.csv'), 'Key mismatch')
            answers = list(csv.DictReader(io.StringIO(key.decode('utf-8-sig'))))
            lines = arc.read('Samadi-Handoff-Test/prompts/' + lang + '.jsonl').splitlines()
            require(len(answers) == len(lines) == 24, 'Expected 24 prompts')
            for row, line in zip(answers, lines):
                obj = json.loads(line)
                require(row['id'] == obj['id'] and
                        sha256(obj['prompt'].encode()).hexdigest() == row['prompt_sha256'], 'Prompt mismatch')
                if row['view'] == 'full':
                    tags = re.findall(r'^M(\d+) · ', obj['prompt'], flags=re.M)
                    require(tags == list('12345678'), 'Eight messages required')
            records = measure(answers)
            require(baseline is None or baseline == records, 'Language mismatch')
            baseline = records
    counts = [sum(r[-1] for r in baseline if r[2] == n) for n in range(1, 9)]
    require(counts == [0, 2, 2, 3, 5, 6, 7, 7], 'Recheck the window counts')
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['job', 'history', 'last_messages', 'full_answer', 'full_source', 'source_in_window'])
    writer.writerows(baseline)
    return buf.getvalue().encode()


def worksheet(template, d, lang):
    labels = ('label goal state active hold unknown decision basis superseded limits open '
              'go halt ask check ready empty select copied').split()
    payload = json.dumps({k: d[k] for k in labels}, ensure_ascii=False).replace('<', '\\u003c')
    source = template.replace('@@dictionary@@', payload)
    source = source.replace('@@lang@@', lang).replace('@@dir@@', 'ltr' if lang == 'en' else 'rtl')
    source = re.sub(r'@@([a-zA-Z]+)@@', lambda m: escape(d[m[1]]) if m[1] != 'digest' else m[0], source)
    script, = re.findall(r'<script>(.*?)</script>', source, re.S)
    digest = base64.b64encode(sha256(script.encode()).digest()).decode()
    source = source.replace('@@digest@@', digest)
    require('@@' not in source and 'connect-src \'none\'' in source, 'Incomplete template')
    return source.encode()


def bundle(root, config, table):
    template = (root / 'scripts/fixtures/chat-handoff.tmpl').read_text(encoding='utf-8')
    data = io.BytesIO()
    with ZipFile(data, 'w') as archive:
        def add(name, value):
            file = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            file.create_system = 3
            file.external_attr = 0o100644 << 16
            archive.writestr(file, value)
        for lang, prefix in LANG.items():
            d = config['languages'][lang]
            add('handoff-' + lang + '.html', worksheet(template, d, lang))
            lines = [d[k] for k in ('title', 'use', 'old', 'extract', 'next', 'resume',
                                    'problem', 'question', 'solution', 'lesson', 'limit', 'name')]
            lines.append(SITE + prefix + ROUTE)
            add('prompts-' + lang + '.txt', '\n\n'.join(lines) + '\n')
        add(TABLE, table)
    return data.getvalue()


def render(root, config, lang):
    d = config['languages'][lang]
    prefix = LANG[lang]
    here = SITE + prefix
    digits = config['digits'][lang]
    num = lambda n: str(n).translate(str.maketrans('0123456789', digits))
    e = lambda k: escape(d[k], quote=False)
    guide = here + STUDY
    template = (root / prefix / START / 'index.html').read_text(encoding='utf-8')
    pre, _, body = template.partition('<div class="intro">')
    _, mark, tail = body.partition('<!-- follow-subscribe:start -->')
    require(mark and pre.endswith('<div class="wrap">\n'), 'Calculator template')
    pre = pre.replace(START, ROUTE)
    author, = Document(pre).meta('author')
    require(d['name'] == author and 120 <= len(d['desc']) <= 160, 'Calculator title and author')
    require(25 <= len(d['title'] + ' | ' + author) <= 60, 'Check title length')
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
    require(extra.count('<div class="wrap">') == 1, 'Article container')
    extra = extra.replace('<div class="wrap">', '<div class="wrap article-content">')
    tool.update(name=d['title'], description=d['desc'], dateCreated=config['created'],
                dateModified=config['created'], citation=[guide, guide + 'handoff-test.zip', METHOD],
                downloadUrl=SITE + ROUTE + KIT, softwareVersion='1.0')
    graph = json.dumps(meta, indent=2, ensure_ascii=False)
    byline = f'<a href="{here}about.html">{escape(author)}</a> · {e("credit")}'
    return pre + script + graph + end + extra + f"""<div class="intro">
<h1>{e('title')}</h1>
<p>{e("answer")}</p>
<p class="note">{byline}</p>
<p>{e("use")}</p>
</div>
<div class="pair" id="prompts">
<section class="sheet"><h2>{e("old")}</h2><p>{e("extract")}</p></section>
<section class="summary"><h2>{e("next")}</h2><p>{e("resume")}</p></section>
</div>
<div class="explain">
<section id="download"><h2>{e("tool")}</h2>
<p>{e("run")} <a href="{SITE+ROUTE+KIT}">{e("download")}</a></p>
</section>
<section id="example"><h2>{e("problem")}</h2>
<p>{e("question")}</p>
<details><summary><strong>{e("reveal")}</strong></summary><p>{e("solution")}</p></details>
<p>{e("lesson")}</p></section>
<section id="evidence"><h2>{e("finding")}</h2>
<p>{e("result")}</p>
<p>{e("limit")}</p>
<p>{e("method")}</p>
<p><a href="{SITE+ROUTE+TABLE}">{e("data")}</a> · <a href="{guide}">{e("study")}</a> · <a href="{METHOD}">{e("script")}</a></p>
<p><a href="{here+ARTICLE}">{e("history")}</a> · <a href="{here}tools/">{e("tools")}</a></p>
</section>
</div>
</div>
""" + mark + tail


def outputs(root):
    config = json.loads((root / 'locales/chat-handoff.json').read_text(encoding='utf-8'))
    blob = evidence(root)
    result = {ROUTE + TABLE: blob, ROUTE + KIT: bundle(root, config, blob)}
    for lang, prefix in LANG.items():
        page = render(root, config, lang)
        result[prefix + ROUTE + 'index.html'] = page.encode('utf-8')
    return result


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
    print('Checked 64 windows across eight fictional chats and three localized worksheets.')
