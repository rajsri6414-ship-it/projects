-- =====================================================================
-- Views used by Power BI
-- =====================================================================

-- One row per month x category with budget and variance
CREATE OR REPLACE VIEW vw_monthly_category_spend AS
SELECT d.month_key,
       c.category_name,
       SUM(f.amount)                              AS total_spend,
       NVL(MAX(b.budget_amount), 0)               AS budget_amount,
       NVL(MAX(b.budget_amount), 0) - SUM(f.amount) AS variance
FROM   fact_expense f
JOIN   dim_date     d ON d.date_id     = f.date_id
JOIN   dim_category c ON c.category_id = f.category_id
LEFT JOIN budget    b ON b.category_id = f.category_id
                     AND b.month_key   = d.month_key
GROUP BY d.month_key, c.category_name;

-- Flat transaction view (easy for Power BI / ad-hoc queries)
CREATE OR REPLACE VIEW vw_expense_detail AS
SELECT f.expense_id,
       d.full_date,
       d.month_key,
       d.day_name,
       c.category_name,
       f.description,
       f.amount,
       f.payment_mode,
       f.is_refund
FROM   fact_expense f
JOIN   dim_date     d ON d.date_id     = f.date_id
JOIN   dim_category c ON c.category_id = f.category_id;

-- Budget lines that were exceeded
CREATE OR REPLACE VIEW vw_budget_breach AS
SELECT month_key, category_name, budget_amount, total_spend,
       total_spend - budget_amount AS over_by
FROM   vw_monthly_category_spend
WHERE  budget_amount > 0
AND    total_spend > budget_amount;
