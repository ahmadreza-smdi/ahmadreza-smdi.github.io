"""Reproduce the two rates using only the tagged order-change records."""
import csv
import hashlib
import io
import re
from pathlib import Path

SHA = '71436512d5c262cb007c9133daf1dd1e4405814172499045d4d86effdeed76e1'
KINDS = ('all', 'exchange', 'items', 'return', 'cancel', 'address', 'payment')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def percent(n, d):
    require(0 <= n <= d and d > 0, 'Invalid ratio')
    tenth = (2000*n + d) // (2*d)
    return f'{tenth//10}.{tenth%10}'


def analyse(path):
    body = path.read_bytes()
    require(hashlib.sha256(body).hexdigest() == SHA, 'Expected runs.csv from tool-errors-v1.0.0')
    source = csv.DictReader(io.StringIO(body.decode()))
    require(source.fieldnames == ['agent', 'trial', 'case', 'pass', 'events'], 'Unexpected columns')
    seen = set()
    counts = {k: [0]*5 for k in KINDS}
    for row in source:
        key = row['agent'], row['trial'], row['case']
        require(key not in seen and row['pass'] in ('0', '1'), 'Invalid run')
        seen.add(key)
        events = []
        if row['events']:
            for call in row['events'].split('|'):
                match = re.fullmatch(r'(\d+):(\d+):\d+\.([a-z]+):\d+:([01])', call)
                require(match and int(match[1]) < int(match[2]) and match[3] in KINDS[1:],
                        'Expected a paired order change')
                events.append((match[3], int(match[4])))
        for kind in KINDS:
            flags = [value for action, value in events if kind in ('all', action)]
            if flags:
                tally = counts[kind]
                tally[0] += len(flags)
                tally[1] += sum(flags)
                tally[2] += 1
                tally[3] += int(any(flags))
                tally[4] += int(any(flags) and row['pass'] == '1')
    require(len(seen) == 1824 and counts['all'] == [2757, 280, 1607, 236, 131], 'Review the source')
    table = io.StringIO()
    out = csv.writer(table, lineterminator='\n')
    out.writerow(['action', 'calls', 'error_replies', 'runs_with_calls', 'runs_with_error',
                  'passing_runs_with_error', 'calls_flagged_pct', 'runs_flagged_pct'])
    for k, (calls, errors, runs, flagged, passed) in counts.items():
        out.writerow([k, calls, errors, runs, flagged, passed, percent(errors, calls), percent(flagged, runs)])
    return counts, table.getvalue().encode()


if __name__ == '__main__':
    print(analyse(Path(__file__).with_name('runs.csv'))[1].decode(), end='')
