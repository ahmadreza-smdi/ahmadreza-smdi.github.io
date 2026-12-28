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


if __name__ == "__main__":
    unittest.main()
