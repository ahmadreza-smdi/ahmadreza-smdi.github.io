"""Reproduce the 2026 Eurostat comparison. Python 3.10+ and standard library."""
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import io
import json
from pathlib import Path

SOURCE = 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits?format=JSON&lang=EN'
DIGEST = 'b810a06c864778a21249cf210d272bfe42393ce919aca86f4a527ca768441ed9'
QUERY = '&freq=A&nace_r2_1=C10-T951_X_L&sizeclas=GE10&time=2026&geo='
EU = 'EU27_2020'
MEMBERS = 'AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split()
TECH = 'TM PVSG NLG ASR RPA ML IR AR GE2 GE3'.split()
UNITS = ('PC_ENT', 'PC_ENT_AI_TANY')
TABLE = 'technology-use.csv'


def require(valid, msg):
    if not valid:
        raise ValueError(msg)


def extract(raw):
    require(sha256(raw).hexdigest() == DIGEST, 'Review any new source edition')
    data = json.loads(raw, parse_float=Decimal)
    keys = ['freq', 'sizeclas', 'nace_r2_1', 'ai_tech', 'unit', 'geo', 'time']
    require(data['id'] == keys, 'Check dimension order')
    result = {}
    for g in [EU, *MEMBERS]:
        for code in TECH:
            pair = []
            for unit in UNITS:
                coord = ['A', 'GE10', 'C10-T951_X_L', code, unit, g, '2026']
                index = 0
                for dim, width, value in zip(keys, data['size'], coord, strict=True):
                    index = index * width + data['dimension'][dim]['category']['index'][value]
                n = data['value'].get(str(index))
                require(n is not None and not data['status'].get(str(index)), 'Review missing or flagged cell')
                require(0 <= n <= 100 and n * 10 == int(n * 10), 'Check unit and precision')
                pair.append(int(n * 10))
            result[g, code] = tuple(pair)
    return result


def compare(values):
    """Compare reported tenths of a percentage point. Exclude the EU aggregate from all counts."""
    require(set(values) == {(g, t) for g in [EU, *MEMBERS] for t in TECH}, 'Expected 280 pairs')
    for (g, code), (all_firms, users) in values.items():
        require(all(type(v) is int for v in (all_firms, users)) and 0 <= all_firms <= users <= 1000,
                'Check percentages')
        if code == 'GE3':
            require(all(x <= y for x, y in zip(values[g, code], values[g, 'GE2'])), 'Check nesting')
    crossings = {code: [g for g in MEMBERS if values[g, code][0] < 500 < values[g, code][1]]
                 for code in TECH}
    counts = Counter()
    for a, b in combinations(MEMBERS, 2):
        x, y = values[a, 'GE3']
        u, v = values[b, 'GE3']
        if x == u or y == v:
            counts['tied'] += 1
        elif (x > u) != (y > v):
            counts['reversed'] += 1
            if min(abs(x-u), abs(y-v)) > 10:
                counts['clear'] += 1
        else:
            counts['same'] += 1
    return crossings, counts


def table(values):
    compare(values)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['year', 'geo', 'sizeclas', 'ai_tech', 'all_firms_pct', 'ai_users_pct',
                     'below_to_above_half', 'source'])
    for g in [EU, *MEMBERS]:
        for code in TECH:
            a, b = values[g, code]
            writer.writerow([2026, g, 'GE10', code, f'{a//10}.{a%10}', f'{b//10}.{b%10}',
                             int(a < 500 < b), SOURCE + QUERY + g + '&ai_tech=' + code])
    return out.getvalue().encode()


def country_pairs(values):
    """Every unordered pair of EU countries, using the published GE3 estimates."""
    compare(values)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['geo_a', 'geo_b', 'all_a_pct', 'users_a_pct', 'all_b_pct', 'users_b_pct',
                     'order', 'both_gaps_over_1pp'])
    for a, b in combinations(MEMBERS, 2):
        x, y = values[a, 'GE3']
        u, v = values[b, 'GE3']
        sign = (x-u)*(y-v)
        outcome = 'tie' if sign == 0 else 'reversed' if sign < 0 else 'same'
        writer.writerow([a, b, *(f'{t//10}.{t%10}' for t in (x, y, u, v)), outcome,
                         int(abs(x-u) > 10 and abs(y-v) > 10)])
    return out.getvalue().encode()


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    records = extract((root / 'isoc_e_aits.json').read_bytes())
    require(table(records) == (root / TABLE).read_bytes(), 'The supplied CSV differs')
    require(country_pairs(records) == (root / 'country-pairs.csv').read_bytes(), 'Check pair table')
    groups, outcomes = compare(records)
    print('Countries below half of all firms and above half of AI users for GE3', groups['GE3'])
    print('Country pair comparisons (clear is a subset of reversed)', dict(outcomes))
