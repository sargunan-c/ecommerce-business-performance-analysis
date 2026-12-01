-- ============================================================================
-- E-Commerce Business Performance & Operations Analysis (Olist Dataset)
-- Phase 2: 10 Business Questions (SQLite Executable SQL)
-- ============================================================================

-- Q1: Which product categories generate the highest revenue?
-- Uses: Multi-table JOIN, CTE, Aggregation, Window Function (RANK, SUM OVER)
WITH category_sales AS (
    SELECT
        p.product_category_name_english AS category,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        COUNT(*) AS total_items_sold,
        ROUND(SUM(oi.price), 2) AS product_revenue,
        ROUND(SUM(oi.freight_value), 2) AS freight_revenue,
        ROUND(SUM(oi.total_item_value), 2) AS total_revenue
    FROM fact_order_items oi
    JOIN fact_orders o ON oi.order_id = o.order_id
    JOIN dim_products p ON oi.product_id = p.product_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY p.product_category_name_english
)
SELECT
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
    category,
    total_orders,
    total_items_sold,
    product_revenue,
    freight_revenue,
    total_revenue,
    ROUND(total_revenue * 100.0 / SUM(total_revenue) OVER (), 2) AS pct_of_total_revenue
FROM category_sales
ORDER BY total_revenue DESC
LIMIT 15;


-- Q2: Which categories have the highest cancellation rates?
-- Note: Analyzes actual 'canceled' order_status (no fabricated return rates).
-- Filters to categories with >= 50 orders to avoid small-sample noise.
-- Uses: CTE, Multi-table JOIN, CASE, Aggregation, Window Function
WITH category_orders AS (
    SELECT
        p.product_category_name_english AS category,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COUNT(DISTINCT CASE WHEN o.order_status = 'canceled' THEN o.order_id END) AS canceled_orders,
        COUNT(DISTINCT CASE WHEN o.order_status = 'delivered' THEN o.order_id END) AS delivered_orders
    FROM fact_order_items oi
    JOIN fact_orders o ON oi.order_id = o.order_id
    JOIN dim_products p ON oi.product_id = p.product_id
    GROUP BY p.product_category_name_english
)
SELECT
    RANK() OVER (ORDER BY (canceled_orders * 1.0 / total_orders) DESC) AS cancel_rank,
    category,
    total_orders,
    canceled_orders,
    delivered_orders,
    ROUND(canceled_orders * 100.0 / total_orders, 2) AS cancellation_rate_pct
FROM category_orders
WHERE total_orders >= 50
ORDER BY cancellation_rate_pct DESC, canceled_orders DESC
LIMIT 15;


-- Q3: Which sellers have the highest order volumes?
-- Uses: Multi-table JOIN, CTE, Aggregation, Window Function (DENSE_RANK)
WITH seller_perf AS (
    SELECT
        s.seller_id,
        s.seller_city,
        s.seller_state,
        s.seller_region,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        COUNT(*) AS total_items_sold,
        ROUND(SUM(oi.price), 2) AS product_revenue,
        ROUND(SUM(oi.total_item_value), 2) AS total_revenue,
        ROUND(AVG(o.avg_review_score), 2) AS avg_review_score
    FROM fact_order_items oi
    JOIN fact_orders o ON oi.order_id = o.order_id
    JOIN dim_sellers s ON oi.seller_id = s.seller_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY s.seller_id, s.seller_city, s.seller_state, s.seller_region
)
SELECT
    DENSE_RANK() OVER (ORDER BY total_orders DESC) AS volume_rank,
    seller_id,
    seller_city,
    seller_state,
    seller_region,
    total_orders,
    total_items_sold,
    product_revenue,
    total_revenue,
    avg_review_score
FROM seller_perf
ORDER BY total_orders DESC, total_revenue DESC
LIMIT 15;


-- Q4: Which regions generate the most orders?
-- Uses: Multi-table JOIN, Aggregation, Window Function (SUM OVER)
SELECT
    c.customer_region AS region,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(COUNT(DISTINCT o.order_id) * 100.0 / SUM(COUNT(DISTINCT o.order_id)) OVER (), 2) AS order_share_pct,
    ROUND(SUM(COALESCE(o.order_total_value, 0)), 2) AS total_revenue,
    ROUND(AVG(o.order_total_value), 2) AS avg_order_value
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_region
ORDER BY total_orders DESC;


-- Q5: What percentage of orders are delivered late?
-- Uses: CTE, CASE, Date Calculations (julianday), Aggregation
WITH delivery_eval AS (
    SELECT
        order_id,
        order_status,
        order_delivered_customer_date,
        order_estimated_delivery_date,
        CASE
            WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1
            ELSE 0
        END AS is_late,
        julianday(order_delivered_customer_date) - julianday(order_estimated_delivery_date) AS delay_days_calc
    FROM fact_orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
)
SELECT
    COUNT(*) AS total_delivered_orders,
    SUM(is_late) AS late_orders,
    COUNT(*) - SUM(is_late) AS on_time_orders,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) AS late_delivery_pct,
    ROUND((COUNT(*) - SUM(is_late)) * 100.0 / COUNT(*), 2) AS on_time_delivery_pct,
    ROUND(AVG(CASE WHEN is_late = 1 THEN delay_days_calc END), 2) AS avg_days_late_when_late
FROM delivery_eval;


