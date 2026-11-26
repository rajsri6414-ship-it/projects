# Test Cases

All automated tests live in `tests/test_pipeline.py`. Run them with:

```bash
python -m unittest discover -s tests -v
```

| ID | Test case | Input | Expected result | Automated test |
|---|---|---|---|---|
| TC01 | Blank category | Blank category with description "Lunch at canteen" / "Misc payment" | Inferred as `Food` / left `Uncategorised`; no row dropped | `test_tc01_...` |
| TC02 | Refund (negative amount) | Purchase 1000, refund -400 | Refund flagged `is_refund`; net total = 600 | `test_tc02_...` |
| TC03 | Month-end dates | 30-Apr, 01-May, 31-Aug in different formats | Assigned to 2026-04, 2026-05, 2026-08 | `test_tc03_...` |
| TC04 | Duplicate rows | Same row twice | One kept, one removed and counted in the report | `test_tc04_...` |
| TC05 | Unparseable date | "not available" | Row dropped and logged, never guessed | `test_tc05_...` |
| TC06 | Messy category text | " FOOD", "transport " | `Food`, `Transport` | `test_tc06_...` |
| TC07 | Budget breach | Food spend 700 vs budget 600 | Exactly 1 breach, over by 100 | `test_tc07_...` |
| TC08 | Spend equals budget | Rent 7000 vs budget 7000 | **Not** a breach (strictly greater) | `test_tc08_...` |
| TC09 | No blanks or nulls after cleaning | Full clean dataset | 0 blank categories, 0 null dates/amounts | `test_tc09_...` |
| TC10 | Unique IDs | Full clean dataset | `expense_id` unique | `test_tc10_...` |
| TC11 | Month key consistency | Full clean dataset | `month_key` equals first 7 chars of `date` | `test_tc11_...` |
| TC12 | Reconciliation | Raw vs clean | raw - duplicates - invalid = clean total | `test_tc12_...` |
| TC13 | Monthly totals | Full clean dataset | Sum of monthly totals = grand total | `test_tc13_...` |
| TC14 | Refund flag | Full clean dataset | `is_refund` is true exactly when amount < 0 | `test_tc14_...` |
| TC15 | Oracle load completeness | `02_load_data.sql` | One INSERT per clean row | `test_tc15_...` |
| TC16 | Budget report | `budget_breaches.csv` | Row count equals Python logic | `test_tc16_...` |
| TC17 | Window-function logic | Monthly category spend | Running total ends at the category total; best rank is 1 | `test_tc17_...` |
| TC18 | SQL database agrees with Python | SQLite build | Same row count, same total, same number of breaches | `test_tc18_...` |

## Manual test cases (Oracle and Power BI)

| ID | Test case | How to check | Expected |
|---|---|---|---|
| M01 | SQL load count | `sql/06_verification.sql` (Oracle) or `reports/sqlite_results.md` (SQLite) | 458 rows, total 265614.31 |
| M02 | Oracle orphan rows | `06_verification.sql` query 2 | 0 |
| M03 | PL/SQL breach count | `SELECT COUNT(*) FROM budget_alert` after running `05_plsql_budget_check.sql` | 10, same as `reports/budget_breaches.csv` |
| M04 | Power BI total | Total Spend card with no slicers | 265,614.31 |
| M05 | Month slicer | Select one month | All visuals update; total equals that month in `reports/reconciliation.md` |
| M06 | Category slicer | Select "Food" only | Pie shows one slice; Total Spend = Food total |
| M07 | Drill-down | Drill month to day | Daily bars sum to the month total |
