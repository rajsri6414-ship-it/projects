-- =====================================================================
-- Reconciliation checks - compare with reports/reconciliation.md
-- =====================================================================

-- 1. Row count and total after load (expected: 458 rows, 265614.31)
SELECT COUNT(*) AS row_count, SUM(amount) AS total_spend FROM fact_expense;

-- 2. Orphan check: every fact row must have a date and a category (expected: 0)
SELECT COUNT(*) AS orphan_rows
FROM   fact_expense f
LEFT JOIN dim_date d     ON d.date_id = f.date_id
LEFT JOIN dim_category c ON c.category_id = f.category_id
WHERE  d.date_id IS NULL OR c.category_id IS NULL;

-- 3. Duplicate check (expected: 0 rows)
SELECT date_id, category_id, description, amount, payment_mode, COUNT(*)
FROM   fact_expense
GROUP BY date_id, category_id, description, amount, payment_mode
HAVING COUNT(*) > 1;

-- 4. Refund flag consistent with sign (expected: 0)
SELECT COUNT(*) AS inconsistent_refund_flags
FROM   fact_expense
WHERE  (amount < 0 AND is_refund = 'N') OR (amount >= 0 AND is_refund = 'Y');

-- 5. Budget breaches (expected: 10)
SELECT COUNT(*) AS breach_count FROM budget_alert;
