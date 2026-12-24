import runpy
import unittest
from pathlib import Path

import mongomock

loader = runpy.run_path(str(Path(__file__).with_name("mongo-loader.py")))
run = loader["run"]


class SalesTests(unittest.TestCase):
    def setUp(self):
        self.db = mongomock.MongoClient().lab_sales
        folder = loader["HERE"] / "examples"
        self.products = loader["read_json"](folder / "products.json")
        self.operations = loader["read_json"](folder / "operations.json")
        self.db.products.insert_one({"_id": 999, "name": "Control"})

    def test_ranking_and_repeat(self):
        for _ in range(2):
            rows = run(self.db, self.products, self.operations)
            self.assertEqual(rows, [{"Название товара": "Папка", "Продано штук": 6},
                                    {"Название товара": "Мел", "Продано штук": 3}])
        self.assertEqual(self.db.operations.count_documents({}), 4)
        self.assertIsNotNone(self.db.products.find_one({"_id": 999}))

    def test_invalid_before_reset(self):
        for ops in ([], self.operations * 2, [dict(self.operations[0], product_id=42)],
                    [dict(self.operations[0], qty=-1)]):
            with self.assertRaises(ValueError):
                run(self.db, self.products, ops, reset=True)
            self.assertIsNotNone(self.db.products.find_one({"_id": 999}))

    def test_reset(self):
        run(self.db, self.products, self.operations, reset=True)
        self.assertEqual(self.db.products.count_documents({}), 3)

    def test_database_guard(self):
        with self.assertRaises(ValueError):
            run(self.db.client.other, self.products, self.operations, reset=True)
