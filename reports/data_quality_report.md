# Data Quality Report

_Generated automatically by `src/clean_data.py`._

## Summary of checks

| Check | Count | Treatment |
|---|---:|---|
| Raw rows loaded | 465 | - |
| Exact duplicate rows | 5 | Removed (first copy kept) |
| Unparseable dates / amounts | 2 | Dropped and logged |
| Category text inconsistent (case / spaces) | 6 | Trimmed and converted to Title Case |
| Blank categories | 14 | Inferred from description keywords |
| - inferred successfully | 8 | Assigned to the matching category |
| - left as 'Uncategorised' | 6 | Kept, shown as its own category |
| Refund rows (negative amounts) | 10 | Kept as negative amounts; flagged `is_refund` |
| Month-end rows (last day of a month) | 29 | Assigned to the month of their own date |
| Clean rows produced | 458 | - |

## Money reconciliation

| Item | Amount (INR) |
|---|---:|
| Raw total (all rows, incl. duplicates) | 270,871.74 |
| minus duplicate rows | 4,502.98 |
| minus dropped invalid rows | 754.45 |
| **= Clean total (net spend)** | **265,614.31** |
| Refunds included in clean total | -2,830.12 |

## Rules used

- **Net spend** = sum of all amounts after cleaning (refunds reduce spend).
- **Gross spend** = sum of positive amounts only.
- Supported date formats: `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY`.
- Rows with a date that matches none of these are dropped, never guessed.
