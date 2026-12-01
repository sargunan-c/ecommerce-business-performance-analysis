-- ============================================================================
-- Executive KPI Reconciliation Query (SQLite)
-- Standardizes exact definitions used across SQL, Excel, and Power BI DAX
-- ============================================================================

SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT CASE WHEN order_status = 'delivered' THEN order_id END) AS delivered_orders,
    COUNT(DISTINCT CASE WHEN order_status = 'canceled' THEN order_id END) AS canceled_orders,
    COUNT(DISTINCT CASE WHEN order_status NOT IN ('canceled', 'unavailable') THEN order_id END) AS valid_orders,
    ROUND(COUNT(DISTINCT CASE WHEN order_status = 'canceled' THEN order_id END) * 100.0 / COUNT(DISTINCT order_id), 2) AS cancellation_rate_pct,
    ROUND(SUM(CASE WHEN order_status NOT IN ('canceled', 'unavailable') THEN COALESCE(order_items_price, 0) ELSE 0 END), 2) AS valid_product_revenue,
    ROUND(SUM(CASE WHEN order_status NOT IN ('canceled', 'unavailable') THEN COALESCE(order_freight_value, 0) ELSE 0 END), 2) AS valid_freight_revenue,
    ROUND(SUM(CASE WHEN order_status NOT IN ('canceled', 'unavailable') THEN COALESCE(order_total_value, 0) ELSE 0 END), 2) AS valid_total_revenue,
    ROUND(SUM(CASE WHEN order_status = 'delivered' THEN COALESCE(order_total_value, 0) ELSE 0 END), 2) AS delivered_total_revenue,
    ROUND(
        SUM(CASE WHEN order_status NOT IN ('canceled', 'unavailable') THEN COALESCE(order_total_value, 0) ELSE 0 END) * 1.0
        / NULLIF(COUNT(DISTINCT CASE WHEN order_status NOT IN ('canceled', 'unavailable') AND order_total_value IS NOT NULL THEN order_id END), 0),
        2
    ) AS avg_order_value_valid,
    ROUND(AVG(CASE WHEN order_status = 'delivered' AND is_late_delivery IS NOT NULL THEN (1.0 - is_late_delivery) END) * 100.0, 2) AS on_time_delivery_rate_pct,
    ROUND(AVG(CASE WHEN order_status = 'delivered' AND is_late_delivery IS NOT NULL THEN is_late_delivery END) * 100.0, 2) AS late_delivery_rate_pct,
    ROUND(AVG(avg_review_score), 2) AS overall_avg_review_score
FROM fact_orders;
