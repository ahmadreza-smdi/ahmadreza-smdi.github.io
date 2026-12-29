"""Check the calculator against a second count of the saved unfiltered run."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import build_retrieval_depth as site
import retrieval_depth as analysis


class DepthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = site.ROOT / 'scripts/retrieval-depth/data'
        cls.rows, cls.table = analysis.outputs(cls.data)
        cls.keys, cls.ranks = analysis.load(cls.data)

    def test_pairs(self):
        self.assertEqual(len(self.rows), 15)
        self.assertEqual(len(self.keys), 60)
        self.assertEqual(sha256(self.table).hexdigest(), 'dc8a160b1c9b8048df14a328c3011af8fdb37c2eebd9831875f3fe20bd4d2eb8')
        for r in self.rows:
            a, b = r['from_k'], r['to_k']
            self.assertLess(a, b)
            self.assertEqual(r['extra_shown'], r['extra_sources'] + r['extra_other'])
            done = []
            for q, ids in self.keys.items():
                positions = [pos for pos, (_, doc) in enumerate(self.ranks[q], 1) if doc in ids]
                self.assertEqual(len(positions), len(ids))
                if a < max(positions) <= b:
                    done.append(q)
            self.assertEqual(r['completed_ids'].split(), sorted(done))

    def test_extra_results(self):
        r, = [x for x in self.rows if x['from_k'] == 3 and x['to_k'] == 5]
        self.assertEqual([r[k] for k in ('hits_before', 'hits_after', 'complete_before', 'complete_after',
                                         'extra_shown', 'extra_sources', 'extra_other',
                                         'questions_with_new_source')], [58, 58, 35, 44, 120, 11, 109, 9])
        self.assertIn('P1108', r['completed_ids'])

    def test_tied_cutoff(self):
        flipped = analysis.compare(self.keys, analysis.runs(self.ranks, reverse=True), 3, 5)
        self.assertEqual((flipped['complete_before'], flipped['complete_after']), (34, 44))
        self.assertIn('P8891', flipped['completed_ids'])

    def test_invalid_inputs(self):
        for task, run in [({}, {}), ({'Q': ['A']}, {'Q': ['A', 'A']}),
                          ({'Q': []}, {'Q': []}), ({'Q': ['A']}, {'X': ['A']})]:
            with self.assertRaises(ValueError):
                analysis.compare(task, run, 3, 5)
        with tempfile.TemporaryDirectory() as root:
            for n in analysis.FILES:
                test = self.data / n
                for name in analysis.FILES:
                    raw = (self.data / name).read_bytes()
                    (Path(root) / name).write_bytes(raw[:-1] if name == test.name else raw)
                with self.assertRaisesRegex(ValueError, 'source version'):
                    analysis.load(Path(root))

    def test_short_lists(self):
        r = analysis.compare({'Q': ['A', 'B'], 'R': ['D']}, {'Q': ['B', 'X', 'A'], 'R': []}, 1, 5)
        self.assertEqual((r['extra_shown'], r['new_complete'], r['extra_other']), (2, 1, 1))

    def test_portable(self):
        assets = site.outputs(site.ROOT)
        with ZipFile(BytesIO(assets[site.ROUTE + site.KIT])) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read('depth.csv'), self.table)
            self.assertEqual(z.read('compare.py'), Path(analysis.__file__).read_bytes())
            self.assertEqual(len(z.namelist()), 7)
            for n in analysis.FILES:
                self.assertEqual(z.read('data/' + n), (self.data / n).read_bytes())


if __name__ == '__main__':
    unittest.main()
