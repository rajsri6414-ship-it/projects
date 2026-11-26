-- =====================================================================
-- Analysis queries: joins, GROUP BY, window functions
-- =====================================================================

-- Q1. JOIN + GROUP BY: monthly spend per category
SELECT d.month_key, c.category_name, SUM(f.amount) AS total_spend
FROM   fact_expense f
JOIN   dim_date     d ON f.date_id     = d.date_id
JOIN   dim_category c ON f.category_id = c.category_id
GROUP BY d.month_key, c.category_name
ORDER BY d.month_key, total_spend DESC;

-- Q2. Total spend per month (must match the Power BI trend line)
SELECT d.month_key, SUM(f.amount) AS net_spend, COUNT(*) AS transactions
FROM   fact_expense f
JOIN   dim_date d ON f.date_id = d.date_id
GROUP BY d.month_key
ORDER BY d.month_key;

-- Q3. WINDOW FUNCTIONS: running total, rank within month, month-over-month change
SELECT month_key, category_name, total_spend,
       SUM(total_spend) OVER (PARTITION BY category_name ORDER BY month_key) AS running_total,
       RANK()           OVER (PARTITION BY month_key ORDER BY total_spend DESC) AS rank_in_month,
       total_spend - LAG(total_spend) OVER (PARTITION BY category_name ORDER BY month_key) AS mom_change
FROM   vw_monthly_category_spend
ORDER BY month_key, rank_in_month;

-- Q4. Share of total spend by category (window function over the whole set)
SELECT category_name,
       SUM(total_spend) AS spend,
       ROUND(100 * SUM(total_spend) / SUM(SUM(total_spend)) OVER (), 1) AS pct_of_total
FROM   vw_monthly_category_spend
GROUP BY category_name
ORDER BY spend DESC;

-- Q5. Spend by payment mode
SELECT payment_mode, COUNT(*) AS transactions, SUM(amount) AS net_spend
FROM   fact_expense
GROUP BY payment_mode
ORDER BY net_spend DESC;

-- Q6. Refunds: total and by category
SELECT c.category_name, COUNT(*) AS refund_rows, -SUM(f.amount) AS refunded
FROM   fact_expense f
JOIN   dim_category c ON c.category_id = f.category_id
WHERE  f.amount < 0
GROUP BY c.category_name
ORDER BY refunded DESC;

-- Q7. Month-end boundary rows are assigned to the correct month
SELECT d.month_key, d.full_date, COUNT(*) AS rows_on_month_end, SUM(f.amount) AS spend
FROM   fact_expense f
JOIN   dim_date d ON d.date_id = f.date_id
WHERE  d.is_month_end = 1
GROUP BY d.month_key, d.full_date
ORDER BY d.full_date;

-- Q8. Top 5 single expenses
SELECT * FROM (
  SELECT expense_id, full_date, category_name, description, amount
  FROM   vw_expense_detail
  ORDER BY amount DESC
) WHERE ROWNUM <= 5;

-- Q9. Uncategorised expenses that still need attention
SELECT expense_id, full_date, description, amount
FROM   vw_expense_detail
WHERE  category_name = 'Uncategorised'
ORDER BY full_date;
