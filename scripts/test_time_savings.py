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

    def test_overtime(self):
        rows = study.overtime_rows(study.ROOT, self.meta)
        self.assertEqual([x[-1] for x in rows], [150, 110, 70, 30, 70, 110, 150])
        for lang, prefix in study.LOCALES.items():
            body = study.overtime_example(study.ROOT, self.meta, lang)
            self.assertEqual(body.count('scope="row"'), 4)
            self.assertEqual(body.count('href='), 2)
            page = study.ROOT / prefix / study.ROUTE / 'index.html'
            self.assertIn(body, page.read_text(encoding='utf-8'))
            link = study.HOST + prefix + study.ROUTE + '#overtime'
            self.assertIn(link, (study.ROOT / prefix / 'tools/index.html').read_text(encoding='utf-8'))

    def test_overtime_file_change(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / study.ROUTE / 'overtime.csv'
            out.parent.mkdir(parents=True)
            out.write_text('other', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'overtime package'):
                study.overtime_rows(Path(td), self.meta)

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


    def test_order_tool_errors(self):
        self.assertEqual(study.error_budget(study.ROOT, self.meta),
                         dict(total=1824, fail=500, both=105, flags=236, missed=131, union=631))
        for lang in study.LOCALES:
            page = study.error_example(study.ROOT, self.meta, lang)
            number = '631'.translate(str.maketrans('0123456789', self.meta['digits'][lang]))
            self.assertEqual(page.count(number), 2)
            self.assertEqual(page.count('tool-errors-v1.0.0'), 2)
            self.assertIn('id="tool-errors"', page)

    def test_queue_overlap(self):
        self.assertEqual(study.order_audit(10, 4, 3, 0)['union'], 7)
        self.assertEqual(study.order_audit(10, 4, 3, 3)['missed'], 0)
        self.assertEqual(study.order_audit(0, 0, 0, 0)['union'], 0)
        for args in [(10, 7, 5, 1), (10, 2, 1, 2), (3, 0, -1, 0), (4, True, 2, 0)]:
            with self.assertRaises(ValueError):
                study.order_audit(*args)

    def test_error_source_changed(self):
        path = Path('scripts/fixtures/order-tool-errors.csv')
        raw = (study.ROOT / path).read_bytes()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / path
            out.parent.mkdir(parents=True)
            out.write_bytes(raw + b'\n')
            with self.assertRaisesRegex(ValueError, 'source changed'):
                study.error_budget(Path(td), self.meta)
            changed = raw.replace(b'all,all,all,1824,1607,236', b'all,all,all,1824,1607,237')
            self.assertNotEqual(changed, raw)
            out.write_bytes(changed)
            self.meta['error_sha256'] = hashlib.sha256(changed).hexdigest()
            with self.assertRaisesRegex(ValueError, 'pass and failure'):
                study.error_budget(Path(td), self.meta)


if __name__ == '__main__':
    unittest.main()