-- Q6: Which factors correlate with low customer review scores?
-- Compares low reviews (1-2 stars) vs high reviews (4-5 stars) across delivery timeliness,
-- delivery duration, freight share, item count, and seller/customer region match.
-- Uses: CTE, Multi-table JOIN, CASE, Aggregation
WITH order_review_factors AS (
    SELECT
        o.order_id,
        r.review_score,
        CASE
            WHEN r.review_score <= 2 THEN 'Low (1-2)'
            WHEN r.review_score = 3 THEN 'Neutral (3)'
            ELSE 'High (4-5)'
        END AS score_bucket,
        o.is_late_delivery,
        o.delivery_days,
        o.order_item_count,
        o.order_items_price,
        o.order_freight_value,
        CASE
            WHEN o.order_total_value > 0 THEN o.order_freight_value * 100.0 / o.order_total_value
            ELSE NULL
        END AS freight_share_pct
    FROM fact_orders o
    JOIN fact_order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
)
SELECT
    score_bucket,
    COUNT(*) AS review_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(is_late_delivery) * 100.0, 2) AS late_delivery_rate_pct,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    ROUND(AVG(freight_share_pct), 2) AS avg_freight_share_pct,
    ROUND(AVG(order_item_count), 2) AS avg_items_per_order,
    ROUND(AVG(order_items_price), 2) AS avg_order_price
FROM order_review_factors
GROUP BY score_bucket
ORDER BY
    CASE score_bucket
        WHEN 'Low (1-2)' THEN 1
        WHEN 'Neutral (3)' THEN 2
        ELSE 3
    END;


-- Q7: What is average delivery time by region?
-- Uses: Multi-table JOIN, Date Calculations (julianday), Aggregation, Window Function
SELECT
    c.customer_region AS region,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)), 2) AS avg_actual_delivery_days,
    ROUND(AVG(julianday(o.order_estimated_delivery_date) - julianday(o.order_purchase_timestamp)), 2) AS avg_estimated_days,
    ROUND(AVG(o.is_late_delivery) * 100.0, 2) AS late_delivery_pct,
    RANK() OVER (ORDER BY AVG(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)) ASC) AS speed_rank
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_region
ORDER BY avg_actual_delivery_days ASC;


-- Q8: Which payment methods are most popular?
-- Uses: Aggregation, Window Function, CASE
SELECT
    payment_type,
    COUNT(*) AS payment_transactions,
    COUNT(DISTINCT order_id) AS distinct_orders,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS transaction_share_pct,
    ROUND(SUM(payment_value), 2) AS total_payment_value,
    ROUND(SUM(payment_value) * 100.0 / SUM(SUM(payment_value)) OVER (), 2) AS value_share_pct,
    ROUND(AVG(payment_value), 2) AS avg_payment_value,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM fact_order_payments
GROUP BY payment_type
ORDER BY payment_transactions DESC;


-- Q9: How does freight cost vary by product category?
-- Filters to categories with >= 100 items sold for statistical stability.
-- Uses: Multi-table JOIN, CTE, Aggregation, Window Function
WITH category_freight AS (
    SELECT
        p.product_category_name_english AS category,
        COUNT(*) AS items_sold,
        ROUND(AVG(oi.price), 2) AS avg_item_price,
        ROUND(AVG(oi.freight_value), 2) AS avg_freight_cost,
        ROUND(MIN(oi.freight_value), 2) AS min_freight_cost,
        ROUND(MAX(oi.freight_value), 2) AS max_freight_cost,
        ROUND(AVG(CASE WHEN oi.price > 0 THEN oi.freight_value * 100.0 / oi.price END), 2) AS avg_freight_to_price_pct
    FROM fact_order_items oi
    JOIN dim_products p ON oi.product_id = p.product_id
    GROUP BY p.product_category_name_english
    HAVING COUNT(*) >= 100
)
SELECT
    RANK() OVER (ORDER BY avg_freight_cost DESC) AS freight_rank,
    category,
    items_sold,
    avg_item_price,
    avg_freight_cost,
    min_freight_cost,
    max_freight_cost,
    avg_freight_to_price_pct
FROM category_freight
ORDER BY avg_freight_cost DESC
LIMIT 15;


-- Q10: Which customer segments contribute most to revenue?
-- Segments unique customers by purchase frequency and spend tier (RFM-style value & frequency segmentation).
-- Uses: CTEs, Subqueries, CASE, Aggregation, Window Functions
WITH customer_metrics AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(SUM(COALESCE(o.order_total_value, 0)), 2) AS total_spend
    FROM fact_orders o
    JOIN dim_customers c ON o.customer_id = c.customer_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY c.customer_unique_id
),
segmented_customers AS (
    SELECT
        customer_unique_id,
        order_count,
        total_spend,
        CASE
            WHEN order_count >= 2 AND total_spend >= 300 THEN 'Repeat High-Value'
            WHEN order_count >= 2 THEN 'Repeat Standard'
            WHEN total_spend >= 300 THEN 'One-Time High-Value (>=300 BRL)'
            WHEN total_spend >= 100 THEN 'One-Time Mid-Value (100-299 BRL)'
            ELSE 'One-Time Low-Value (<100 BRL)'
        END AS customer_segment
    FROM customer_metrics
)
SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct,
    SUM(order_count) AS total_orders,
    ROUND(SUM(total_spend), 2) AS segment_revenue,
    ROUND(SUM(total_spend) * 100.0 / SUM(SUM(total_spend)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(total_spend), 2) AS avg_customer_ltv
FROM segmented_customers
GROUP BY customer_segment
ORDER BY segment_revenue DESC;
