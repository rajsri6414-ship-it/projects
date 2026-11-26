# Power BI Guide (build the `.pbix` in about 45 minutes)

A `.pbix` file can only be created inside Power BI Desktop (Windows), so this guide gives you the exact steps. Save the finished file as `powerbi/ExpenseTracker.pbix` and commit it.

## 1. Load the data
**Option A - from CSV (easiest):** Home → Get Data → Text/CSV. Load all five files from `data/processed/`:
`fact_expense.csv`, `dim_date.csv`, `dim_category.csv`, `budgets.csv`, and (optional) `expenses_clean.csv`.

**Option B - from Oracle:** Get Data → Oracle database → import `vw_expense_detail`, `vw_monthly_category_spend`, `vw_budget_breach`, or the base tables.

Rename the tables `fact_expense`, `dim_date`, `dim_category`, `budget`.

## 2. Check data types (Power Query → Transform)
- `dim_date[full_date]` → Date
- `fact_expense[amount]`, `budget[budget_amount]` → Fixed decimal number
- `fact_expense[is_refund]` → True/False

## 3. Build the model (Model view)
Create a small month table: Modeling → New table
```dax
dim_month = DISTINCT ( dim_date[month_key] )
```
Relationships (all one-to-many, single direction, from the "one" side):

| From (one) | To (many) |
|---|---|
| `dim_date[date_id]` | `fact_expense[date_id]` |
| `dim_category[category_id]` | `fact_expense[category_id]` |
| `dim_category[category_id]` | `budget[category_id]` |
| `dim_month[month_key]` | `dim_date[month_key]` |
| `dim_month[month_key]` | `budget[month_key]` |

Sort `dim_date[month_name]` by `dim_date[month_num]`.

## 4. DAX measures (Modeling → New measure)
```dax
Total Spend = SUM ( fact_expense[amount] )

Gross Spend =
CALCULATE ( SUM ( fact_expense[amount] ), fact_expense[amount] > 0 )

Total Refunds =
-CALCULATE ( SUM ( fact_expense[amount] ), fact_expense[amount] < 0 )

Avg Monthly Spend =
AVERAGEX ( VALUES ( dim_month[month_key] ), [Total Spend] )

Budget Amount = SUM ( budget[budget_amount] )

Budget Variance = [Budget Amount] - [Total Spend]

Budget Breaches =
SUMX (
    CROSSJOIN ( VALUES ( dim_month[month_key] ), VALUES ( dim_category[category_name] ) ),
    IF ( AND ( [Budget Amount] > 0, [Total Spend] > [Budget Amount] ), 1, 0 )
)
```
Check `Budget Breaches` with no slicers = **10** (matches `reports/budget_breaches.csv`). If your number differs, check the relationships above.

## 5. Report page
| Visual | Fields |
|---|---|
| **5+ KPI cards** | Total Spend, Gross Spend, Total Refunds, Avg Monthly Spend, Budget Breaches |
| **Slicers (3)** | `dim_date[month_name]`, `dim_category[category_name]`, `fact_expense[payment_mode]` |
| **Donut chart** | Legend: `category_name`; Values: `Total Spend` |
| **Line chart** | Axis: `dim_date` hierarchy (`month_name` → `day_num`); Values: `Total Spend` |
| **Clustered column** | Axis: `category_name`; Values: `Budget Amount`, `Total Spend` |
| **Table** | Month, Category, Budget Amount, Total Spend, Budget Variance; add conditional formatting (red when variance < 0) |

## 6. Drill-down
- Line chart: put `month_name` and `day_num` in Axis, then switch on the "drill down" arrows → Month → Day.
- Bar chart: put `category_name` then `description` in Axis → Category → Description.

## 7. Verify before you screenshot
- Total Spend with no slicers = **265,614.31**
- Pick one month in the slicer: total equals the value in `reports/reconciliation.md`.

Save as `powerbi/ExpenseTracker.pbix`, and export a PDF or PNG of the page into `powerbi/screenshots/`.
