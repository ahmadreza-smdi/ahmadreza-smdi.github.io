"""Reproduce the two score comparisons without estimating a probability."""
from csv import DictReader
from html import escape
from pathlib import Path
import json

from build_sector_briefs import table

PACKAGE = 'assets/resources/Samadi-Score-Changes-1.0.zip'
SEARCH = 'studies/ai-multilingual-search-evaluation/'
VENDOR = 'studies/ai-vendor-scorecard/'
HOST = 'https://a-samadi.com/'


def outcomes(n, before, after):
    """Enumerate feasible counts in a paired binary table with fixed margins."""
    if any(type(x) is not int for x in (n, before, after)) or not (
            n > 0 and 0 <= before <= n and 0 <= after <= n):
        raise ValueError('Check case counts')
    for lost in range(max(0, before - after), min(before, n - after) + 1):
        gained = lost + after - before
        yield (lost, gained, gained + lost, before - lost, n - after - lost)


def examples(root, route):
    if route == VENDOR:
        with (root / route / 'two-checks.csv').open(encoding='utf-8-sig') as f:
            row = next(DictReader(f))
        a, b = [set(row[key].split()) for key in ('errors_A', 'errors_B')]
        n = len(set(row['approvals'].split() + row['rejections'].split()) | (a ^ b))
        n1, n2, loss = n - len(a), n - len(b), len(b - a)
        expected = 12, 9, 9, 2
    elif route == SEARCH:
        with (root / route / 'same-total.csv').open(encoding='utf-8-sig') as f:
            row = next(DictReader(f))
        if row['case'] != 'case-00' or row['lost_id'] != 'q095':
            raise ValueError('Check original key')
        n = 144  # Same questions, three results shown, original answer key.
        n1, n2, loss = (int(row[k]) for k in ('before', 'after', 'losses'))
        expected = 144, 123, 126, 1
    else:
        raise ValueError('Unknown study')
    if (n, n1, n2, loss) != expected:
        raise ValueError('Recheck the comparison')
    return expected, list(outcomes(n, n1, n2))


def section(root, route, lang):
    content = json.loads((root / 'locales/score-changes.json').read_text(encoding='utf-8'))
    d = content[lang]
    case = d['vendor' if route == VENDOR else 'search']
    (_, _, _, actual), cases = examples(root, route)
    digits = str.maketrans('0123456789', d['digits'])
    rows = [[label] + [str(v).translate(digits) for v in state[:3]]
            for label, state in zip(d['labels'], [cases[0], cases[actual], cases[-1]])]
    url = HOST + PACKAGE
    csv = HOST + route + ('two-checks.csv' if route == VENDOR else 'same-total.csv')
    return (f'<section class="narrow" id="score-changes"><h2>{escape(case[0])}</h2>\n'
            f'<p>{escape(case[1])}</p>\n' + table(case[2], d['columns'], rows) +
            f'\n<p>{escape(case[3])}</p>\n<p>{escape(case[4])}</p>\n'
            f'<p><a href="{csv}">{escape(d["data"])}</a> · '
            f'<a href="{url}" download>{escape(d["download"])}</a></p></section>')
