-- Query 1: User summary with top 3 purchased products
-- Join users, orders, order_items, and products to produce:
--   - user_id
--   - user name
--   - number of orders
--   - total amount spent
--   - top 3 purchased products by quantity

WITH user_order_summary AS (
    SELECT 
        u.user_id,
        u.name AS user_name,
        COUNT(DISTINCT o.order_id) AS number_of_orders,
        COALESCE(SUM(o.total_amount), 0) AS total_amount_spent
    FROM users u
    LEFT JOIN orders o ON u.user_id = o.user_id
    GROUP BY u.user_id, u.name
),
user_product_quantities AS (
    SELECT 
        u.user_id,
        p.product_id,
        p.name AS product_name,
        SUM(oi.quantity) AS total_quantity
    FROM users u
    INNER JOIN orders o ON u.user_id = o.user_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    INNER JOIN products p ON oi.product_id = p.product_id
    GROUP BY u.user_id, p.product_id, p.name
),
ranked_products AS (
    SELECT 
        user_id,
        product_name,
        total_quantity,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY total_quantity DESC) AS rn
    FROM user_product_quantities
),
top_products_per_user AS (
    SELECT 
        user_id,
        GROUP_CONCAT(product_name || ' (' || total_quantity || ' units)', ', ') AS top_3_products
    FROM ranked_products
    WHERE rn <= 3
    GROUP BY user_id
)
SELECT 
    uos.user_id,
    uos.user_name,
    uos.number_of_orders,
    uos.total_amount_spent,
    COALESCE(tppu.top_3_products, 'No purchases') AS top_3_purchased_products
FROM user_order_summary uos
LEFT JOIN top_products_per_user tppu ON uos.user_id = tppu.user_id
ORDER BY uos.user_id;


-- Query 2: Product sales summary
-- List each product, total units sold, and total revenue

SELECT 
    p.product_id,
    p.name AS product_name,
    COALESCE(SUM(oi.quantity), 0) AS total_units_sold,
    COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_revenue
FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.product_id, p.name
ORDER BY total_revenue DESC;


-- Query 3: Category summary
-- For each category, show number of products, total orders, and total revenue

SELECT 
    c.category_id,
    c.category_name,
    COUNT(DISTINCT p.product_id) AS number_of_products,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_revenue
FROM categories c
LEFT JOIN products p ON c.category_id = p.category_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.order_id
GROUP BY c.category_id, c.category_name
ORDER BY total_revenue DESC;
