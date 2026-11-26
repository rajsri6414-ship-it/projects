"""Reusable analysis functions (mirror the Oracle SQL / Power BI logic)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"


def load_processed():
    """Return (expenses_df, budgets_df) from data/processed."""
    df = pd.read_csv(PROCESSED_DIR / "expenses_clean.csv", parse_dates=["date"])
    budgets = pd.read_csv(PROCESSED_DIR / "budgets.csv")
    return df, budgets


def monthly_category_spend(df: pd.DataFrame) -> pd.DataFrame:
    """Python version of the SQL window-function query:
    SUM() OVER, RANK() OVER, LAG() OVER."""
    g = (df.groupby(["month_key", "category"], as_index=False)["amount"]
           .sum().rename(columns={"amount": "total_spend"})
           .sort_values(["category", "month_key"]).reset_index(drop=True))
    g["total_spend"] = g["total_spend"].round(2)
    g["running_total"] = g.groupby("category")["total_spend"].cumsum().round(2)
    g["mom_change"] = g.groupby("category")["total_spend"].diff().round(2)
    g["rank_in_month"] = (g.groupby("month_key")["total_spend"]
                           .rank(method="min", ascending=False).astype(int))
    return g.sort_values(["month_key", "rank_in_month"]).reset_index(drop=True)


def budget_vs_actual(df: pd.DataFrame, budgets: pd.DataFrame) -> pd.DataFrame:
    """One row per budget line (month x category) with actual spend and breach flag."""
    spent = (df.groupby(["month_key", "category"], as_index=False)["amount"]
               .sum().rename(columns={"amount": "spent"}))
    out = budgets.merge(spent, on=["month_key", "category"], how="left")
    out["spent"] = out["spent"].fillna(0).round(2)
    out["variance"] = (out["budget_amount"] - out["spent"]).round(2)
    out["breached"] = out["spent"] > out["budget_amount"]
    return out[["month_key", "category", "budget_amount", "spent", "variance", "breached"]]


def breaches(df: pd.DataFrame, budgets: pd.DataFrame) -> pd.DataFrame:
    bva = budget_vs_actual(df, budgets)
    out = bva[bva["breached"]].copy()
    out["over_by"] = (out["spent"] - out["budget_amount"]).round(2)
    return out.sort_values(["month_key", "over_by"], ascending=[True, False]).reset_index(drop=True)


def kpis(df: pd.DataFrame, budgets: pd.DataFrame) -> dict:
    """Headline KPIs. `budgets` should already be filtered to the same
    months / categories as `df`."""
    total = float(df["amount"].sum())
    gross = float(df.loc[df["amount"] > 0, "amount"].sum())
    refunds = float(-df.loc[df["amount"] < 0, "amount"].sum())
    months = df["month_key"].nunique()
    by_cat = df.groupby("category")["amount"].sum()
    top_cat = by_cat.idxmax() if len(by_cat) else "-"
    return {
        "total_spend": round(total, 2),
        "gross_spend": round(gross, 2),
        "total_refunds": round(refunds, 2),
        "avg_monthly_spend": round(total / months, 2) if months else 0.0,
        "top_category": top_cat,
        "budget_breaches": int(len(breaches(df, budgets))) if len(budgets) else 0,
    }
