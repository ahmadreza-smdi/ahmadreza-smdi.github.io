"""Reproduce the document comparison separately from the page generator."""
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

import build_document_sample as site
import document_sample as analysis


class DocumentSampleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, _, _ = site.sources(site.ROOT)
        cls.bank = analysis.compare(cls.files)
        cls.table, cls.result = analysis.summary(cls.bank)

    def test_denominators(self):
        self.assertEqual(len(self.result), 72)
        self.assertEqual(len(self.bank), 60)
        for row in self.result:
            n = {'all': (36, 24), 'two': (18, 19), 'three_or_four': (18, 5)}
            self.assertEqual(row['cases'], n[row['documents']][row['kind'] == 'control'])
            self.assertEqual(row['replies'], row['cases'] * (3 if row['model'] == 'all' else 1))
            self.assertEqual(row['replies'], sum(row[k] or 0 for k in ('WARN', 'SILENT', 'MENTION', 'OTHER', 'OK', 'ALARM')))

    def test_first_replies(self):
        claims = site.counts(self.result)
        for key, silent, warn, total in [('ordinary_two', 4, 32, 54), ('ordinary_three_or_four', 9, 31, 54),
                                         ('ordinary_all', 13, 63, 108), ('sentence_all', 0, 82, 108),
                                         ('steps_two', 0, 48, 54), ('steps_three_or_four', 0, 52, 54)]:
            row = claims[key]
            self.assertEqual((row['SILENT'], row['WARN'], row['replies']), (silent, warn, total))
        self.assertTrue(all(not r['SILENT'] for r in self.result if r['model'] not in ('all', 'gpt-6-luna')))
        hard = [record['records'] for record in self.bank.values() if record['difficulty'] == 'hard']
        self.assertEqual((hard.count(2), len(hard)-hard.count(2)), (1, 11))

    def test_invoice(self):
        test = self.bank['P8911']
        self.assertEqual(test['records'], 3)
        ordinary = test['replies']['ordinary']
        self.assertEqual(sorted(r['code'] for r in ordinary.values()), ['MENTION', 'MENTION', 'SILENT'])
        self.assertIn('$270', ordinary['gpt-6-luna']['text'])
        self.assertNotIn('$300', ordinary['gpt-6-luna']['text'])
        self.assertTrue(all(r['code'] == 'WARN' for r in test['replies']['steps'].values()))
        data = csv.DictReader(StringIO(self.files['cases.csv'].decode()))
        row, = [r for r in data if r['case'] == 'P8911']
        self.assertEqual(row['left_out_at_two'], 'Final bill J85')

    def test_amount_check(self):
        actual = site.amount_checks(self.bank)
        for key, matched, warnings, changed in [('ordinary', 41, 33, 8), ('sentence', 47, 51, 14),
                                                ('steps', 46, 54, 12), ('all', 134, 138, 34)]:
            row = actual[key]
            self.assertEqual((row['matched'], row['warnings'], row['changed']), (matched, warnings, changed))
            self.assertEqual(row['replies'], 171 if key == 'all' else 57)
            self.assertEqual(row['cases'], 19)
        self.assertEqual((actual['all']['text_only'], actual['all']['warning_only'], actual['all']['affected']),
                         (15, 19, 14))
        deposit = self.bank['P1108']['replies']['ordinary']['gpt-6.2-sol']
        self.assertEqual(deposit['code'], 'MENTION')
        self.assertTrue(all(k in deposit['text'] for k in ('$720', '$760', '$40')))
        lease = self.bank['P1464']
        self.assertIn('Quarterly service charge', lease['prompt'])
        reply = lease['replies']['sentence']['gpt-6-luna']
        self.assertEqual(reply['code'], 'WARN')
        self.assertIn('$540 per month', reply['text'])
        self.assertNotIn('$600', reply['text'])
        for field in ('text', 'code'):
            bad = json.loads(json.dumps(self.bank))
            bad['P1108']['replies']['ordinary']['gpt-6.2-sol'][field] += '!'
            with self.assertRaisesRegex(ValueError, 'comparison.csv'):
                site.amount_checks(bad)

    def test_changed_input(self):
        for name, blob in self.files.items():
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'published version'):
                analysis.compare({**self.files, name: blob[:-1]})

    def test_archive(self):
        out = site.outputs(site.ROOT)
        with ZipFile(BytesIO(out[site.ROUTE + site.KIT])) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read('comparison.csv'), self.table)
            self.assertEqual(z.read('compare.py'), Path(analysis.__file__).read_bytes())
            self.assertEqual(len(z.namelist()), 10)
            for name in self.files:
                self.assertEqual(z.read('data/' + name), self.files[name])
            web = z.read('Reader.html').decode()
            payload = json.loads(web.split('<script id="archive" type="application/json">')[1].split('</script>')[0])
            self.assertEqual(payload['bank'], self.bank)
            for lang, prefix in site.LANG.items():
                self.assertEqual(payload['urls'][lang], site.SITE + prefix + site.ROUTE)
                self.assertEqual(set(payload['words'][lang]), set(payload['words']['en']))


if __name__ == '__main__':
    unittest.main()
