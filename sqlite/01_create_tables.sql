-- SQLite version of the star schema (no Oracle needed)
DROP TABLE IF EXISTS budget_alert;
DROP TABLE IF EXISTS fact_expense;
DROP TABLE IF EXISTS budget;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_category;

CREATE TABLE dim_category (
  category_id    INTEGER PRIMARY KEY,
  category_name  TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_date (
  date_id       INTEGER PRIMARY KEY,          -- yyyymmdd
  full_date     TEXT NOT NULL,                -- YYYY-MM-DD
  day_num       INTEGER NOT NULL,
  day_name      TEXT NOT NULL,
  month_num     INTEGER NOT NULL,
  month_name    TEXT NOT NULL,
  year_num      INTEGER NOT NULL,
  month_key     TEXT NOT NULL,                -- YYYY-MM
  is_month_end  INTEGER NOT NULL CHECK (is_month_end IN (0,1))
);

CREATE TABLE fact_expense (
  expense_id    TEXT PRIMARY KEY,
  date_id       INTEGER NOT NULL REFERENCES dim_date(date_id),
  category_id   INTEGER NOT NULL REFERENCES dim_category(category_id),
  description   TEXT,
  amount        REAL NOT NULL,                -- negative = refund
  payment_mode  TEXT,
  is_refund     TEXT DEFAULT 'N' CHECK (is_refund IN ('Y','N'))
);

CREATE TABLE budget (
  category_id    INTEGER NOT NULL REFERENCES dim_category(category_id),
  month_key      TEXT NOT NULL,
  budget_amount  REAL NOT NULL,
  PRIMARY KEY (category_id, month_key)
);

CREATE TABLE budget_alert (
  alert_id       INTEGER PRIMARY KEY AUTOINCREMENT,
  month_key      TEXT NOT NULL,
  category_name  TEXT NOT NULL,
  spent          REAL NOT NULL,
  budget_amount  REAL NOT NULL,
  over_by        REAL NOT NULL,
  created_at     TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_fact_date     ON fact_expense(date_id);
CREATE INDEX ix_fact_category ON fact_expense(category_id);
