"""Check the batch calculation against fixed totals and all four time budgets."""
import csv
import io
import unittest
from itertools import product

import build_review_capacity as site
from review_capacity import analyse, capacity


class ReviewCapacityTests(unittest.TestCase):
    def test_reference(self):
        actual = capacity([175, 185, 181, 176])
        self.assertEqual(actual, dict(total=43020, extra=360, spare=540, over=2,
                                      peak=11100, balance=180, cost=35850))
        self.assertEqual(capacity([175, 185, 181, 176], minutes=184)['over'], 1)
        self.assertEqual(capacity([175, 185, 181, 176], minutes=185)['over'], 0)

    def test_minute_edges_and_rounding(self):
        self.assertEqual(capacity([1, 0, 0, 0], 59, 1)['extra'], 0)
        self.assertEqual(capacity([1, 0, 0, 0], 61, 1)['extra'], 1)
        self.assertEqual(capacity([1, 0, 0, 0], 18, 0, 1)['cost'], 1)
        self.assertEqual(capacity([0]*4, 1, 0, 0)['over'], 0)
        self.assertEqual(capacity([9999]*4, 3600, 1440, 10000)['cost'], 39996000000)

    def test_partition(self):
        for v in product((0, 2, 4, 8), repeat=4):
            result = capacity(v, 43, 3)
            self.assertEqual(result['extra'] - result['spare'], sum(v)*43 - 720)
            self.assertEqual(result['over'], sum(n >= 5 for n in v))

    def test_input(self):
        for args in [([1]*3,), ([1]*5,), ([10000]*4,), ([False]*4,), ([1.5]*4,),
                     ([0]*4, 0), ([0]*4, 3601), ([0]*4, 2, -1), ([0]*4, 2, 1441),
                     ([0]*4, 1, 0, 10001)]:
            with self.assertRaises(ValueError):
                capacity(*args)

    def test_cases(self):
        series, table = analyse(site.ROOT / 'scripts/fixtures/order-review-summary.csv')
        rows = list(csv.DictReader(io.StringIO(table.decode())))
        self.assertEqual(len(rows), 16)
        self.assertEqual(sum(int(r['simulated_runs']) for r in rows), 1824)
        self.assertEqual(sum(int(r['change_requests']) for r in rows), 2757)
        self.assertEqual([capacity(a)['over'] for a in series.values()], [2, 0, 2, 0])


if __name__ == '__main__':
    unittest.main()
