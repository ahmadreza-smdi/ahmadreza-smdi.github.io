"""Recompute the two EU business AI comparisons. Python 3.10+ and standard library."""
import csv
import io
from hashlib import sha256
import json
from pathlib import Path
from decimal import Decimal

SOURCE = 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits?format=JSON&lang=EN'
DIGEST = 'b810a06c864778a21249cf210d272bfe42393ce919aca86f4a527ca768441ed9'
EU = 'EU27_2020'
GEOS = [EU] + 'AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split()
SIZES = ('10-49', '50-249', 'GE250')
LABELS = ('small', 'medium', 'large')
YEARS = (2024, 2025, 2026)
TABLE = 'ai-by-size.csv'


def require(valid, msg):
    if not valid:
        raise ValueError(msg)


def extract(raw):
    require(sha256(raw).hexdigest() == DIGEST, 'Review any change in source before updating')
    data = json.loads(raw, parse_float=Decimal)
    keys = ['freq', 'sizeclas', 'nace_r2_1', 'ai_tech', 'unit', 'geo', 'time']
    require(data['id'] == keys, 'Check dimension order')
    result = {}
    for geo in GEOS:
        for i, size in enumerate(SIZES):
            for year in YEARS:
                coord = ['A', size, 'C10-T951_X_L', 'ANY', 'PC_ENT', geo, str(year)]
                index = 0
                for dim, width, value in zip(keys, data['size'], coord, strict=True):
                    index = index * width + data['dimension'][dim]['category']['index'][value]
                number = data['value'].get(str(index))
                status = data['status'].get(str(index), '')
                if number is not None:
                    require(0 <= number <= 100 and number * 10 == int(number * 10), 'Check precision or unit')
                    number = int(number * 10)
                result[geo, i, year] = (number, status)
    return result


def compare(cells):
    """Changes and margins use integer tenths of a percentage point."""
    keys = {(g, i, y) for g in GEOS for i in range(3) for y in YEARS}
    require(set(cells) == keys, 'Expected exactly 252 cells')
    flags = {k: v[1] for k, v in cells.items() if v[1]}
    require(flags == {('NL', 0, 2025): 'b', ('PT', 1, 2026): 'u'}, 'Recheck flags')
    require([k for k, v in cells.items() if v[0] is None] == [('PT', 1, 2026)], 'Recheck missing data')
    out = []
    for geo in GEOS:
        reason = {EU: 'aggregate', 'NL': 'series_break', 'PT': 'missing_rate'}.get(geo, 'included')
        row = dict(geo=geo, panel=reason)
        for i, label in enumerate(LABELS):
            for year in YEARS:
                value, flag = cells[geo, i, year]
                require(value is None or type(value) is int and 0 <= value <= 1000, 'Invalid rate')
                row[f'{label}_{year}_pct'] = value
                row[f'{label}_{year}_flag'] = flag
        for year in YEARS[1:]:
            changes = []
            for i, label in enumerate(LABELS):
                (a, fa), (b, fb) = cells[geo, i, year-1], cells[geo, i, year]
                delta = None if fa or fb else b - a
                row[f'{label}_gain_{year}_pp'] = delta
                changes.append(delta)
            winner, margin = '', None
            if reason in ('included', 'aggregate'):
                best, second, _ = sorted(changes, reverse=True)
                margin = best - second
                winner = LABELS[changes.index(best)] if margin else 'tie'
            row[f'largest_gain_{year}'] = winner
            row[f'lead_{year}_pp'] = margin
        out.append(row)
    return out


def csv_bytes(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f'{v / 10:.1f}' if type(v) is int else v for k, v in row.items()})
    return buf.getvalue().encode()


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent
    records = compare(extract((folder / 'isoc_e_aits.json').read_bytes()))
    require(csv_bytes(records) == (folder / TABLE).read_bytes(), 'Table mismatch')
    panel = [r for r in records if r['panel'] == 'included']
    for year in YEARS[1:]:
        print(year - 1, 'to', year, 'in', len(panel), 'countries')
        for floor in (0, 2, 10):
            leads = [r for r in panel if r[f'lead_{year}_pp'] > floor]
            print('Lead over', floor/10, 'points',
                  {size: sum(r[f'largest_gain_{year}'] == size for r in leads) for size in LABELS},
                  'other', len(panel) - len(leads))
    print('All rates, source flags, changes and leads match', TABLE)
