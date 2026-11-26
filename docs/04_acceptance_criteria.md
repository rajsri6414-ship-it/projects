# Measurable Acceptance Criteria

Tick each box and keep evidence (screenshot or file) for the project report.

| # | Criterion | How it is measured | Evidence | Status |
|---|---|---|---|---|
| 1 | Monthly totals match the source data | 0 difference between `reports/reconciliation.md`, Oracle view and Power BI trend | Reconciliation report + screenshots | Python: PASS automatically. Oracle / Power BI: tick after you check |
| 2 | Budget breaches flagged by PL/SQL | `budget_alert` rows (SQLite or Oracle) = `reports/budget_breaches.csv` rows (10) | Screenshot of the query result | Tick after running SQL |
| 3 | At least 5 KPI cards | Count cards in Power BI | Dashboard screenshot | Tick after building |
| 4 | At least 3 slicers | Month, Category, Payment mode | Dashboard screenshot | Tick after building |
| 5 | Category pie/donut and monthly trend line | Visible on dashboard | Dashboard screenshot | Tick after building |
| 6 | SQL scripts use joins, GROUP BY, window functions, a view and a budget-check routine | Review `sqlite/` (or `sql/` for Oracle) folder | `sqlite/04_*.sql`, `03_*.sql`, `05_*.sql` | Done |
| 7 | All automated tests pass | `python -m unittest discover -s tests` | Terminal output or green CI badge | Done (18 tests) |
| 8 | Data issues documented | `reports/data_quality_report.md` | File | Done |
