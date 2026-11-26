# Problem Statement and KPI Definitions

## Problem statement
A college student spends money every day on food, travel, rent, shopping and more, but has no clear picture of where the money goes, which categories exceed the monthly budget, or how spending changes month to month.

This project builds an end-to-end analytics solution:

1. **Python (pandas)** cleans the raw expense data (duplicates, bad dates, blank categories, refunds).
2. **Oracle SQL / PL/SQL** stores the data in a star schema, answers analysis questions with joins, `GROUP BY` and window functions, and flags budget breaches with a stored procedure.
3. **Power BI** presents KPIs, trends and drill-downs. A **Streamlit** web version of the same dashboard is included so the project can be deployed online.

## Data
| File | Description |
|---|---|
| `data/raw/expenses_raw.csv` | 465 synthetic transactions, Apr-Sep 2026, with deliberate data problems |
| `data/raw/budgets.csv` | Monthly budget per category (8 categories x 6 months) |

The data is self-generated (`src/generate_data.py`), which makes every number reproducible (fixed random seed).

## KPI definitions

| KPI | Definition | Where |
|---|---|---|
| **Total Spend (net)** | Sum of all cleaned amounts; refunds (negative) reduce it | SQL `SUM(amount)`, DAX `[Total Spend]` |
| **Gross Spend** | Sum of positive amounts only | DAX `[Gross Spend]` |
| **Total Refunds** | Absolute value of the sum of negative amounts | DAX `[Total Refunds]` |
| **Average Monthly Spend** | Net spend divided by number of months in scope | DAX `[Avg Monthly Spend]` |
| **Top Category** | Category with the highest net spend | Card / Top-N visual |
| **Budget Breach** | A (month, category) pair whose net spend is **strictly greater** than its budget | PL/SQL `CHECK_BUDGET`, DAX `[Budget Breaches]` |
| **Budget Variance** | Budget minus spend (negative = over budget) | View `vw_monthly_category_spend` |

## Scope
- In scope: cleaning, storage, analysis, budget alerts, dashboard, deployment of the web dashboard.
- Out of scope: live bank integration, multi-user login, forecasting.
