-- Sales analytics in SQL — same questions as src/analysis.py
-- Table: sales(order_id, order_date, region, category, product,
--              quantity, discount, sales, profit)
-- Load data/sample_sales_clean.csv into a table named `sales` first.

-- 1. Headline KPIs: orders, revenue, profit, margin, average order value
SELECT
    COUNT(*)                                  AS orders,
    ROUND(SUM(sales), 2)                      AS revenue,
    ROUND(SUM(profit), 2)                     AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct,
    ROUND(AVG(sales), 2)                      AS avg_order_value
FROM sales;

-- 2. Revenue and profit by category (best first)
SELECT category,
       ROUND(SUM(sales), 2)  AS revenue,
       ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- 3. Revenue and profit by region
SELECT region,
       ROUND(SUM(sales), 2)  AS revenue,
       ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- 4. Top 5 products by revenue
SELECT product,
       ROUND(SUM(sales), 2) AS revenue,
       SUM(quantity)        AS units_sold
FROM sales
GROUP BY product
ORDER BY revenue DESC
LIMIT 5;

-- 5. Monthly revenue trend
--    (SQLite uses strftime, MySQL DATE_FORMAT, Postgres DATE_TRUNC)
SELECT strftime('%Y-%m', order_date) AS month,
       ROUND(SUM(sales), 2)          AS revenue
FROM sales
GROUP BY month
ORDER BY month;

-- 6. Discount effect: average profit at each discount level
SELECT discount,
       COUNT(*)                 AS orders,
       ROUND(AVG(profit), 2)    AS avg_profit
FROM sales
GROUP BY discount
ORDER BY discount;

-- 7. Window function: rank products inside each category by revenue
SELECT category, product,
       ROUND(SUM(sales), 2) AS revenue,
       RANK() OVER (
           PARTITION BY category
           ORDER BY SUM(sales) DESC
       ) AS rank_in_category
FROM sales
GROUP BY category, product
ORDER BY category, rank_in_category;

-- 8. Loss-making orders: how many, and how much loss?
SELECT COUNT(*)               AS loss_orders,
       ROUND(SUM(profit), 2)  AS total_loss
FROM sales
WHERE profit < 0;
