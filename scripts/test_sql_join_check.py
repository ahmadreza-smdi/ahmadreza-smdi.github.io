"""Checks for the SQL totals exercise."""
import csv
import io
import unittest

import build_sql_join_check as exercise


class Check(unittest.TestCase):
    def setUp(self):
        self.src = [dict(cbsa=k, units=v) for k, v in zip('abcd', (1, 1, 3, 10))]
        self.areas = [dict(cbsa=k, hud_area=i) for i, k in enumerate('abbce')]

    def test_once_per_id_only_when_matched(self):
        self.assertEqual(list(exercise.swaps(self.src, self.areas)),
                         [('a', 1, 1, 2, 1, 2), ('b', 1, 2, 2, 1, 2), ('c', 3, 1, 2, 2, 2)])

    def test_bad_keys(self):
        for a, b in [(self.src * 2, self.areas), (self.src, self.areas * 2), (self.src, [])]:
            with self.assertRaises(ValueError):
                list(exercise.swaps(a, b))

    def test_archive(self):
        with self.assertRaises(ValueError):
            exercise.report(b'other')

    def test_release(self):
        results = exercise.outputs(exercise.ROOT)
        for k, v in results.items():
            self.assertEqual((exercise.ROOT / k).read_bytes(), v)
        buf = io.StringIO(results[exercise.ROUTE + exercise.TABLE].decode())
        values = {r['cbsa']: int(r['computable_units']) for r in csv.DictReader(buf)}
        self.assertEqual(values['27860'] - values['49700'], 1)
        self.assertEqual(sum(set(values.values())), 38666920)
        self.assertEqual(len(values), 386)
        self.assertEqual(len(results), 4)


if __name__ == '__main__':
    unittest.main()
