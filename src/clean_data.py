"""Clean the raw expense data and build the star-schema tables.

Input : data/raw/expenses_raw.csv, data/raw/budgets.csv
Output: data/processed/*.csv  +  reports/data_quality_report.md
"""
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"]

# description keyword -> category (used to fill blank categories)
KEYWORDS = {
    "Food": ["lunch", "groceries", "dinner", "snacks", "tea and coffee"],
    "Transport": ["metro", "auto fare", "cab", "petrol"],
    "Rent": ["rent"],
    "Utilities": ["mobile recharge", "electricity", "internet"],
    "Entertainment": ["movie", "ott", "gaming"],
    "Shopping": ["clothes", "shoes", "accessories"],
    "Health": ["pharmacy", "doctor", "gym"],
    "Education": ["books", "course", "printing"],
}
UNCATEGORISED = "Uncategorised"


def parse_date(value):
    """Parse a date string in any supported format; return NaT if impossible."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return pd.NaT
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(text, fmt))
        except ValueError:
            continue
    return pd.NaT


def standardise_category(value) -> str:
    """Trim spaces and use Title Case ('  FOOD ' -> 'Food'). Blank stays ''."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip().title()


def infer_category(description) -> str:
    """Guess a category from description keywords, else 'Uncategorised'."""
    text = str(description).lower()
    for category, words in KEYWORDS.items():
        if any(w in text for w in words):
            return category
    return UNCATEGORISED


def clean(raw: pd.DataFrame):
    """Return (clean_df, log). `raw` must be read with dtype=str."""
    log = {}
    df = raw.copy()
    amount_raw = pd.to_numeric(df["amount"], errors="coerce")

    log["raw_rows"] = len(df)
    log["raw_total"] = round(float(amount_raw.sum()), 2)

    # 1. exact duplicates
    dup_mask = df.duplicated(keep="first")
    log["duplicates_removed"] = int(dup_mask.sum())
    log["duplicate_amount"] = round(float(amount_raw[dup_mask].sum()), 2)
    df = df[~dup_mask].copy()

    # 2. types
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = df["date"].map(parse_date)

    # 3. drop rows that cannot be used (bad date or amount)
    bad = df["date"].isna() | df["amount"].isna()
    log["invalid_rows_dropped"] = int(bad.sum())
    log["invalid_amount"] = round(float(df.loc[bad, "amount"].fillna(0).sum()), 2)
    df = df[~bad].copy()

    # 4. categories: standardise, then infer blanks from the description
    original = df["category"].fillna("").astype(str)
    std = original.map(standardise_category)
    log["categories_standardised"] = int(((original != "") & (original != std)).sum())

    blank = std == ""
    log["blank_categories"] = int(blank.sum())
    std.loc[blank] = df.loc[blank, "description"].map(infer_category)
    log["blank_inferred"] = int((blank & (std != UNCATEGORISED)).sum())
    log["left_uncategorised"] = int((std == UNCATEGORISED).sum())
    df["category"] = std

    # 5. derived columns
    df["description"] = df["description"].str.strip()
    df["amount"] = df["amount"].round(2)
    df["is_refund"] = df["amount"] < 0
    df["month_key"] = df["date"].dt.strftime("%Y-%m")
    df["date_id"] = df["date"].dt.strftime("%Y%m%d").astype(int)
    df = df.sort_values(["date", "expense_id"]).reset_index(drop=True)

    log["clean_rows"] = len(df)
    log["clean_total"] = round(float(df["amount"].sum()), 2)
    log["refund_rows"] = int(df["is_refund"].sum())
    log["refund_total"] = round(float(-df.loc[df["is_refund"], "amount"].sum()), 2)
    log["month_end_rows"] = int(df["date"].dt.is_month_end.sum())
    return df, log


def build_dim_category(df: pd.DataFrame, budgets: pd.DataFrame) -> pd.DataFrame:
    names = sorted(set(df["category"]) | set(budgets["category"]))
    return pd.DataFrame({"category_id": range(1, len(names) + 1),
                         "category_name": names})


