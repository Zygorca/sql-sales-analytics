-- Reusable view: one row per product line sold, with revenue, cost and profit.
-- Other queries build on it to keep the SQL short and readable.

DROP VIEW IF EXISTS v_order_lines;

CREATE VIEW v_order_lines AS
SELECT
    o.order_id,
    o.order_date,
    substr(o.order_date, 1, 7) AS month,
    o.customer_id,
    s.store_name,
    s.province,
    p.product_name,
    p.category,
    oi.quantity,
    oi.quantity * oi.unit_price AS revenue,
    oi.quantity * p.unit_cost AS cost,
    oi.quantity * (oi.unit_price - p.unit_cost) AS profit
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN stores s ON s.store_id = o.store_id;
