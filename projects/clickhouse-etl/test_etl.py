import unittest
from pathlib import Path
from etl_process import COLUMNS, load, records, transform

ROW = ["A", "B", "2025-01-01 12:00:00.123", "Tea", "1,5", "2", "true", "R"]


class ReceiptTests(unittest.TestCase):
    def test_types(self):
        item = transform(ROW)
        self.assertEqual(item[1].microsecond, 123000)
        self.assertEqual(item[2:], ["Tea", 1.5, 2.0, "B", 1, "R"])

    def test_invalid(self):
        for i, bad in [(0, ""), (2, "yesterday"), (4, "many"), (5, "NaN"), (6, "maybe")]:
            row = ROW.copy()
            row[i] = bad
            with self.subTest(field=i), self.assertRaises(ValueError):
                transform(row)
        with self.assertRaises(ValueError):
            transform(ROW[:-1])

    def test_fixture(self):
        c = load(records(Path(__file__).parent / "examples/receipts.tsv"))
        self.assertEqual((c.loaded, c.skipped, c.invalid), (2, 1, 1))

    def test_batches_and_limit(self):
        batches = []

        class Fake:
            def insert(self, table, batch, column_names):
                batches.append((table, len(batch), column_names))

        c = load([ROW] * 50003, Fake(), limit=50001)
        self.assertEqual(c.loaded, 50001)
        self.assertEqual(batches, [("staging_receipts", n, COLUMNS) for n in (50000, 1)])
