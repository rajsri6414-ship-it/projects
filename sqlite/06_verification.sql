-- V1 Row count and total after load
SELECT COUNT(*) AS row_count, ROUND(SUM(amount), 2) AS total_spend FROM fact_expense;

-- V2 Orphan rows (expected 0)
SELECT COUNT(*) AS orphan_rows
FROM   fact_expense f
LEFT JOIN dim_date d     ON d.date_id = f.date_id
LEFT JOIN dim_category c ON c.category_id = f.category_id
WHERE  d.date_id IS NULL OR c.category_id IS NULL;

-- V3 Duplicate transactions (expected: no rows)
SELECT date_id, category_id, description, amount, payment_mode, COUNT(*) AS copies
FROM   fact_expense
GROUP BY date_id, category_id, description, amount, payment_mode
HAVING COUNT(*) > 1;

-- V4 Refund flag consistent with sign (expected 0)
SELECT COUNT(*) AS inconsistent_refund_flags
FROM   fact_expense
WHERE  (amount < 0 AND is_refund = 'N') OR (amount >= 0 AND is_refund = 'Y');

-- V5 Budget breaches found
SELECT COUNT(*) AS breach_count FROM budget_alert;
