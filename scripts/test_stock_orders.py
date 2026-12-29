"""Independent arithmetic and file checks for the two-order exercise."""
import csv
import io
import unittest
import stock_orders as stock


class OrdersTest(unittest.TestCase):
    def setUp(self):
        self.rows = stock.ledgers()
        self.files = stock.files()

    def test_domain(self):
        self.assertEqual(len(self.rows), 279)
        self.assertEqual(len({r['case_id'] for r in self.rows}), 279)
        self.assertEqual({(r['first_units'], r['second_units'], r['free']) for r in self.rows},
                         {(a, b, x) for a in range(5, 16, 5) for b in range(5, 16, 5) for x in range(31)})
        self.assertTrue(all(r['on_hand']-r['reserved'] == r['free'] for r in self.rows))

    def test_ordered(self):
        for r in self.rows:
            a, b, x = r['first_units'], r['second_units'], r['free']
            first = x >= a
            second = x >= a+b or b <= x < a
            self.assertEqual((r['first'], r['second']), (first, second))
            self.assertEqual(r['remaining'], x-a*first-b*second)
            self.assertGreaterEqual(r['remaining'], 0)
            self.assertEqual((r['reversed_first'], r['reversed_second']),
                             (x >= a+b or a <= x < b, x >= b))

    def test_boundaries(self):
        for r in self.rows:
            a, b, x = r['first_units'], r['second_units'], r['free']
            mistake = max(a, b) <= x < a+b
            self.assertEqual(r['snapshot_shortfall'], a+b-x if mistake else 0)
            self.assertEqual(mistake, (r['first'], r['second']) !=
                             (r['reversed_first'], r['reversed_second']))
        self.assertEqual(sum(min(a, b) for a in (5, 10, 15) for b in (5, 10, 15)), 70)

    def test_example(self):
        r, = (r for r in self.rows if r['case_id'] == 'P10-05-12')
        self.assertEqual((r['on_hand'], r['reserved'], r['free'], r['remaining']), (18, 6, 12, 2))
        self.assertEqual((r['first'], r['second'], r['snapshot_shortfall']), (1, 0, 3))

    def test_tied_scores(self):
        for name, result in [('ordered', (279, 0, 0)), ('snapshot', (209, 70, 0)), ('reversed', (209, 0, 70))]:
            counts, details = stock.grade(self.files[name+'.csv'])
            self.assertEqual(tuple(counts.values()), (279, *result))
            self.assertEqual(len(details), 279-result[0])

    def test_only_inputs(self):
        self.assertEqual(next(csv.reader(io.StringIO(self.files['orders.csv'].decode()))),
                         ['case_id', 'on_hand', 'reserved', 'first_units', 'second_units'])

    def test_ignore_file_order(self):
        header, *lines = self.files['ordered.csv'].splitlines()
        data = b'\xef\xbb\xbf'+b'\r\n'.join([header, *lines[::-1]])
        self.assertEqual(stock.grade(data)[0]['matched'], 279)

    def test_incomplete(self):
        header, *lines = self.files['ordered.csv'].splitlines()
        for blob in (b'', self.files['blank.csv'], b'\n'.join([header, *lines[:-1]]),
                     b'\n'.join([header, *lines, lines[0]]), b'\n'.join([header, *lines[:-1], lines[0]])):
            with self.assertRaises(ValueError):
                stock.grade(blob)

    def test_bad_values(self):
        for sample in (b'P10-05-12,yes,1', b'P10-05-12,1,', b'P10-05-12,1,1,2',
                       b'P10-05-12, 1,0', b'P10-05-12,2,1', b'X,1,1'):
            data = self.files['ordered.csv'].replace(b'P10-05-12,1,0', sample)
            with self.assertRaises(ValueError):
                stock.grade(data)

    def test_hold_everything(self):
        blob = self.files['blank.csv'].replace(b',,\n', b',0,0\n')
        self.assertEqual(stock.grade(blob)[0], dict(pairs=279, matched=70, short=0, other_mismatch=209))


if __name__ == '__main__':
    unittest.main()
