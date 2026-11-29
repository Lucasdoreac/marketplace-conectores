import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from tacos_analyzer import InputError, analyze


class AnalyzerTests(unittest.TestCase):
    def csv_path(self, text):
        tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", suffix=".csv", delete=False)
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink, missing_ok=True)
        return Path(tmp.name)

    def test_monthly_marketplace_aggregation_and_tacos(self):
        path = self.csv_path(
            "date,marketplace,sku,total_sales,ad_spend,ad_attributed_sales\n"
            "2026-10-01,Amazon,A,1000,75,600\n"
            "2026-10-02,Amazon,B,500,40,250\n"
            "2026-10-03,Amazon,A,500,35,200\n"
        )
        result = analyze(path)[0]
        self.assertEqual(result["total_sales"], Decimal("2000"))
        self.assertEqual(result["ad_spend"], Decimal("150"))
        self.assertEqual(result["tacos"], Decimal("0.075"))
        self.assertEqual(result["status"], "ON TARGET")
        self.assertEqual(result["ad_attributed_sales"], Decimal("1050"))
        self.assertEqual(result["acos"], Decimal("150") / Decimal("1050"))

    def test_zero_sales_is_not_division_error(self):
        result = analyze(self.csv_path(
            "date,marketplace,sku,total_sales,ad_spend\n2026-10-01,Amazon,A,0,2\n"
        ))[0]
        self.assertIsNone(result["tacos"])
        self.assertEqual(result["status"], "NO SALES")

    def test_bad_negative_amount_fails_closed(self):
        with self.assertRaisesRegex(InputError, "non-negative"):
            analyze(self.csv_path(
                "date,marketplace,sku,total_sales,ad_spend\n2026-10-01,Amazon,A,10,-1\n"
            ))

    def test_missing_required_column_is_rejected(self):
        with self.assertRaisesRegex(InputError, "missing required"):
            analyze(self.csv_path("date,marketplace,sku,total_sales\n2026-10-01,Amazon,A,10\n"))


if __name__ == "__main__":
    unittest.main()
