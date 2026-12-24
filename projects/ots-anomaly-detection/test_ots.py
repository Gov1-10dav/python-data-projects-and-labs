from pathlib import Path
import runpy
import unittest
from generate_demo import synthetic

detect = runpy.run_path(str(Path(__file__).with_name("solution_Alferov_KA_SHAD-111.py")))["detect"]


class OtsTests(unittest.TestCase):
    def test_counts(self):
        grouped, anomalies, pairs, floor = detect(synthetic())
        self.assertEqual((len(grouped), len(anomalies), len(pairs)), (288, 3, 2))
        self.assertEqual(set(anomalies.daily_ots), {48, 42, 112})
        self.assertTrue((anomalies.daily_ots > floor).all())

    def test_neither_equal_nor_below_floor(self):
        df = synthetic().drop(columns="Weight")
        tiny = df[df.Brand == "A"].drop_duplicates(["SubjectID", "researchdate"])
        import pandas as pd
        data = pd.concat([df[df.Brand != "A"], tiny, tiny.iloc[:1]])
        _, anomalies, _, _ = detect(data)
        self.assertNotIn("A", anomalies.Brand.values)
        self.assertTrue(detect(tiny)[1].empty)
