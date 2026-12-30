"""Verify the capacity calculation, translated presets and offline files."""
from itertools import product
from io import BytesIO
import unittest
from zipfile import ZipFile

import build_review_budget as budget


class ReviewBudgetTests(unittest.TestCase):
    def plans(self, cases):
        item = budget.reserve(cases)
        return tuple(item[k] for k in ('all_share', 'grouped', 'separate'))

    def test_partial_sharing(self):
        a = [14, 2, 1, 1, 2]
        b = [14, 2, 3, 2, 2]
        self.assertEqual(self.plans([a, b]), (4, 4, 5))
        self.assertEqual(self.plans([a, [75, *b[1:]]]), (4, 5, 5))
        self.assertEqual(self.plans([a, b, [9, 0, 0, 2, 0]]), (5, 6, 7))

    def test_minimum_capacity(self):
        for v in product(range(3), repeat=6):
            cases = [[2, *v[:2], 0, 0], [1, *v[2:4], 0, 0], [2, *v[4:], 0, 0]]
            shared, grouped, fixed = self.plans(cases)
            # Try every integer allowance up to six and find the smallest feasible one.
            def least(a, b):
                return next(i for i in range(7) if i >= a and i >= b)
            self.assertEqual(shared, least(sum(v[::2]), sum(v[1::2])))
            self.assertEqual(grouped, least(v[0]+v[4], v[1]+v[5]) + least(v[2], v[3]))
            self.assertEqual(fixed, sum(least(*v[i:i+2]) for i in (0, 2, 4)))

    def test_bad_rows(self):
        for sample in ([], [[0, 1, 1, 1, 1]], [[1, -1, 0, 1, 1]], [[1, 0, 1]],
                       [[1, 0, 0, True, 0]], [[1, 0, 10000, 0, 0]], [[1, 0, 0, 0, 0]]*1001):
            with self.assertRaises(ValueError):
                budget.reserve(sample)

    def test_kit(self):
        files = budget.outputs(budget.ROOT)
        with ZipFile(BytesIO(files[budget.ROUTE+budget.KIT])) as z:
            self.assertEqual(len(z.namelist()), 5)
            self.assertEqual(files[budget.ROUTE+'budgets.csv'], z.read('budgets.csv'))
            for lang in budget.LANG:
                text = z.read('Budget-'+lang+'.html').decode()
                self.assertIn('lang="'+lang+'"', text)
                self.assertIn("default-src 'none'", text)
                self.assertNotIn('@@', text)
                self.assertNotIn('<script src=', text)


if __name__ == '__main__':
    unittest.main()
