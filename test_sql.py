import json
import sqlite3
import unittest
from chart import figure
from run import ROOT, calculate, database


class Cohorts(unittest.TestCase):
    def test_cutoffs(self):
        db = database([("1","a","2024-01-01"), ("2","a","2024-01-01"),
                       ("3","a","2024-01-31"), ("4","b","2024-01-02"),
                       ("5","b","2024-02-02"), ("6","c","2024-03-01")])
        self.addCleanup(db.close)
        result = calculate(db)
        jan = result["monthly"][1]
        self.assertEqual((jan["starters"], jan["eligible_returns"]), (2, 1))
        self.assertEqual(jan["complete_pct"], 50)
        self.assertIsNone(result["monthly"][-1]["eligible_pct"])
        self.assertEqual(result["replay"][0]["eligible"], 1)

    def test_future_not_visible(self):
        db = database([("1","a","2024-01-31"), ("2","a","2024-02-15"),
                       ("3","b","2024-03-01")])
        self.addCleanup(db.close)
        snapshots = calculate(db)["replay"]
        self.assertEqual(snapshots[14]["observed"], 0)
        self.assertEqual(snapshots[15]["observed"], 1)
        self.assertEqual(snapshots[-1]["eligible"], 1)

    def test_source_constraints(self):
        for rows in [[("1","a","invalid")], [("1","a","2024-01-01")]*2]:
            with self.assertRaises(sqlite3.IntegrityError):
                database(rows)

    def test_reconciliation(self):
        saved = json.loads((ROOT/"results.json").read_text())
        for days in (7, 30, 60):
            for level in ("monthly", "quarterly"):
                rows = [r for r in saved[level] if r["days"] == days]
                self.assertEqual(sum(r["starters"] for r in rows), 14988)
                self.assertTrue(all(r["eligible_returns"] <= r["eligible"] <= r["starters"] for r in rows))
        replay = saved["replay"]
        self.assertEqual(replay[-1]["observed"], saved["monthly"][1]["eligible_returns"])
        self.assertEqual(figure(replay), (ROOT/"comparison.svg").read_text(encoding="utf8"))
