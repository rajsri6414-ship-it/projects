"""Python version of the PL/SQL budget check.

Writes reports/budget_breaches.csv. Use it to cross-check the output of the
Oracle procedure CHECK_BUDGET (acceptance criterion: both must agree).
"""
from pathlib import Path

from src import metrics

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"


def main():
    df, budgets = metrics.load_processed()
    result = metrics.breaches(df, budgets)
    REPORTS_DIR.mkdir(exist_ok=True)
    result.to_csv(REPORTS_DIR / "budget_breaches.csv", index=False)
    print(f"Budget breaches found: {len(result)}")
    if len(result):
        print(result.to_string(index=False))
    return result


if __name__ == "__main__":
    main()
