# Methodology & Limitations

## 1. Data Source & License
- **Dataset:** Brazilian E-Commerce Public Dataset by Olist
- **Source:** [Kaggle — olistbr/brazilian-ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **License:** CC BY-NC-SA 4.0 (Attribution-NonCommercial-ShareAlike 4.0 International)
- **Time Span:** `2016-09-04` to `2018-10-17` (99,441 orders)
- **Raw Data Integrity:** All 9 original CSV files are preserved unmodified in `data/raw/`.

## 2. Data Preparation & Star Schema Design
Data cleaning and transformation are implemented reproducibly in `scripts/02_prepare_data.py`, outputting 9 analysis-ready CSVs and a SQLite database (`data/processed/olist_ecommerce.db`):
- **Dimensions:** `dim_customers`, `dim_sellers`, `dim_products`, `dim_geolocation`, `dim_date`
- **Facts:** `fact_orders`, `fact_order_items`, `fact_order_payments`, `fact_order_reviews`
- **Key Transformations:**
  - Zero-padded 5-digit zip code prefixes; standardized city/state casing; mapped all 27 Brazilian states (`UF`) to 5 macro-regions (`Southeast`, `South`, `Northeast`, `Central-West`, `North`).
  - Deduplicated `olist_geolocation_dataset.csv` (1,000,163 raw rows with 261,831 exact duplicates) into 19,015 unique zip prefixes using median latitude/longitude.
  - Deduplicated `olist_order_reviews_dataset.csv` on `(review_id, order_id)`.
  - Fixed original Olist column typos (`product_name_lenght`, `product_description_lenght`) in `dim_products`.
  - Added English translations for 2 categories missing from `product_category_name_translation.csv` (`pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos`) and labeled 610 null-category products as `uncategorized`.
  - Precomputed delivery metrics (`delivery_days`, `estimated_days`, `delay_days`, `is_late_delivery`) strictly for `delivered` orders with non-null delivery timestamps.

## 3. Standardized KPI Definitions (SQL, Excel, Power BI)
- **Valid Orders:** Orders where `order_status NOT IN ('canceled', 'unavailable')` (98,207 orders).
- **Total Revenue (GMV incl. Freight):** `SUM(price + freight_value)` across valid orders (**R\$ 15,735,527.03**).
- **Cancellation Rate (%):** `Canceled Orders / Total Orders` (`625 / 99,441 = 0.63%`).
- **On-Time Delivery Rate (%):** Share of delivered orders with timestamps (`96,470`) where `order_delivered_customer_date <= order_estimated_delivery_date` (`88,644 / 96,470 = 91.89%`).

## 4. Dataset Limitations & Analytical Guardrails
1. **No Explicit Product-Return Status:** The Olist dataset does not include a reliable post-delivery product return or refund flag. Per analytical standards, **no return rate is fabricated**; cancellations are analyzed strictly using `order_status = 'canceled'`.
2. **Orders Without Items (775 orders):** Mostly `canceled`, `unavailable`, or `created` orders that never reached item assignment. They are included in `Total Orders` and `Cancellation Rate %` but naturally have `NULL` item revenue.
3. **Partial Months at Boundaries:** `2016-09`, `2016-12`, `2018-09`, and `2018-10` have sparse/partial order counts; monthly trend analyses should note boundary effects.
4. **Delivered Orders Missing Timestamps (8 orders):** Out of 96,478 `delivered` orders, 8 lack `order_delivered_customer_date` and are excluded from delivery-duration and on-time denominators (`96,470` evaluated).
5. **Anonymized Identifiers:** Seller and customer IDs are hashed; recommendations focus on operational segments and metrics rather than external identity attributes.
