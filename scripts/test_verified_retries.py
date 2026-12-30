"""Check partial evidence, the one unknown at the boundary, and the published trial."""
import json
import unittest
from build_retry_handoffs import ROOT, counts, partial_reviews, verified_figures, verified_section


class RetryEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meta = json.loads((ROOT / 'locales/retry-handoffs.json').read_text(encoding='utf8'))
        cls.bills = counts(ROOT, cls.meta)
        cls.states = partial_reviews(cls.bills)

    def test_bounds(self):
        self.assertEqual(len(self.states), 66)
        for state in self.states:
            high, low = state['verified_plans'], state['verified_photos']
            self.assertEqual(state['min_saved_usd'], 12*high-35)
            self.assertEqual(state['max_saved_usd'], 85-12*low)
            self.assertEqual(state['unverified'], 10-low-high)
            expected = 'retry_less' if high >= 3 else 'people_less' if low >= 8 else 'check_more'
            self.assertEqual(state['conclusion'], expected)

    def test_one_left(self):
        uncertain = [s for s in self.states if s['unverified'] == 1 and s['conclusion'] == 'check_more']
        self.assertEqual(uncertain, [dict(verified_plans=2, verified_photos=7, unverified=1,
                                          min_saved_usd=-11, max_saved_usd=1, conclusion='check_more')])
        self.assertEqual(sum(r['conclusion'] == 'check_more' for r in self.states), 24)

    def test_missing_and_duplicate(self):
        for rows in [self.bills[:-1], self.bills[1:]+[self.bills[1]]]:
            with self.assertRaises(ValueError):
                partial_reviews(rows)

    def test_all_machine_readable_cases(self):
        data = json.loads((ROOT / 'studies/ai-retry-cost/verified-retries.json').read_text(encoding='utf8'))
        self.assertEqual(data['cases'], self.states)
        self.assertEqual(set(data['conclusions']), {s['conclusion'] for s in self.states})
        self.assertEqual(data['author'], 'Ahmadreza Samadi')
        self.assertIn('Fictional', data['scenario'])

    def test_keep_separate_log(self):
        figures = verified_figures(ROOT, self.meta, self.bills)
        self.assertEqual((figures['caught'], figures['trials']), (12, 14))
        for lang in ('en', 'fa', 'ar'):
            section = verified_section(lang, self.meta, figures)
            self.assertEqual(section.count('<details>'), 3)
            self.assertEqual(section.count('href='), 5)
            self.assertIn('Artifact Tool', section)
            self.assertIn('id="order"', section)
        with self.assertRaises(ValueError):
            verified_figures(ROOT, dict(self.meta, orderChecks=self.meta['orderChecks'][:-1]), self.bills)


if __name__ == '__main__':
    unittest.main()