def build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    start = df["date"].min().replace(day=1)
    end = df["date"].max() + pd.offsets.MonthEnd(0)
    days = pd.date_range(start, end, freq="D")
    dim = pd.DataFrame({"full_date": days})
    dim["date_id"] = dim["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim["day_num"] = dim["full_date"].dt.day
    dim["day_name"] = dim["full_date"].dt.day_name()
    dim["month_num"] = dim["full_date"].dt.month
    dim["month_name"] = dim["full_date"].dt.month_name()
    dim["year_num"] = dim["full_date"].dt.year
    dim["month_key"] = dim["full_date"].dt.strftime("%Y-%m")
    dim["is_month_end"] = dim["full_date"].dt.is_month_end.astype(int)
    dim["full_date"] = dim["full_date"].dt.strftime("%Y-%m-%d")
    return dim[["date_id", "full_date", "day_num", "day_name", "month_num",
                "month_name", "year_num", "month_key", "is_month_end"]]


def write_quality_report(log: dict, path: Path):
    lines = [
        "# Data Quality Report",
        "",
        "_Generated automatically by `src/clean_data.py`._",
        "",
        "## Summary of checks",
        "",
        "| Check | Count | Treatment |",
        "|---|---:|---|",
        f"| Raw rows loaded | {log['raw_rows']} | - |",
        f"| Exact duplicate rows | {log['duplicates_removed']} | Removed (first copy kept) |",
        f"| Unparseable dates / amounts | {log['invalid_rows_dropped']} | Dropped and logged |",
        f"| Category text inconsistent (case / spaces) | {log['categories_standardised']} | Trimmed and converted to Title Case |",
        f"| Blank categories | {log['blank_categories']} | Inferred from description keywords |",
        f"| - inferred successfully | {log['blank_inferred']} | Assigned to the matching category |",
        f"| - left as 'Uncategorised' | {log['left_uncategorised']} | Kept, shown as its own category |",
        f"| Refund rows (negative amounts) | {log['refund_rows']} | Kept as negative amounts; flagged `is_refund` |",
        f"| Month-end rows (last day of a month) | {log['month_end_rows']} | Assigned to the month of their own date |",
        f"| Clean rows produced | {log['clean_rows']} | - |",
        "",
        "## Money reconciliation",
        "",
        "| Item | Amount (INR) |",
        "|---|---:|",
        f"| Raw total (all rows, incl. duplicates) | {log['raw_total']:,.2f} |",
        f"| minus duplicate rows | {log['duplicate_amount']:,.2f} |",
        f"| minus dropped invalid rows | {log['invalid_amount']:,.2f} |",
        f"| **= Clean total (net spend)** | **{log['clean_total']:,.2f}** |",
        f"| Refunds included in clean total | -{log['refund_total']:,.2f} |",
        "",
        "## Rules used",
        "",
        "- **Net spend** = sum of all amounts after cleaning (refunds reduce spend).",
        "- **Gross spend** = sum of positive amounts only.",
        "- Supported date formats: `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY`.",
        "- Rows with a date that matches none of these are dropped, never guessed.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(RAW_DIR / "expenses_raw.csv", dtype=str, keep_default_na=False)
    budgets_raw = pd.read_csv(RAW_DIR / "budgets.csv")
    budgets_raw["category"] = budgets_raw["category"].map(standardise_category)
    budgets_raw = budgets_raw.rename(columns={"month": "month_key"})

    df, log = clean(raw)

    dim_category = build_dim_category(df, budgets_raw)
    cat_id = dict(zip(dim_category["category_name"], dim_category["category_id"]))
    df["category_id"] = df["category"].map(cat_id)

    budgets = budgets_raw.copy()
    budgets["category_id"] = budgets["category"].map(cat_id)
    budgets = budgets[["category_id", "category", "month_key", "budget_amount"]]

    dim_date = build_dim_date(df)

    out_cols = ["expense_id", "date", "date_id", "month_key", "category",
                "category_id", "description", "amount", "payment_mode", "is_refund"]
    flat = df[out_cols].copy()
    flat["date"] = flat["date"].dt.strftime("%Y-%m-%d")
    flat.to_csv(PROCESSED_DIR / "expenses_clean.csv", index=False)

    fact = flat[["expense_id", "date_id", "category_id", "description",
                 "amount", "payment_mode", "is_refund"]]
    fact.to_csv(PROCESSED_DIR / "fact_expense.csv", index=False)
    dim_category.to_csv(PROCESSED_DIR / "dim_category.csv", index=False)
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    budgets.to_csv(PROCESSED_DIR / "budgets.csv", index=False)

    write_quality_report(log, REPORTS_DIR / "data_quality_report.md")
    print("Cleaning done:", log)
    return log


if __name__ == "__main__":
    main()
