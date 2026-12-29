"""Two sales orders, one stock count. Python 3.10+ standard library only."""
import argparse
import csv
from collections import Counter
import io
from pathlib import Path
import sqlite3

LABELS = ('case_id', 'first', 'second')
SIZE = 5


def cases():
    """Each case resets the ledger. The two requests arrive in the order shown."""
    for first in (5, 10, 15):
        for second in (5, 10, 15):
            for free in range(31):
                yield dict(case_id=f'P{first:02d}-{second:02d}-{free:02d}', on_hand=6+free,
                           reserved=6, first_units=first, second_units=second)


def allocate(db, free, first, second):
    """Run ordered conditional reservations. No threads, network or real orders."""
    db.execute('DELETE FROM stock')
    db.execute('INSERT INTO stock VALUES (?)', (free,))
    decisions = []
    for need in (first, second):
        updated = db.execute('UPDATE stock SET units = units - ? WHERE units >= ?', (need, need))
        decisions.append(updated.rowcount)
    remaining, = db.execute('SELECT units FROM stock').fetchone()
    return tuple(decisions), remaining


def ledgers():
    rows = []
    db = sqlite3.connect(':memory:')
    try:
        db.execute('CREATE TABLE stock(units INTEGER NOT NULL CHECK(units >= 0))')
        for c in cases():
            a, b = c['first_units'], c['second_units']
            free = c['on_hand'] - c['reserved']
            sequential, left = allocate(db, free, a, b)
            reverse, _ = allocate(db, free, b, a)
            naive = (int(free >= a), int(free >= b))
            deficit = max(0, naive[0]*a + naive[1]*b - free)
            rows.append(dict(**c, free=free, first=sequential[0], second=sequential[1],
                             remaining=left, snapshot_first=naive[0], snapshot_second=naive[1],
                             snapshot_shortfall=deficit, reversed_first=reverse[1],
                             reversed_second=reverse[0]))
    finally:
        db.close()
    return rows


def encode(data):
    out = io.StringIO()
    writer = csv.DictWriter(out, list(data[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    return out.getvalue().encode()


def files():
    ledger = ledgers()
    requests = list(cases())
    outputs = {'orders.csv': requests, 'ledger.csv': ledger}
    for key in ('snapshot', 'ordered', 'reversed', 'blank'):
        prefix = '' if key == 'ordered' else key+'_'
        outputs[key+'.csv'] = [dict(case_id=r['case_id'],
                                   first=r.get(prefix+'first', ''), second=r.get(prefix+'second', ''))
                               for r in ledger]
    return {k: encode(v) for k, v in outputs.items()}


def grade(blob):
    """Counts at pair level. A stock shortfall and a priority error are different."""
    reader = csv.reader(io.StringIO(blob.decode('utf-8-sig')), strict=True)
    if next(reader, None) != list(LABELS):
        raise ValueError('Expected case_id,first,second')
    truth = {r['case_id']: r for r in ledgers()}
    seen = set()
    counts = Counter(dict(pairs=0, matched=0, short=0, other_mismatch=0))
    details = []
    for line, row in enumerate(reader, 2):
        if len(row) != 3:
            raise ValueError('Expected three columns on row '+str(line))
        name, a, b = row
        if name not in truth or name in seen:
            raise ValueError('Unknown or repeated case ID on row '+str(line))
        if a not in ('0', '1') or b not in ('0', '1'):
            raise ValueError('Use 0 or 1 for both decisions on row '+str(line))
        seen.add(name)
        r = truth[name]
        gap = int(a)*r['first_units'] + int(b)*r['second_units'] - r['free']
        ok = (int(a), int(b)) == (r['first'], r['second'])
        counts['pairs'] += 1
        status = 'short' if gap > 0 else 'matched' if ok else 'other_mismatch'
        counts[status] += 1
        if not ok:
            details.append(dict(case_id=name, status=status, shortage=max(0, gap),
                                first_expected=r['first'], second_expected=r['second']))
    if len(seen) != len(truth):
        raise ValueError(f'Incomplete file. Received {len(seen)} of {len(truth)} unique case IDs')
    return dict(counts), details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('answers', nargs='?', type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    try:
        for name, blob in files().items():
            if (base / name).read_bytes() != blob:
                raise ValueError('Recheck '+name+'. Keep originals and use a copy of blank.csv.')
        for name in ['snapshot.csv', 'ordered.csv', 'reversed.csv']:
            print(name, grade((base / name).read_bytes())[0])
        if args.answers:
            counts, details = grade(args.answers.read_bytes())
            print('Your file', counts)
            for detail in details:
                print(detail)
    except (OSError, ValueError, csv.Error) as e:
        parser.error(str(e))


if __name__ == '__main__':
    main()
