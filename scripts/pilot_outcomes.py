"""Enumerate the two missing grades in the six-order bakery example."""
from collections import Counter
import csv
from io import StringIO
from itertools import product
from zipfile import ZipFile

ROUTE = 'studies/ai-vendor-scorecard/'
FILE = 'pilot-outcomes.csv'
TAG = 'pilot-evidence-v1.0.0'
PROJECT = 'https://github.com/ahmadreza-smdi/ai-decision-check/'
CHECKER = PROJECT + 'releases/download/' + TAG + '/Samadi-Pilot-Evidence.html'
GUIDE = PROJECT + 'blob/' + TAG + '/pilot/'
NAMES = {'en': 'README.md', 'fa': 'README.fa.md', 'ar': 'README.ar.md'}


def outcome_table(root):
    """Expand each ordered omission pair into four complete reports.

    All five reported grades pass on each side. The two missing grades
    vary independently even when the suppliers omitted the same order.
    """
    folder = root / ROUTE
    with ZipFile(folder / 'Samadi-Vendor-Template-1.0.zip') as kit:
        plan = list(csv.reader(StringIO(kit.read('plan.tsv').decode('ascii')), delimiter='\t'))
    keys = [k for k, _ in plan]
    if (keys != ['B01', 'B02', 'N01', 'N02', 'D01', 'D02']
            or any(t != ('must' if k in ('B02', 'D02') else 'standard') for k, t in plan)):
        raise ValueError('Review the original six orders and the two mandatory requirements')
    grades = dict(plan)
    pairs = list(csv.DictReader(StringIO((folder / 'case-coverage.csv').read_text(encoding='ascii'))))
    if ([(r['missing_a'], r['missing_b']) for r in pairs] != list(product(keys, repeat=2))
            or any((r['planned'], r['graded_a'], r['graded_b']) != ('6', '5', '5') for r in pairs)):
        raise ValueError('Review the original ordered pairs of omissions')
    body = StringIO()
    writer = csv.writer(body, lineterminator='\n')
    writer.writerow(['missing_a', 'missing_b', 'rule_a', 'rule_b', 'grade_a', 'grade_b',
                     'passes_a', 'passes_b', 'eligible_a', 'eligible_b', 'outcome',
                     'settled_by_a_alone', 'settled_by_b_alone'])
    equal = Counter()
    single = Counter()
    for pair in pairs:
        a, b = pair['missing_a'], pair['missing_b']
        rules = grades[a], grades[b]
        choices = {}
        for case in product(['pass', 'fail'], repeat=2):
            passed = [5 + int(t == 'pass') for t in case]
            eligible = [int(rule == 'standard' or grade == 'pass') for rule, grade in zip(rules, case)]
            left, right = [score if ok else -1 for score, ok in zip(passed, eligible)]
            if left == right:
                outcome = 'neither' if left < 0 else 'tie'
            else:
                outcome = 'A' if left > right else 'B'
            choices[case] = [*passed, *eligible, outcome]
        early = set()
        for case, values in choices.items():
            alone = [int(len({row[-1] for key, row in choices.items() if key[i] == case[i]}) == 1)
                     for i in (0, 1)]
            for i, flag in enumerate(alone):
                if flag:
                    early.add((i, case[i]))
            if case == ('fail', 'fail'):
                equal[values[-1]] += 1
            writer.writerow([a, b, *rules, *case, *values, *alone])
        single[tuple(sorted(early))] += 1
    if equal != {'tie': 16, 'A': 8, 'B': 8, 'neither': 4} or single != {
            (): 20, ((0, 'fail'),): 8, ((1, 'fail'),): 8}:
        raise ValueError('Recheck the comparison and the language editions')
    return body.getvalue(), equal, 36 - single[()]
