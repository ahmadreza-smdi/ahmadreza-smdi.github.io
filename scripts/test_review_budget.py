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

    def test_capacity_boundary(self):
        # Independent check of every two-row binary case by direct swaps.
        def variants(values):
            yield values
            for i in range(4):
                for j in range(i):
                    row = list(values)
                    row[i], row[j] = row[j], row[i]
                    yield tuple(row)
        for v in product(range(2), repeat=8):
            a, b = v[:4], v[4:]
            trials = [(int(x != a)+int(y != b), max(i+j for i, j in zip(x, y)))
                      for x in variants(a) for y in variants(b)]
            expected = [max(total for used, total in trials if used <= limit)
                        for limit in range(3)]
            self.assertEqual(budget.stress_peaks({'a': a, 'b': b}), expected)
        for cases in ({}, {'a': [0, 0, 0]}, {'a': [1, 2, 3, -1]}, {'a': [True]*4}):
            with self.assertRaises(ValueError):
                budget.stress_peaks(cases)

    def test_stress_links(self):
        output = budget.outputs(budget.ROOT)
        for lang, prefix in budget.LANG.items():
            text = output[prefix+budget.ROUTE+'index.html'].decode()
            section = text.split('<section id="stress"')[1].split('</section>')[0]
            self.assertEqual(section.count('<details>'), 3)
            self.assertIn(budget.stress_url(lang), section)
            self.assertIn('references/by-result/stress.ris', section)
            self.assertIn('T096', section)
            self.assertIn('T020', section)
            self.assertIn("script-src 'none'", text)
            self.assertNotIn('<script src=', text)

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
