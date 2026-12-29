"""Compute four independent AI review windows from Samadi's archived retail counts."""
import csv
from hashlib import sha256
import io
from pathlib import Path

DIGEST = 'e59520cfd602bdc6e814aaa4240ebaf2365671ef77e4be25abf8963d4ddc65bb'
MODELS = {
    'claude-3-7-sonnet-20250219': 'Claude 3.7 Sonnet',
    'gpt-4.1-2025-04-14': 'GPT-4.1',
    'gpt-4.1-mini-2025-04-14': 'GPT-4.1 mini',
    'o4-mini-2025-04-16': 'o4-mini',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def capacity(counts, seconds=60, minutes=180, rate=30):
    """Use integer seconds. Round the cost of active work once to the nearest hundredth."""
    require(isinstance(counts, (tuple, list)) and len(counts) == 4, 'Enter four counts')
    for value, lo, hi in [(n, 0, 9999) for n in counts] + [
            (seconds, 1, 3600), (minutes, 0, 1440), (rate, 0, 10000)]:
        require(type(value) is int and lo <= value <= hi, 'Check integer and range')
    differences = [n * seconds - 60 * minutes for n in counts]
    total = sum(counts) * seconds
    extra = sum(max(0, v) for v in differences)
    spare = sum(max(0, -v) for v in differences)
    return dict(total=total, extra=extra, spare=spare, over=sum(v > 0 for v in differences),
                peak=max(counts) * seconds, balance=spare - extra,
                cost=(total * rate * 100 + 1800) // 3600)


def analyse(path):
    body = path.read_bytes()
    require(sha256(body).hexdigest() == DIGEST, 'Check the tagged approval workload release')
    rows = list(csv.DictReader(io.StringIO(body.decode('ascii'))))
    data = {(r['agent'], r['trial']): r for r in rows if r['result'] == 'all'}
    require(len(rows) == 60 and len(data) == 20, 'Check the archive groups')
    series = {}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['agent', 'trial', 'simulated_runs', 'change_requests', 'seconds_per_check',
                     'capacity_minutes', 'extra_minutes', 'unused_minutes'])
    for agent, name in MODELS.items():
        counts = []
        for t in range(1, 5):
            row = data[agent, str(t)]
            requests = int(row['requests'])
            require(int(row['runs']) == 114 and requests >= int(row['active']), 'Check trial size')
            counts.append(requests)
            writer.writerow([agent, t, 114, requests, 60, 180, max(requests-180, 0), max(180-requests, 0)])
        require(sum(counts) == int(data[agent, 'all']['requests']), 'Check request total')
        series[name] = counts
    require(sum(map(sum, series.values())) == 2757, 'Check all simulated requests')
    return series, out.getvalue().encode('ascii')


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    sample = here / 'summary.csv'
    models, _ = analyse(sample if sample.is_file() else here / 'fixtures/order-review-summary.csv')
    for model, runs in models.items():
        print(model, runs, capacity(runs))
