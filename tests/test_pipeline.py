"""Automated test cases (see docs/test_cases.md).

Run:  python -m unittest discover -s tests -v
"""
import sqlite3
import unittest
from pathlib import Path

import pandas as pd

import run_all
from src import clean_data, metrics

ROOT = Path(__file__).resolve().parent.parent


def setUpModule():
    run_all.run()          # regenerate all data and reports


def make_raw(rows):
    """Build a small raw DataFrame (all strings, like the real CSV)."""
    return pd.DataFrame(rows, columns=["expense_id", "date", "category",
                                       "description", "amount", "payment_mode"]).astype(str)


class TestCleaningEdgeCases(unittest.TestCase):
    """Small hand-made data so every expected result is obvious."""

    def test_tc01_blank_category_inferred_or_uncategorised(self):
        raw = make_raw([
            ["E1", "2026-04-01", "", "Lunch at canteen", "100", "UPI"],
            ["E2", "2026-04-02", "", "Misc payment", "50", "Cash"],
        ])
        df, _ = clean_data.clean(raw)
        cats = dict(zip(df["expense_id"], df["category"]))
        self.assertEqual(cats["E1"], "Food")
        self.assertEqual(cats["E2"], "Uncategorised")
        self.assertEqual(len(df), 2)            # nothing dropped

    def test_tc02_refund_flagged_and_kept(self):
        raw = make_raw([
            ["E1", "2026-04-01", "Shopping", "Shoes", "1000", "UPI"],
            ["E2", "2026-04-03", "Shopping", "Refund - Shoes", "-400", "UPI"],
        ])
        df, log = clean_data.clean(raw)
        self.assertEqual(int(df["is_refund"].sum()), 1)
        self.assertEqual(log["clean_total"], 600.0)     # refund reduces net spend

    def test_tc03_month_end_in_correct_month(self):
        raw = make_raw([
            ["E1", "2026-04-30", "Food", "Dinner on month end", "100", "UPI"],
            ["E2", "01/05/2026", "Food", "Snacks", "50", "UPI"],
            ["E3", "31-Aug-2026", "Food", "Dinner on month end", "70", "UPI"],
        ])
        df, _ = clean_data.clean(raw)
        months = dict(zip(df["expense_id"], df["month_key"]))
        self.assertEqual(months, {"E1": "2026-04", "E2": "2026-05", "E3": "2026-08"})

    def test_tc04_duplicates_removed(self):
        row = ["E1", "2026-04-01", "Food", "Snacks", "40", "UPI"]
        df, log = clean_data.clean(make_raw([row, row]))
        self.assertEqual(len(df), 1)
        self.assertEqual(log["duplicates_removed"], 1)

    def test_tc05_invalid_date_dropped_and_logged(self):
        raw = make_raw([
            ["E1", "2026-04-01", "Food", "Snacks", "40", "UPI"],
            ["E2", "not available", "Food", "Snacks", "99", "UPI"],
        ])
        df, log = clean_data.clean(raw)
        self.assertEqual(len(df), 1)
        self.assertEqual(log["invalid_rows_dropped"], 1)

    def test_tc06_category_text_standardised(self):
        raw = make_raw([
            ["E1", "2026-04-01", " FOOD", "Snacks", "40", "UPI"],
            ["E2", "2026-04-02", "transport ", "Cab ride", "90", "UPI"],
        ])
        df, _ = clean_data.clean(raw)
        self.assertEqual(sorted(df["category"]), ["Food", "Transport"])


