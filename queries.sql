-- Retail sales analytics: advanced example queries (SQLite)
-- Each query starts with a "-- Q" title line, which run_queries.py uses to label the output.
-- These queries build on the view v_order_lines defined in views.sql.

-- Q1: Monthly revenue with month-over-month growth (LAG window function)
WITH monthly AS (
    SELECT month, SUM(revenue) AS revenue
    FROM v_order_lines
    GROUP BY month
)
SELECT month,
       ROUND(revenue, 0) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY month), 0) AS previous_month,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly
ORDER BY month;

-- Q2: Cumulative revenue over the year (running total)
WITH monthly AS (
    SELECT month, SUM(revenue) AS revenue
    FROM v_order_lines
    GROUP BY month
)
SELECT month,
       ROUND(revenue, 0) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY month), 0) AS running_total
FROM monthly
ORDER BY month;

-- Q3: 3-month moving average of revenue
WITH monthly AS (
    SELECT month, SUM(revenue) AS revenue
    FROM v_order_lines
    GROUP BY month
)
SELECT month,
       ROUND(revenue, 0) AS revenue,
       ROUND(AVG(revenue) OVER (
           ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 0) AS moving_avg_3m
FROM monthly
ORDER BY month;

-- Q4: Top 2 products in each category by revenue (RANK with PARTITION BY)
WITH product_sales AS (
    SELECT category, product_name, SUM(revenue) AS revenue
    FROM v_order_lines
    GROUP BY category, product_name
),
ranked AS (
    SELECT category, product_name, ROUND(revenue, 0) AS revenue,
           RANK() OVER (
               PARTITION BY category ORDER BY revenue DESC
           ) AS rank_in_category
    FROM product_sales
)
SELECT *
FROM ranked
WHERE rank_in_category <= 2
ORDER BY category, rank_in_category;

-- Q5: Store performance and share of total revenue
SELECT store_name,
       province,
       ROUND(SUM(revenue), 0) AS revenue,
       ROUND(SUM(profit), 0) AS profit,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS pct_of_total
FROM v_order_lines
GROUP BY store_name, province
ORDER BY revenue DESC;

-- Q6: Profit margin by category
SELECT category,
       ROUND(SUM(revenue), 0) AS revenue,
       ROUND(SUM(profit), 0) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 1) AS margin_pct
FROM v_order_lines
GROUP BY category
ORDER BY margin_pct DESC;

-- Q7: Top 5 customers by lifetime spend, with rank
WITH customer_spend AS (
    SELECT c.customer_id,
           c.name,
           COUNT(DISTINCT l.order_id) AS orders,
           SUM(l.revenue) AS total_spent
    FROM customers c
    JOIN v_order_lines l ON l.customer_id = c.customer_id
    GROUP BY c.customer_id
)
SELECT RANK() OVER (ORDER BY total_spent DESC) AS rank,
       customer_id,
       name,
       orders,
       ROUND(total_spent, 0) AS total_spent
FROM customer_spend
ORDER BY rank
LIMIT 5;

-- Q8: Customer segments by spend quartile (NTILE)
WITH customer_spend AS (
    SELECT customer_id, SUM(revenue) AS total_spent
    FROM v_order_lines
    GROUP BY customer_id
),
segmented AS (
    SELECT customer_id,
           total_spent,
           NTILE(4) OVER (ORDER BY total_spent DESC) AS quartile
    FROM customer_spend
)
SELECT CASE quartile
           WHEN 1 THEN '1 - Top 25% (VIP)'
           WHEN 2 THEN '2 - Upper middle'
           WHEN 3 THEN '3 - Lower middle'
           ELSE '4 - Bottom 25%'
       END AS segment,
       COUNT(*) AS customers,
       ROUND(AVG(total_spent), 0) AS avg_spend,
       ROUND(SUM(total_spent), 0) AS segment_revenue
FROM segmented
GROUP BY quartile
ORDER BY quartile;

-- Q9: Repeat vs one-time customers
WITH order_counts AS (
    SELECT customer_id, COUNT(*) AS orders
    FROM orders
    GROUP BY customer_id
)
SELECT CASE
           WHEN orders = 1 THEN 'One-time'
           WHEN orders BETWEEN 2 AND 5 THEN '2-5 orders'
           ELSE '6+ orders'
       END AS customer_type,
       COUNT(*) AS customers
FROM order_counts
GROUP BY customer_type
ORDER BY MIN(orders);

-- Q10: Customers inactive for 90+ days (win-back list), as at 2025-12-14
SELECT c.customer_id,
       c.name,
       MAX(o.order_date) AS last_order,
       CAST(julianday('2025-12-14') - julianday(MAX(o.order_date)) AS INTEGER) AS days_inactive
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
HAVING days_inactive >= 90
ORDER BY days_inactive DESC
LIMIT 10;
