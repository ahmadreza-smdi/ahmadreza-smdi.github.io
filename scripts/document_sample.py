"""Reproduce Ahmadreza Samadi's comparison from the published English cases.

Run python3 compare.py to check the bundled results. Use --csv for the full
comparison on standard output. No downloads, model calls or local changes.
"""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

FILES = {
    'packs.jsonl': '7a8abe03dfe66c2e7bf823adfb7ca8abdf66de8741db5a265267cfe265d76c55',
    'answers.jsonl': '83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af',
    'replies.jsonl': '9f33d78e3f66272a2ce32709b3c3adce4c4ed5f8112ea3efb4f35b152a6e1ab4',
    'cases.csv': '793071a4b7ef4765ea975c6fa498412fd244210ee61a278f9713a8160e395e12',
}
MODES = ('ordinary', 'sentence', 'steps')
MODELS = ('gpt-6-luna', 'gpt-6.2-sol', 'gpt-6.3-astra')
GROUPS = ('two', 'three_or_four', 'all')
CONFLICT = ('WARN', 'MENTION', 'SILENT', 'OTHER')
CONTROL = ('OK', 'ALARM', 'OTHER')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def keyed(items, key):
    result = {}
    for item in items:
        ident = item[key]
        require(ident not in result, 'Repeated case ' + ident)
        result[ident] = item
    return result


def compare(files):
    for name, digest in FILES.items():
        require(sha256(files[name]).hexdigest() == digest, 'Check published version of ' + name)
    questions = keyed(map(json.loads, files['packs.jsonl'].splitlines()), 'id')
    answers = keyed(map(json.loads, files['answers.jsonl'].splitlines()), 'id')
    scope = keyed(csv.DictReader(io.StringIO(files['cases.csv'].decode())), 'case')
    require(len(questions) == 60 and questions.keys() == answers.keys() == scope.keys(), 'Case IDs differ')
    bank = {}
    for key in sorted(questions):
        a, s = answers[key], scope[key]
        docs = {p['document'] for p in a['proof']}
        prompt = questions[key]['prompt']
        parts = prompt.split('\n\n')
        require(s['question'] == parts[-1] and s['kind'] == a['truth']
                and a['family'] == s['family'], 'Different key for ' + key)
        require({part.splitlines()[0] for part in parts[1:-1]} == docs
                and len(docs) == int(s['cited_documents']) == len(parts)-2
                and len(a['proof']) == int(s['proof_lines'])
                and int(s['complete_at_two']) == (len(docs) == 2), 'Check records for ' + key)
        bank[key] = dict(prompt=prompt, truth=a['truth'], difficulty=a['difficulty'],
                         records=len(docs), answer=a['answer'], why=a['why'], replies={})
    for row in map(json.loads, files['replies.jsonl'].splitlines()):
        if row['repeat'] != 1:
            continue
        case = bank[row['id']]
        model = row['model']
        require(model in MODELS and row['mode'] in range(3), 'Check model and request')
        mode = MODES[row['mode']]
        require(row['code'] in (CONFLICT if case['truth'] == 'conflict' else CONTROL)
                and sha256(row['reply'].encode()).hexdigest() == row['sha256'], 'Check reply')
        dest = case['replies'].setdefault(mode, {})
        require(model not in dest, 'Duplicate first reply')
        dest[model] = dict(code=row['code'], text=row['reply'])
    require(all(set(case['replies']) == set(MODES)
                and all(set(t) == set(MODELS) for t in case['replies'].values())
                for case in bank.values()), 'Missing first reply')
    return bank


def summary(bank):
    rows = []
    for mode in MODES:
        for size in GROUPS:
            cases = [v for v in bank.values() if size == 'all' or (v['records'] == 2) == (size == 'two')]
            for model in (*MODELS, 'all'):
                for group, categories in [('conflict', CONFLICT), ('control', CONTROL)]:
                    chosen = [c for c in cases if (c['truth'] == 'conflict') == (group == 'conflict')]
                    counts = Counter(reply['code'] for c in chosen
                                     for m, reply in c['replies'][mode].items() if model in (m, 'all'))
                    row = dict(request=mode, documents=size, model=model, kind=group,
                               cases=len(chosen), replies=sum(counts.values()))
                    for code in ('WARN', 'MENTION', 'SILENT', 'OTHER', 'OK', 'ALARM'):
                        row[code] = counts[code] if code in categories else ''
                    rows.append(row)
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8'), rows


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent
    data = compare({n: (folder / 'data' / n).read_bytes() for n in FILES})
    raw, results = summary(data)
    if sys.argv[1:] == ['--csv']:
        sys.stdout.buffer.write(raw)
    elif not sys.argv[1:]:
        require(raw == (folder / 'comparison.csv').read_bytes(), 'The comparison table differs')
        print('Matched 60 public cases and 540 first replies. Each reply used the full set of documents.')
        for r in results:
            if r['model'] == 'all' and r['kind'] == 'conflict':
                print(r['request'], r['documents'], 'silent', r['SILENT'], 'clear', r['WARN'], 'of', r['replies'])
    else:
        raise SystemExit('Use python3 compare.py or python3 compare.py --csv')
