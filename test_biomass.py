import json
from pathlib import Path
import unittest

import biomass as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_transfer(self):
        r=model.analyze(self.sample)
        self.assertEqual(r["blocks"],4)
        self.assertGreater(r["mae_mg_ha"],0)
        self.assertGreater(r["stands"][1]["carbon_mg"],r["stands"][0]["carbon_mg"])

    def test_invalid_cover(self):
        self.sample["plots"][2]["cover"]=22
        with self.assertRaises(ValueError):
            model.analyze(self.sample)

    def test_single_block(self):
        self.sample["plots"]=self.sample["plots"][:9]
        with self.assertRaises(ValueError):
            model.analyze(self.sample)


if __name__ == "__main__":
    unittest.main()
