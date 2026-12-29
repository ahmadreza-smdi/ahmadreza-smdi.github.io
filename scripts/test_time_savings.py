"""Verify the workload calculation and the three published examples."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import build_time_savings as study


class WorkloadTests(unittest.TestCase):
    def setUp(self):
        self.meta = json.loads((study.ROOT / 'locales/time-savings.json').read_bytes())

    def test_outcomes(self):
        self.assertEqual(study.review_batches(study.ROOT, self.meta),
                         [(95, 106, 16), (136, 159, 0), (152, 190, 0), (104, 139, 8)])

    def test_published(self):
        for lang, prefix in study.LOCALES.items():
            raw = (study.ROOT / prefix / study.ROUTE / 'index.html').read_text(encoding='utf-8')
            section = study.review_example(study.ROOT, self.meta, lang)
            self.assertEqual(raw.count(section), 1)
            self.assertEqual(section.count('<th scope="row">'), 4)
            self.assertEqual(section.count('href='), 3)
            link = study.HOST + prefix + 'tools/ai-review-capacity/#example'
            self.assertIn(f'href="{link}"', section)
            self.assertIn('sierra-research/tau2-bench/tree/', section)
            self.assertIn('approval-workload-v1.0.0', section)

    def test_reject_drift(self):
        path = Path('scripts/fixtures/order-review-summary.csv')
        raw = (study.ROOT / path).read_bytes()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / path
            out.parent.mkdir(parents=True)
            out.write_bytes(raw + b'\n')
            with self.assertRaisesRegex(ValueError, 'workload source'):
                study.review_batches(Path(td), self.meta)
            for original, new, issue in (
                    (b',1,all,', b',2,all,', 'workload groups'),
                    (b',all,all,456,', b',all,all,455,', 'trial sums'),
                    (b',1,pass,', b',1,none,', 'workload groups')):
                changed = raw.replace(original, new, 1)
                self.assertNotEqual(changed, raw)
                out.write_bytes(changed)
                self.meta['review_sha256'] = hashlib.sha256(changed).hexdigest()
                with self.assertRaisesRegex(ValueError, issue):
                    study.review_batches(Path(td), self.meta)


if __name__ == '__main__':
    unittest.main()
