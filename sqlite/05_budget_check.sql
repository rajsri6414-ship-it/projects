-- Budget check. SQLite has no PL/SQL, so one INSERT ... SELECT does the same
-- job as the Oracle procedure CHECK_BUDGET: find every category-month whose
-- spend is strictly greater than its budget and store it in budget_alert.
DELETE FROM budget_alert;

INSERT INTO budget_alert (month_key, category_name, spent, budget_amount, over_by)
SELECT b.month_key,
       c.category_name,
       ROUND(SUM(f.amount), 2),
       b.budget_amount,
       ROUND(SUM(f.amount) - b.budget_amount, 2)
FROM   budget b
JOIN   dim_category c ON c.category_id = b.category_id
JOIN   dim_date     d ON d.month_key   = b.month_key
JOIN   fact_expense f ON f.date_id     = d.date_id
                     AND f.category_id = b.category_id
GROUP BY b.month_key, c.category_name, b.budget_amount
HAVING SUM(f.amount) > b.budget_amount;

-- Result: must match reports/budget_breaches.csv produced by Python
SELECT month_key, category_name, budget_amount, spent, over_by
FROM   budget_alert
ORDER BY month_key, over_by DESC;