class TestBudgetLogic(unittest.TestCase):
    def test_tc07_budget_breach_detected(self):
        df = pd.DataFrame({
            "month_key": ["2026-04", "2026-04", "2026-05"],
            "category": ["Food", "Transport", "Food"],
            "amount": [700.0, 100.0, 300.0],
        })
        budgets = pd.DataFrame({
            "month_key": ["2026-04", "2026-04", "2026-05"],
            "category": ["Food", "Transport", "Food"],
            "budget_amount": [600, 500, 500],
        })
        result = metrics.breaches(df, budgets)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["category"], "Food")
        self.assertEqual(result.iloc[0]["month_key"], "2026-04")
        self.assertAlmostEqual(result.iloc[0]["over_by"], 100.0)

    def test_tc08_exact_budget_is_not_a_breach(self):
        df = pd.DataFrame({"month_key": ["2026-04"], "category": ["Rent"], "amount": [7000.0]})
        budgets = pd.DataFrame({"month_key": ["2026-04"], "category": ["Rent"],
                                "budget_amount": [7000]})
        self.assertEqual(len(metrics.breaches(df, budgets)), 0)


class TestFullPipelineOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flat = pd.read_csv(ROOT / "data" / "processed" / "expenses_clean.csv")
        cls.raw = pd.read_csv(ROOT / "data" / "raw" / "expenses_raw.csv",
                              dtype=str, keep_default_na=False)
        _, cls.log = clean_data.clean(cls.raw)

    def test_tc09_no_blank_categories_or_nulls(self):
        self.assertEqual(self.flat["category"].isna().sum(), 0)
        self.assertFalse((self.flat["category"].str.strip() == "").any())
        self.assertEqual(self.flat[["date", "amount", "expense_id"]].isna().sum().sum(), 0)

    def test_tc10_expense_ids_unique(self):
        self.assertTrue(self.flat["expense_id"].is_unique)

    def test_tc11_month_key_matches_date(self):
        self.assertTrue((self.flat["date"].str[:7] == self.flat["month_key"]).all())

    def test_tc12_totals_reconcile(self):
        expected = (self.log["raw_total"] - self.log["duplicate_amount"]
                    - self.log["invalid_amount"])
        self.assertAlmostEqual(expected, self.flat["amount"].sum(), places=2)

    def test_tc13_monthly_totals_sum_to_total(self):
        monthly = self.flat.groupby("month_key")["amount"].sum().sum()
        self.assertAlmostEqual(monthly, self.flat["amount"].sum(), places=2)

    def test_tc14_refund_flag_matches_sign(self):
        self.assertTrue(((self.flat["amount"] < 0) == self.flat["is_refund"]).all())
        self.assertGreater(self.flat["is_refund"].sum(), 0)

    def test_tc15_sql_load_matches_clean_data(self):
        sql = (ROOT / "sql" / "02_load_data.sql").read_text(encoding="utf-8")
        self.assertEqual(sql.count("INSERT INTO fact_expense"), len(self.flat))

    def test_tc16_budget_report_matches_logic(self):
        df, budgets = metrics.load_processed()
        report = pd.read_csv(ROOT / "reports" / "budget_breaches.csv")
        self.assertEqual(len(report), len(metrics.breaches(df, budgets)))
        self.assertGreater(len(report), 0)

    def test_tc17_window_function_outputs(self):
        df, _ = metrics.load_processed()
        m = metrics.monthly_category_spend(df)
        last = m.sort_values("month_key").groupby("category").tail(1)
        totals = df.groupby("category")["amount"].sum().round(2)
        for _, r in last.iterrows():                    # running total ends at category total
            self.assertAlmostEqual(r["running_total"], totals[r["category"]], places=1)
        self.assertEqual(m["rank_in_month"].min(), 1)

    def test_tc18_sqlite_matches_python(self):
        con = sqlite3.connect(ROOT / "data" / "expenses.db")
        rows, total = con.execute("SELECT COUNT(*), ROUND(SUM(amount), 2) FROM fact_expense").fetchone()
        sql_breaches = con.execute("SELECT COUNT(*) FROM budget_alert").fetchone()[0]
        con.close()
        df, budgets = metrics.load_processed()
        self.assertEqual(rows, len(df))
        self.assertAlmostEqual(total, df["amount"].sum(), places=2)
        self.assertEqual(sql_breaches, len(metrics.breaches(df, budgets)))


if __name__ == "__main__":
    unittest.main()
