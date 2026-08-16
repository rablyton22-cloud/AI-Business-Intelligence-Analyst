-- Pre-built views for dashboard performance
-- These are reference queries; actual views are created dynamically

-- Monthly revenue aggregation
CREATE VIEW IF NOT EXISTS monthly_revenue AS
SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(sales), 2) AS total_revenue
FROM sales_data
WHERE order_date IS NOT NULL
GROUP BY month;

-- Top products summary
CREATE VIEW IF NOT EXISTS top_products AS
SELECT product_name, ROUND(SUM(sales), 2) AS total_revenue, SUM(quantity) AS total_quantity
FROM sales_data
GROUP BY product_name
ORDER BY total_revenue DESC;

-- Regional summary
CREATE VIEW IF NOT EXISTS regional_summary AS
SELECT region, ROUND(SUM(sales), 2) AS total_revenue, COUNT(DISTINCT customer_id) AS customer_count
FROM sales_data
GROUP BY region;
