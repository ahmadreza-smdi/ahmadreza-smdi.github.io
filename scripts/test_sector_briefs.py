"""Independent expectations for purpose, population, units and editorial gates."""
from decimal import Decimal
import io
import csv
import json
import unittest
from unittest.mock import patch

import build_sector_briefs as brief


class SectorBriefs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = brief.tables(brief.ROOT)
        cls.meta = json.loads((brief.ROOT / brief.META).read_text(encoding="utf-8"))

    def test_primary_sources(self):
        # Rechecked against Eurostat JSON for 2026 on 26 December.
        known = {
            "M": ("MKTG_SLS", [37.2, 13.6, 36.7, 32.5, 13.9, 41.2]),
            "F": ("ORG_BAM", [22.8, 8.7, 36.6, 32.5, 13.5, 40.0]),
            "H": ("LOG", [21.6, 4.0, 18.1, 32.5, 2.7, 7.9]),
        }
        for code, (indicator, rates) in known.items():
            self.assertEqual(indicator, self.meta["sectors"][code]["purpose"])
            _, text = brief.values(self.data, code, indicator)
            rows = list(csv.DictReader(io.StringIO(text)))
            self.assertEqual([float(r["percent"]) for r in rows], rates)
            self.assertEqual([r["unit"] for r in rows], ["PC_ENT", "PC_ENT", "PC_ENT_AI_TANY"] * 2)
            self.assertEqual([r["nace_r2_1"] for r in rows], [code] * 3 + ["C10-T951_X_L"] * 3)
            self.assertEqual([r["indicator"] for r in rows], ["ANY", indicator, indicator] * 2)

    def test_no_inference_from_rounded_inputs(self):
        x, _ = brief.values(self.data, "F", "ORG_BAM")
        self.assertNotEqual(round(x["users"] * x["any"] / 100, 1), x["all"])
        self.assertEqual(x["all"], Decimal("8.7"))

    def test_missing_and_flagged(self):
        for value in (":", "", "7.0 e", "0 u", "15.0 b", ": @C", "100.1", "202", "-1", "NaN"):
            with self.assertRaises(ValueError):
                brief.decode_row(value)
        self.assertEqual(brief.decode_row("0.0 "), 0)

    def test_stale_copy(self):
        with patch.object(brief, "tables", return_value={
                **self.data, (brief.P, "M", "MKTG_SLS", "PC_ENT"): "14.1"}):
            with self.assertRaisesRegex(ValueError, "Source has changed"):
                brief.outputs(brief.ROOT)

    def test_decisions_are_distinct(self):
        for lang in brief.LOCALES:
            for field in ("question", "test", "setup", "decision", "measure", "insight"):
                cases = [v["copy"][lang][field] for v in self.meta["sectors"].values()]
                self.assertEqual(len(set(cases)), len(cases))
                self.assertTrue(all(cases))


    def test_population_and_credit_in_every_preview(self):
        for k, spec in self.meta['sectors'].items():
            values, _ = brief.values(self.data, k, spec['purpose'])
            for lang in brief.LOCALES:
                words, rates = brief.labels(self.meta, k, lang, values)
                description = brief.sector_description(words, lang, 'Author', rates)
                first, second = description.split('. ', 1)
                self.assertTrue(first.startswith('Author · '))
                self.assertIn(rates['all'], first)
                self.assertIn(rates['users'], second)
                self.assertNotIn(rates['users'], first)
                for bad in (words['preview'].replace(rates['all'], rates['users']),
                            words['preview'].replace(rates['users'], rates['all']),
                            words['preview'].split('. ')[0]):
                    with self.assertRaises(ValueError):
                        brief.sector_description({**words, 'preview': bad}, lang, 'Author', rates)
                with self.assertRaises(ValueError):
                    brief.sector_description(words, lang, '', rates)

    def test_chart_credit_and_assignment(self):
        import copy
        seen = set()
        for k, spec in self.meta['sectors'].items():
            values, _ = brief.values(self.data, k, spec['purpose'])
            for lang, prefix in brief.LOCALES.items():
                url = brief.HOST + prefix + 'studies/' + spec['slug'] + '/'
                image, chart = brief.chart_fields(brief.ROOT, self.meta, k, lang, values, url)
                self.assertTrue(image.startswith(url))
                seen.add(image)
                invalid = copy.deepcopy(self.meta)
                invalid['sectors'][k]['charts'][lang]['rates'][0] = str(values['users'])
                with self.assertRaisesRegex(ValueError, 'populations'):
                    brief.chart_fields(brief.ROOT, invalid, k, lang, values, url)
                with self.assertRaisesRegex(ValueError, 'credits'):
                    brief.chart_fields(brief.ROOT, self.meta, k, lang, values, url + 'wrong/')
        self.assertEqual(len(seen), 9)


    def test_rounding_and_benchmark_direction(self):
        rows = list(csv.DictReader(io.StringIO(brief.checks(self.data, self.meta))))
        self.assertEqual(len(rows), 6)
        for r in rows:
            a, b, d = (int(Decimal(r[k]) * 10) for k in ('any_ai_pct', 'task_among_users_pct', 'direct_pct'))
            # Integer half-tenths, independently of the builder's Decimal arithmetic.
            lo, hi = (2*a-1)*(2*b-1), (2*a+1)*(2*b+1)
            self.assertEqual(lo, Decimal(r['product_min_pct']) * 40000)
            self.assertEqual(hi, Decimal(r['product_max_pct']) * 40000)
            self.assertEqual(hi >= (2*d-1)*2000 and lo <= (2*d+1)*2000, r['rounding_ranges_overlap'] == 'yes')
            self.assertEqual(r['rounding_ranges_overlap'] == 'yes', r['nace_r2_1'] == 'M')
        market = {r['nace_r2_1']: r for r in rows if r['purpose'] == 'MKTG_SLS'}
        self.assertGreater(Decimal(market['M']['product_min_pct']), Decimal(market[brief.ALL]['product_max_pct']))
        self.assertLess(Decimal(market['M']['direct_max_pct']), Decimal(market[brief.ALL]['direct_min_pct']))
        self.assertEqual(brief.limits(Decimal('50'), Decimal('50'), Decimal('25'))[-1], True)
        with self.assertRaises(ValueError):
            brief.limits(Decimal('50'), Decimal('100'), Decimal('50'))

    def test_country_counts_and_six_cases_are_required(self):
        changed = dict(self.data)
        changed[brief.T, brief.ALL, 'ANY', 'PC_ENT', 'FI'] = ': '
        with self.assertRaisesRegex(ValueError, 'coverage'):
            brief.checks(changed, self.meta)
        with self.assertRaisesRegex(ValueError, 'examples'):
            brief.checks(self.data, {'sectors': {}})

    def test_each_localized_check(self):
        for lang in brief.LOCALES:
            for k, spec in self.meta['sectors'].items():
                x, _ = brief.values(self.data, k, spec['purpose'])
                d, rates = brief.labels(self.meta, k, lang, x)
                for key in ['any', 'users', 'product', 'all'] + (['euProduct', 'euAll'] if k == 'M' else ['lower', 'upper']):
                    self.assertIn(rates[key], d['checkAnswer'])
                for key in ['nTech', 'nTask']:
                    self.assertIn(rates[key], d['coverage'])
                self.assertIn('PC_ENT', d['read'])



if __name__ == "__main__":
    unittest.main()
