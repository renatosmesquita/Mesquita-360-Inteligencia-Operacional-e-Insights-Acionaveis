import json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class RulesConfigTests(unittest.TestCase):
    def test_rules_have_required_fields(self):
        cfg = json.loads((ROOT / "config" / "rules.json").read_text(encoding="utf-8"))
        self.assertTrue(cfg["rules"])
        required = {"id","name","enabled","severity","metric","operator","threshold","owner_area","action","sla_business_days"}
        for rule in cfg["rules"]:
            self.assertTrue(required.issubset(rule.keys()))
            self.assertIn(rule["severity"], {"LOW","MEDIUM","HIGH","CRITICAL"})
            self.assertGreater(rule["sla_business_days"], 0)

    def test_rule_ids_are_unique(self):
        cfg = json.loads((ROOT / "config" / "rules.json").read_text(encoding="utf-8"))
        ids = [r["id"] for r in cfg["rules"]]
        self.assertEqual(len(ids), len(set(ids)))

if __name__ == "__main__":
    unittest.main()
