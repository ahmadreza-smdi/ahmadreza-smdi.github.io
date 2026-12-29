"""Check the cost comparison with independent enumeration and exact fractions."""
from fractions import Fraction
from hashlib import sha256
import csv
from io import BytesIO, StringIO
from itertools import product
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import build_duplicate_charges as site
import duplicate_charges as calc


class CheckCosts(unittest.TestCase):
    def test_partial_checks(self):
        data = site.ROOT / 'scripts/duplicate-charges/data'
        results, table = calc.outputs(data)
        self.assertEqual(sha256(table).hexdigest(), 'e30f2b02b5d9bf105f865b46abf667ea2b193166445ce9b98819fb57b2f783be')
        charges = {'Q1-first': 180, 'Q2-first': 77, 'Q2-retry': 103, 'Q3-first': 90, 'Q4-first': 90}
        ways = 0
        for row in csv.DictReader(StringIO(table.decode())):
            left = [v for k, v in charges.items() if k not in row['confirmed_ids'].split()]
            possible = [1500 + sum(i * j for i, j in zip(flags, left))
                        for flags in product((0, 1), repeat=len(left))]
            ways += len(possible)
            self.assertEqual(Fraction(row['A_low_usd']) * 1000, min(possible))
            self.assertEqual(Fraction(row['A_high_usd']) * 1000, max(possible))
            answer = 'A' if max(possible) < 1860 else 'A or tie' if max(possible) == 1860 else 'unsettled'
            self.assertEqual(row['cheaper'], answer)
        self.assertEqual(ways, 243)
        self.assertEqual([results[k] for k in ('clear', 'equal', 'open')], [6, 2, 2])

    def test_ranges(self):
        for m, n in product([1, 2, 5], repeat=2):
            for x, y, a, b in product(range(4), repeat=4):
                first = calc.prices(x + y, 0, y, m)
                second = calc.prices(a + b, 0, b, n)
                tests = {Fraction(i, m) - Fraction(j, n) for i in [x, x+y] for j in [a, a+b]}
                if tests == {0}:
                    expected = 'tie'
                elif max(tests) <= 0:
                    expected = 'A or tie' if 0 in tests else 'A'
                elif min(tests) >= 0:
                    expected = 'B or tie' if 0 in tests else 'B'
                else:
                    expected = 'unsettled'
                self.assertEqual(calc.outcome(first, second), expected)

    def test_invalid(self):
        for v in [(5, 2, 4, 1), (10, 0, 0, 0), (12, -1, 0, 3), (3.4, 0, 0, 1), (True, 0, 0, 1)]:
            with self.assertRaises(ValueError):
                calc.prices(*v)

    def test_input_change(self):
        with tempfile.TemporaryDirectory() as path:
            (Path(path) / 'A-ledger.csv').write_bytes(b'changed source')
            with self.assertRaisesRegex(ValueError, 'original bytes'):
                calc.outputs(Path(path))

    def test_public_download(self):
        result = site.outputs(site.ROOT)
        with ZipFile(BytesIO(result[site.ROUTE + site.KIT])) as z:
            self.assertEqual(z.read('checks.csv'), result[site.ROUTE + site.TABLE])
            self.assertEqual(len(z.namelist()), 8)
            self.assertIn(b'default-src', z.read('Compare.html'))
        for p in site.LANG.values():
            self.assertIn(site.ROUTE + site.KIT, result[p + site.ROUTE + 'index.html'].decode())


if __name__ == '__main__':
    unittest.main()
