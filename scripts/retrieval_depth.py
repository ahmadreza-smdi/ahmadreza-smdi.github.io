"""Reproduce the 15 unfiltered search comparisons from the tagged retrieval kit."""
from collections import defaultdict
import csv
from hashlib import sha256
import io
from itertools import combinations
from pathlib import Path
import sys

DEPTHS = (1, 2, 3, 4, 5, 10)
FILES = {
    'bm25.trec': 'f934ed45c8ea337cba8b2d823bba96663bac93eb0416a57f8daa1a8527cff8cb',
    'test.tsv': 'da5fdf6915199e9d111460fc7d0b9086622a94c9dad24b23f5aa59caa3b033b2',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(folder):
    def read(name):
        blob = (folder / name).read_bytes()
        require(sha256(blob).hexdigest() == FILES[name], 'Check the source version of ' + name)
        return blob.decode('utf-8').splitlines()

    keys = defaultdict(list)
    for r in csv.DictReader(read('test.tsv'), delimiter='\t'):
        q, d = r['query-id'], r['corpus-id']
        require(r['score'] == '1' and d not in keys[q], 'Review the evidence keys')
        keys[q].append(d)
    docs = {d for files in keys.values() for d in files}
    require(len(keys) == 60 and len(docs) == sum(map(len, keys.values())) == 144, 'Check the file list')
    ranks = defaultdict(list)
    for row in read('bm25.trec'):
        q, marker, d, rank, value, label = row.split()
        require(q in keys and d in docs and marker == 'Q0' and label == 'sqlite-bm25', 'Unknown entry')
        require(int(rank) == len(ranks[q]) + 1, 'Check rank order')
        ranks[q].append((-float(value), d))
    require(keys.keys() == ranks.keys() and sum(map(len, ranks.values())) == 1732, 'Check coverage')
    for q, values in ranks.items():
        require(sorted(values) == values and len({d for _, d in values}) == len(values), 'Check order in ' + q)
    return dict(keys), dict(ranks)


def runs(ranks, reverse=False):
    """IDs ascend within a score tie unless the reverse comparison is requested."""
    return {q: [d for _, d in sorted(rows, key=lambda x: (-x[0], x[1]), reverse=True)]
            if reverse else [d for _, d in rows] for q, rows in ranks.items()}


def compare(keys, order, a, b):
    require(0 < a < b and keys and keys.keys() == order.keys(), 'Check depths and query IDs')
    first = last = start = end = extra = sources = improved = 0
    gained = []
    for q, needed in keys.items():
        target = set(needed)
        ranked = order[q]
        require(target and len(needed) == len(target) and len(set(ranked)) == len(ranked),
                'Empty key or duplicate within ' + q)
        left = target.intersection(ranked[:a])
        right = target.intersection(ranked[:b])
        first += bool(left)
        last += bool(right)
        start += left == target
        end += right == target
        extra += len(ranked[a:b])
        sources += len(right - left)
        improved += left != right
        if left != target and right == target:
            gained.append(q)
    return dict(from_k=a, to_k=b, questions=len(keys), hits_before=first, hits_after=last,
                complete_before=start, complete_after=end, new_complete=len(gained),
                extra_shown=extra, extra_sources=sources, extra_other=extra - sources,
                questions_with_new_source=improved, questions_without_new_source=len(keys) - improved,
                completed_ids=' '.join(sorted(gained)))


def outputs(folder):
    keys, ranks = load(folder)
    order = runs(ranks)
    rows = [compare(keys, order, a, b) for a, b in combinations(DEPTHS, 2)]
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return rows, out.getvalue().encode('utf-8')


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    records, table = outputs(root / 'data')
    require((root / 'depth.csv').read_bytes() == table, 'Unexpected comparison table')
    if sys.argv[1:] == ['--csv']:
        sys.stdout.buffer.write(table)
    elif len(sys.argv) == 1:
        print('Reproduced 15 comparisons for 60 questions and 144 documents.')
    else:
        raise SystemExit('Usage: python3 compare.py [--csv]')
