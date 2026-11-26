"""Generate a synthetic personal-expense dataset (Apr-Sep 2026).

The data is realistic but deliberately DIRTY so the cleaning step and the
test cases have real problems to catch:
  * blank categories (some can be inferred from the description, some cannot)
  * inconsistent category text ("food", " FOOD", "Transport ")
  * exact duplicate rows
  * refunds (negative amounts)
  * three different date formats + a few unparseable dates
  * month-end boundary transactions (30th / 31st)
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

SEED = 42
START = date(2026, 4, 1)
END = date(2026, 9, 30)

PAYMENT_MODES = ["UPI", "Cash", "Debit Card", "Credit Card", "Net Banking"]
PAYMENT_WEIGHTS = [50, 20, 12, 12, 6]

# category -> list of (description, (min_amount, max_amount))
ITEMS = {
    "Food": [
        ("Lunch at canteen", (80, 250)),
        ("Groceries", (300, 1500)),
        ("Dinner with friends", (400, 1200)),
        ("Snacks", (40, 200)),
        ("Tea and coffee", (30, 150)),
    ],
    "Transport": [
        ("Metro recharge", (200, 600)),
        ("Auto fare", (50, 250)),
        ("Cab ride", (150, 600)),
        ("Petrol", (300, 1000)),
    ],
    "Utilities": [
        ("Mobile recharge", (199, 399)),
        ("Electricity bill", (400, 900)),
        ("Internet bill", (500, 800)),
    ],
    "Entertainment": [
        ("Movie ticket", (200, 500)),
        ("OTT subscription", (149, 499)),
        ("Gaming top-up", (100, 500)),
    ],
    "Shopping": [
        ("Clothes", (500, 3000)),
        ("Shoes", (800, 3500)),
        ("Online order accessories", (200, 1500)),
    ],
    "Health": [
        ("Pharmacy", (100, 800)),
        ("Doctor consultation", (300, 800)),
        ("Gym fee", (500, 1000)),
    ],
    "Education": [
        ("Books and stationery", (100, 900)),
        ("Online course", (400, 2500)),
        ("Printing and photocopy", (20, 200)),
    ],
}

# random transactions per category per month (Rent is added separately)
TXN_PER_MONTH = {
    "Food": 30,
    "Transport": 16,
    "Utilities": 4,
    "Entertainment": 8,
    "Shopping": 4,
    "Health": 4,
    "Education": 5,
}

# monthly budget per category (same every month)
BUDGETS = {
    "Education": 3800,
    "Entertainment": 2900,
    "Food": 13500,
    "Health": 2600,
    "Rent": 7000,
    "Shopping": 8500,
    "Transport": 6800,
    "Utilities": 2400,
}


def _next_month_start(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1)


def _month_starts():
    d = START
    while d <= END:
        yield d
        d = _next_month_start(d)


def _row(d, category, description, amount, rng):
    return {
        "date": d,
        "category": category,
        "description": description,
        "amount": round(amount, 2),
        "payment_mode": rng.choices(PAYMENT_MODES, PAYMENT_WEIGHTS)[0],
    }


def _format_date(d, rng):
    r = rng.random()
    if r < 0.70:
        return d.strftime("%Y-%m-%d")      # 2026-04-15
    if r < 0.90:
        return d.strftime("%d/%m/%Y")      # 15/04/2026
    return d.strftime("%d-%b-%Y")          # 15-Apr-2026


def build_expenses(seed: int = SEED) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []

    for ms in _month_starts():
        last = _next_month_start(ms) - timedelta(days=1)
        ndays = (last - ms).days + 1

        rows.append(_row(ms, "Rent", "Monthly hostel rent", 7000, rng))

        for cat, n in TXN_PER_MONTH.items():
            for _ in range(n):
                desc, (lo, hi) = rng.choice(ITEMS[cat])
                d = ms + timedelta(days=rng.randrange(ndays))
                rows.append(_row(d, cat, desc, rng.uniform(lo, hi), rng))

        # month-end boundary rows (test case: counted in the correct month)
        rows.append(_row(last, "Food", "Dinner on month end", rng.uniform(300, 900), rng))
        rows.append(_row(last, "Transport", "Auto fare", rng.uniform(60, 250), rng))

        # a transaction with no useful description (cannot be categorised)
        d = ms + timedelta(days=rng.randrange(ndays))
        rows.append(_row(d, "", "Misc payment", rng.uniform(50, 500), rng))

    # refunds: 10 negative rows linked to earlier purchases
    refundable = [r for r in rows if r["category"] in ("Shopping", "Food", "Entertainment")]
    for orig in rng.sample(refundable, 10):
        d = min(orig["date"] + timedelta(days=2), END)
        amt = -orig["amount"] * rng.uniform(0.3, 1.0)
        rows.append(_row(d, orig["category"], "Refund - " + orig["description"], amt, rng))

    # sort and assign ids
    rows.sort(key=lambda r: (r["date"], r["description"]))
    for i, r in enumerate(rows, start=1):
        r["expense_id"] = f"E{i:04d}"

    # ---- inject data problems -------------------------------------------
    used = set()

    def pick(pool, k):
        pool = [i for i in pool if i not in used]
        chosen = rng.sample(pool, k)
        used.update(chosen)
        return chosen

    all_idx = list(range(len(rows)))
    normal = [i for i in all_idx
              if rows[i]["category"] not in ("", "Rent")
              and not rows[i]["description"].startswith("Refund")]

    # blank categories that CAN be inferred from the description
    for i in pick(normal, 8):
        rows[i]["category"] = ""

    # messy category text
    messy_pool = [i for i in normal if rows[i]["category"] in ("Food", "Transport")]
    for i in pick(messy_pool, 6):
        c = rows[i]["category"]
        rows[i]["category"] = rng.choice([c.lower(), " " + c.upper(), c + " "])

    # render dates as strings (mixed formats)
    for r in rows:
        r["date"] = _format_date(r["date"], rng)

    # unparseable dates
    for i in pick(normal, 2):
        rows[i]["date"] = "not available"

    # exact duplicates (inserted right after the original)
    dup_idx = sorted(pick(all_idx, 5), reverse=True)
    for i in dup_idx:
        rows.insert(i + 1, dict(rows[i]))

    return pd.DataFrame(rows)[["expense_id", "date", "category", "description",
                               "amount", "payment_mode"]]


def build_budgets() -> pd.DataFrame:
    recs = []
    for ms in _month_starts():
        for cat, amt in BUDGETS.items():
            recs.append({"category": cat, "month": ms.strftime("%Y-%m"),
                         "budget_amount": amt})
    return pd.DataFrame(recs)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    expenses = build_expenses()
    budgets = build_budgets()
    expenses.to_csv(RAW_DIR / "expenses_raw.csv", index=False)
    budgets.to_csv(RAW_DIR / "budgets.csv", index=False)
    print(f"Generated {len(expenses)} raw expense rows and {len(budgets)} budget rows.")


if __name__ == "__main__":
    main()
