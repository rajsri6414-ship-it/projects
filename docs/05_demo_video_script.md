# Demo Video Script (about 3 minutes)

| Time | Show | Say |
|---|---|---|
| 0:00-0:20 | Title slide / README | Name, project title, the problem: "Where does my money go and which budgets am I breaking?" |
| 0:20-0:50 | VS Code: `run_all.py` running, then `data_quality_report.md` | Pipeline generates dirty data, cleans it: duplicates, bad dates, blank categories, refunds. Show the counts. |
| 0:50-1:20 | SQL Developer: run scripts 01-04 | Star schema, load, a join query and the window-function query. |
| 1:20-1:50 | SQL Developer: `05_plsql_budget_check.sql` | The procedure finds 10 breaches; they match the Python report. |
| 1:50-2:30 | Power BI dashboard | KPI cards, slicers, pie chart, trend line, drill-down from month to day. |
| 2:30-2:50 | Streamlit app in the browser (deployed link) | Same dashboard, live on the web. |
| 2:50-3:00 | GitHub repo | Tests passing, README, thank you. |
