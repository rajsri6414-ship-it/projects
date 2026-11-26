-- =====================================================================
-- PL/SQL budget check
-- Compares each category's spend with its monthly budget, prints a message
-- and writes every breach to BUDGET_ALERT.
-- =====================================================================

CREATE OR REPLACE PROCEDURE check_budget (p_month_key IN VARCHAR2) AS
  v_breaches NUMBER := 0;
BEGIN
  -- make the procedure safe to re-run
  DELETE FROM budget_alert WHERE month_key = p_month_key;

  FOR r IN (
    SELECT c.category_name,
           NVL(SUM(f.amount), 0) AS spent,
           b.budget_amount
    FROM   budget b
    JOIN   dim_category c ON c.category_id = b.category_id
    LEFT JOIN fact_expense f
           ON f.category_id = b.category_id
          AND f.date_id IN (SELECT date_id FROM dim_date WHERE month_key = p_month_key)
    WHERE  b.month_key = p_month_key
    GROUP BY c.category_name, b.budget_amount
  ) LOOP
    IF r.spent > r.budget_amount THEN
      INSERT INTO budget_alert (month_key, category_name, spent, budget_amount, over_by)
      VALUES (p_month_key, r.category_name, r.spent, r.budget_amount, r.spent - r.budget_amount);

      DBMS_OUTPUT.PUT_LINE('BREACH ' || p_month_key || ': ' || r.category_name ||
                           ' spent ' || r.spent || ' vs budget ' || r.budget_amount ||
                           ' (over by ' || (r.spent - r.budget_amount) || ')');
      v_breaches := v_breaches + 1;
    END IF;
  END LOOP;

  COMMIT;
  DBMS_OUTPUT.PUT_LINE('Total breaches for ' || p_month_key || ': ' || v_breaches);
END check_budget;
/

-- Run it for every month that has a budget
SET SERVEROUTPUT ON;
BEGIN
  FOR m IN (SELECT DISTINCT month_key FROM budget ORDER BY month_key) LOOP
    check_budget(m.month_key);
  END LOOP;
END;
/

-- Result: must match reports/budget_breaches.csv produced by Python
SELECT month_key, category_name, budget_amount, spent, over_by
FROM   budget_alert
ORDER BY month_key, over_by DESC;
