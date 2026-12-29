"""Reproduce the 32 partial checks of the fictional AI quote report. Python 3.10+."""
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import io
from itertools import combinations
from pathlib import Path
import sys

FILES = {
    'A-ledger.csv': 'd07f2109c7cbebf7c52dcfd332618e9350d983f8bde2dd68d1a4551474d32233',
    'B-ledger.csv': 'a0f0fd615a0b925a37b458638fb114d0bf319c3aa9c75627034caf1355c1e5de',
    'scenarios.csv': '7e71449e9a6b6f074e8e58447548ce65a7818342c0218a263ccabdbc6d302767',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def prices(reported, confirmed, pending, accepted):
    """Integer millionths in, exact numerator endpoints and denominator out."""
    require(all(type(x) is int and x >= 0 for x in (reported, confirmed, pending, accepted)),
            'Use nonnegative integers')
    require(confirmed + pending <= reported, 'Checks exceed the reported total')
    require(accepted > 0, 'Cost per accepted task is undefined')
    return reported - confirmed - pending, reported - confirmed, accepted


def outcome(a, b):
    low_a, high_a, n_a = a
    low_b, high_b, n_b = b
    left = high_a * n_b - low_b * n_a
    right = high_b * n_a - low_a * n_b
    if left < 0:
        return 'A'
    if right < 0:
        return 'B'
    if left == right == 0:
        return 'tie'
    if left == 0:
        return 'A or tie'
    if right == 0:
        return 'B or tie'
    return 'unsettled'


def micro(s):
    v = Decimal(s) * 1000000
    require(v >= 0 and int(v) == v, 'Costs must be nonnegative and fit six places')
    return int(v)


def cash(x):
    return format(Decimal(x) / 1000000, '.3f')


def outputs(data):
    def load(name):
        raw = (data / name).read_bytes()
        require(sha256(raw).hexdigest() == FILES[name], 'Verify the original bytes of ' + name)
        return list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))

    def key(r):
        return r['result_id'] + '-' + r['attempt_id']

    a, b = [load(p + '-ledger.csv') for p in 'AB']
    require([(key(r), r['outcome']) for r in a] == [(key(r), r['outcome']) for r in b],
            'The plans must have matching attempts and grades')
    n = len({r['result_id'] for r in a if r['outcome'] == 'accepted'})
    charges = {key(r): micro(r['model_cost']) for r in a}
    require(n == 3 and len(charges) == len(a) == 5, 'Check example scope')
    fields = ['model_cost', 'review_cost', 'tool_cost', 'other_cost']
    clean, fixed = [sum(micro(r[k]) for k in fields for r in rows) for rows in (a, b)]
    possible = sum(charges.values())
    gross = clean + possible
    raw = load('scenarios.csv')
    reports = {frozenset(r['counted_again'].split()): micro(r['apparent_A_usd']) for r in raw}
    require(len(reports) == len(raw) == 32, 'Need all 32 distinct reports')
    require(all(micro(r['B_usd']) == fixed for r in raw), 'Plan B must be fixed')
    rows = []
    for count in range(len(charges) + 1):
        for names in combinations(charges, count):
            verified = sum(charges[name] for name in names)
            pending = possible - verified
            low, high, size = prices(gross, verified, pending, n)
            # Unchecked lines might still be valid. Bound the total with the
            # two extreme assignments. In the source all five repeat usage.
            require(reports[frozenset(charges) - set(names)] == high and low == clean,
                    'Cross-check the unchecked lines against the source')
            rows.append(dict(confirmed_count=count, confirmed_ids=' '.join(names),
                             confirmed_usd=cash(verified), unresolved_usd=cash(pending),
                             A_low_usd=cash(low), A_high_usd=cash(high), B_usd=cash(fixed),
                             accepted_each=size, cheaper=outcome((low, high, size), prices(fixed, 0, 0, n))))
    pairs = Counter(r['cheaper'] for r in rows if r['confirmed_count'] == 2)
    require(sum(pairs.values()) == 10 and gross > fixed > clean, 'Check cost order')
    result = dict(accepted=n, reported=gross, fixed=fixed, clean=clean, possible=possible,
                  gap=gross-fixed, charges=charges, pairs=sum(pairs.values()), clear=pairs['A'],
                  equal=pairs['A or tie'], open=pairs['unsettled'], cases=len(rows))
    stream = io.StringIO()
    w = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return result, stream.getvalue().encode('utf-8')


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    sys.stdout.buffer.write(outputs(here / 'data')[1])
