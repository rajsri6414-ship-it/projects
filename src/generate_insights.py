"""Write docs/insights_summary.md using the real numbers from the data."""
from pathlib import Path

from src import metrics

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"


def main():
    df, budgets = metrics.load_processed()
    k = metrics.kpis(df, budgets)
    bva = metrics.budget_vs_actual(df, budgets)
    br = metrics.breaches(df, budgets)

    by_cat = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    top_cat, top_val = by_cat.index[0], by_cat.iloc[0]
    share = top_val / df["amount"].sum() * 100
    discretionary = by_cat.drop(labels=["Rent"], errors="ignore")
    top_flex = discretionary.index[0]

    monthly = df.groupby("month_key")["amount"].sum()
    hi_m, lo_m = monthly.idxmax(), monthly.idxmin()

    breach_by_cat = br["category"].value_counts()
    worst_cat = breach_by_cat.index[0] if len(breach_by_cat) else "none"
    worst_n = int(breach_by_cat.iloc[0]) if len(breach_by_cat) else 0
    total_lines = len(bva)

    text = f"""# Insights Summary

_Generated automatically by `src/generate_insights.py` from the cleaned data._

## Headline numbers

- **Net spend:** INR {k['total_spend']:,.2f} over {df['month_key'].nunique()} months (average INR {k['avg_monthly_spend']:,.2f} per month)
- **Gross spend:** INR {k['gross_spend']:,.2f}; **refunds received:** INR {k['total_refunds']:,.2f}
- **Budget breaches:** {k['budget_breaches']} of {total_lines} category-month budget lines were exceeded

## Three findings

1. **{top_cat} is the biggest expense**, at INR {top_val:,.2f} ({share:.1f}% of net spend). Excluding fixed rent, the biggest flexible category is **{top_flex}** (INR {discretionary.iloc[0]:,.2f}).
2. **Spending peaked in {hi_m}** (INR {monthly[hi_m]:,.2f}) and was lowest in {lo_m} (INR {monthly[lo_m]:,.2f}), a gap of INR {monthly[hi_m] - monthly[lo_m]:,.2f}.
3. **{worst_cat} breached its budget most often** ({worst_n} of {df['month_key'].nunique()} months). Reviewing this budget, or the spending behind it, is the quickest way to improve budget adherence.

## Recommendations

- Set a weekly cap for **{top_flex}**, the largest flexible category.
- Review the budget lines for **{worst_cat}** - either raise the budget realistically or cut spending.
- Categorise every expense at the time of entry: {int((df['category'] == 'Uncategorised').sum())} transactions are still 'Uncategorised'.

_Refresh these numbers after changing the data by running `python run_all.py`._
"""
    DOCS_DIR.mkdir(exist_ok=True)
    (DOCS_DIR / "insights_summary.md").write_text(text, encoding="utf-8")
    print("Wrote docs/insights_summary.md")


if __name__ == "__main__":
    main()
