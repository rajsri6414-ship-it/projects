-- =====================================================================
-- Personal Expense Tracker - Oracle DDL (star schema)
-- Run in SQL Developer / SQL*Plus. Requires Oracle 12c or later.
-- =====================================================================

-- Drop in dependency order (ignore errors on first run)
BEGIN
  FOR t IN (SELECT table_name FROM user_tables
            WHERE table_name IN ('BUDGET_ALERT','FACT_EXPENSE','BUDGET','DIM_DATE','DIM_CATEGORY')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

CREATE TABLE dim_category (
  category_id    NUMBER(3)     PRIMARY KEY,
  category_name  VARCHAR2(50)  NOT NULL UNIQUE
);

CREATE TABLE dim_date (
  date_id       NUMBER(8)     PRIMARY KEY,        -- yyyymmdd
  full_date     DATE          NOT NULL,
  day_num       NUMBER(2)     NOT NULL,
  day_name      VARCHAR2(10)  NOT NULL,
  month_num     NUMBER(2)     NOT NULL,
  month_name    VARCHAR2(10)  NOT NULL,
  year_num      NUMBER(4)     NOT NULL,
  month_key     VARCHAR2(7)   NOT NULL,           -- 'YYYY-MM'
  is_month_end  NUMBER(1)     NOT NULL CHECK (is_month_end IN (0,1))
);

CREATE TABLE fact_expense (
  expense_id    VARCHAR2(10)  PRIMARY KEY,
  date_id       NUMBER(8)     NOT NULL REFERENCES dim_date(date_id),
  category_id   NUMBER(3)     NOT NULL REFERENCES dim_category(category_id),
  description   VARCHAR2(200),
  amount        NUMBER(10,2)  NOT NULL,           -- negative = refund
  payment_mode  VARCHAR2(20),
  is_refund     CHAR(1)       DEFAULT 'N' CHECK (is_refund IN ('Y','N'))
);

CREATE TABLE budget (
  category_id    NUMBER(3)     NOT NULL REFERENCES dim_category(category_id),
  month_key      VARCHAR2(7)   NOT NULL,
  budget_amount  NUMBER(10,2)  NOT NULL,
  CONSTRAINT pk_budget PRIMARY KEY (category_id, month_key)
);

-- Filled by the PL/SQL procedure CHECK_BUDGET
CREATE TABLE budget_alert (
  alert_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  month_key      VARCHAR2(7)   NOT NULL,
  category_name  VARCHAR2(50)  NOT NULL,
  spent          NUMBER(10,2)  NOT NULL,
  budget_amount  NUMBER(10,2)  NOT NULL,
  over_by        NUMBER(10,2)  NOT NULL,
  created_at     TIMESTAMP     DEFAULT SYSTIMESTAMP
);

CREATE INDEX ix_fact_date     ON fact_expense(date_id);
CREATE INDEX ix_fact_category ON fact_expense(category_id);
