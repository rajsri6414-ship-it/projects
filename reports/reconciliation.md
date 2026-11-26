# Reconciliation Report

## Stage-by-stage totals

| Stage | Rows | Total (INR) |
|---|---:|---:|
| Raw CSV | 465 | 270,871.74 |
| After removing duplicates | 460 | 266,368.76 |
| Clean CSV (Python output) | 458 | 265,614.31 |
| Oracle `SELECT COUNT(*), SUM(amount) FROM fact_expense` - expected | 458 | 265,614.31 |
| Power BI **Total Spend** card (no slicers) - expected | - | 265,614.31 |

Fill in your **actual** Oracle and Power BI numbers next to the expected ones.

## Monthly totals (must match Oracle view and Power BI trend line)

| Month | Net spend (INR) |
|---|---:|
| 2026-04 | 45,611.71 |
| 2026-05 | 46,394.73 |
| 2026-06 | 42,717.62 |
| 2026-07 | 40,169.82 |
| 2026-08 | 46,389.35 |
| 2026-09 | 44,331.08 |

## Automatic checks

| Check | Difference | Result |
|---|---:|---|
| Raw total - duplicates - invalid rows = clean total | 0.00 | PASS |
| Sum of monthly totals = clean total | 0.00 | PASS |
| Fact table total (Oracle load) = clean total | 0.00 | PASS |
| Fact row count (Oracle load) = clean row count | 0.00 | PASS |
