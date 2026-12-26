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


if __name__ == "__main__":
    unittest.main()
