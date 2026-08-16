-- Pre-built business analytical queries
-- Replace {table} with the actual table name before execution

-- Top products by revenue
SELECT product_name AS product, ROUND(SUM(sales), 2) AS total_revenue
FROM {table}
GROUP BY product_name
ORDER BY total_revenue DESC;

-- Revenue by category
SELECT category, ROUND(SUM(sales), 2) AS total_revenue
FROM {table}
GROUP BY category
ORDER BY total_revenue DESC;

-- Monthly revenue trend
SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(sales), 2) AS total_revenue
FROM {table}
WHERE order_date IS NOT NULL
GROUP BY month
ORDER BY month;

-- Top customers
SELECT customer_id AS customer, ROUND(SUM(sales), 2) AS total_revenue
FROM {table}
GROUP BY customer_id
ORDER BY total_revenue DESC
LIMIT 20;

-- Revenue by region
SELECT region, ROUND(SUM(sales), 2) AS total_revenue
FROM {table}
GROUP BY region
ORDER BY total_revenue DESC;
