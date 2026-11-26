"""Reconcile row counts and totals across every stage of the pipeline.

Writes reports/reconciliation.md. The last two columns are the expected
values you should see in Oracle and Power BI - paste your actual numbers next
to them when you take screenshots for the project report.
"""
from pathlib import Path

import pandas as pd

from src import clean_data

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"
PROCESSED_DIR = ROOT / "data" / "processed"
RAW_DIR = ROOT / "data" / "raw"

TOLERANCE = 0.01  # rupees (assignment asks for <= 0.1 percent; we do far better)


def main():
    raw = pd.read_csv(RAW_DIR / "expenses_raw.csv", dtype=str, keep_default_na=False)
    _, log = clean_data.clean(raw)

    flat = pd.read_csv(PROCESSED_DIR / "expenses_clean.csv")
    fact = pd.read_csv(PROCESSED_DIR / "fact_expense.csv")
    monthly = flat.groupby("month_key")["amount"].sum()

    clean_total = round(float(flat["amount"].sum()), 2)
    checks = [
        ("Raw total - duplicates - invalid rows = clean total",
         abs(log["raw_total"] - log["duplicate_amount"] - log["invalid_amount"] - clean_total)),
        ("Sum of monthly totals = clean total", abs(float(monthly.sum()) - clean_total)),
        ("Fact table total (Oracle load) = clean total",
         abs(float(fact["amount"].sum()) - clean_total)),
        ("Fact row count (Oracle load) = clean row count",
         abs(len(fact) - len(flat))),
    ]

    lines = [
        "# Reconciliation Report",
        "",
        "## Stage-by-stage totals",
        "",
        "| Stage | Rows | Total (INR) |",
        "|---|---:|---:|",
        f"| Raw CSV | {log['raw_rows']} | {log['raw_total']:,.2f} |",
        f"| After removing duplicates | {log['raw_rows'] - log['duplicates_removed']} | "
        f"{log['raw_total'] - log['duplicate_amount']:,.2f} |",
        f"| Clean CSV (Python output) | {len(flat)} | {clean_total:,.2f} |",
        f"| Oracle `SELECT COUNT(*), SUM(amount) FROM fact_expense` - expected | {len(fact)} | {clean_total:,.2f} |",
        f"| Power BI **Total Spend** card (no slicers) - expected | - | {clean_total:,.2f} |",
        "",
        "Fill in your **actual** Oracle and Power BI numbers next to the expected ones.",
        "",
        "## Monthly totals (must match Oracle view and Power BI trend line)",
        "",
        "| Month | Net spend (INR) |",
        "|---|---:|",
    ]
    for m, v in monthly.items():
        lines.append(f"| {m} | {v:,.2f} |")
    lines += ["", "## Automatic checks", "", "| Check | Difference | Result |", "|---|---:|---|"]
    all_ok = True
    for name, diff in checks:
        ok = diff <= TOLERANCE
        all_ok &= ok
        lines.append(f"| {name} | {diff:.2f} | {'PASS' if ok else 'FAIL'} |")

    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "reconciliation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Reconciliation:", "ALL PASS" if all_ok else "FAILURES FOUND")
    return all_ok


if __name__ == "__main__":
    main()
