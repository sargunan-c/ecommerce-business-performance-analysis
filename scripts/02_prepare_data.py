"""
Phase 1: Data Preparation & Cleaning Pipeline
- Reads raw CSVs from data/raw/ without modifying them.
- Standardizes data types, fixes category translations, maps Brazilian states to macro-regions.
- Deduplicates geolocation by zip_code_prefix and reviews by (review_id, order_id).
- Builds analysis-ready star-schema CSVs in data/processed/ and SQLite DB in data/processed/olist_ecommerce.db.
"""
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = PROCESSED_DIR / "olist_ecommerce.db"

BRAZIL_REGIONS = {
    "SP": "Southeast", "RJ": "Southeast", "MG": "Southeast", "ES": "Southeast",
    "PR": "South", "SC": "South", "RS": "South",
    "BA": "Northeast", "PE": "Northeast", "CE": "Northeast", "MA": "Northeast",
    "PB": "Northeast", "RN": "Northeast", "AL": "Northeast", "PI": "Northeast", "SE": "Northeast",
    "DF": "Central-West", "GO": "Central-West", "MT": "Central-West", "MS": "Central-West",
    "AM": "North", "PA": "North", "RO": "North", "TO": "North", "AC": "North", "AP": "North", "RR": "North",
}

EXTRA_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparers",
    "uncategorized": "uncategorized",
}


def build_dim_date(start_date: str = "2016-09-01", end_date: str = "2018-12-31") -> pd.DataFrame:
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    return pd.DataFrame({
        "date_key": dates.strftime("%Y-%m-%d"),
        "date": dates.date,
        "year": dates.year,
        "quarter": dates.quarter,
        "year_quarter": dates.year.astype(str) + "-Q" + dates.quarter.astype(str),
        "month": dates.month,
        "month_name": dates.strftime("%B"),
        "month_short": dates.strftime("%b"),
        "year_month": dates.strftime("%Y-%m"),
        "week_of_year": dates.isocalendar().week.astype(int),
        "day_of_week": dates.dayofweek + 1,  # 1=Mon .. 7=Sun
        "day_name": dates.strftime("%A"),
        "is_weekend": (dates.dayofweek >= 5).astype(int),
    })


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load raw datasets
    customers = pd.read_csv(RAW_DIR / "olist_customers_dataset.csv")
    sellers = pd.read_csv(RAW_DIR / "olist_sellers_dataset.csv")
    products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
    cat_trans = pd.read_csv(RAW_DIR / "product_category_name_translation.csv")
    orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
    order_items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
    order_payments = pd.read_csv(RAW_DIR / "olist_order_payments_dataset.csv")
    order_reviews = pd.read_csv(RAW_DIR / "olist_order_reviews_dataset.csv")
    geolocation = pd.read_csv(RAW_DIR / "olist_geolocation_dataset.csv")

    # 2. Clean dim_customers
    dim_customers = customers.copy()
    dim_customers["customer_zip_code_prefix"] = dim_customers["customer_zip_code_prefix"].astype(str).str.zfill(5)
    dim_customers["customer_city"] = dim_customers["customer_city"].str.strip().str.title()
    dim_customers["customer_state"] = dim_customers["customer_state"].str.strip().str.upper()
    dim_customers["customer_region"] = dim_customers["customer_state"].map(BRAZIL_REGIONS).fillna("Other")

    # 3. Clean dim_sellers
    dim_sellers = sellers.copy()
    dim_sellers["seller_zip_code_prefix"] = dim_sellers["seller_zip_code_prefix"].astype(str).str.zfill(5)
    dim_sellers["seller_city"] = dim_sellers["seller_city"].str.strip().str.title()
    dim_sellers["seller_state"] = dim_sellers["seller_state"].str.strip().str.upper()
    dim_sellers["seller_region"] = dim_sellers["seller_state"].map(BRAZIL_REGIONS).fillna("Other")

    # 4. Clean dim_products
    trans_map = dict(zip(cat_trans["product_category_name"], cat_trans["product_category_name_english"]))
    trans_map.update(EXTRA_TRANSLATIONS)

    dim_products = products.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    }).copy()
    dim_products["product_category_name"] = dim_products["product_category_name"].fillna("uncategorized")
    dim_products["product_category_name_english"] = (
        dim_products["product_category_name"].map(trans_map).fillna(dim_products["product_category_name"])
    )

    # 5. Clean dim_geolocation (aggregate by zip_code_prefix)
    geo = geolocation.copy()
    geo["geolocation_zip_code_prefix"] = geo["geolocation_zip_code_prefix"].astype(str).str.zfill(5)
    geo["geolocation_city"] = geo["geolocation_city"].str.strip().str.title()
    geo["geolocation_state"] = geo["geolocation_state"].str.strip().str.upper()
    dim_geolocation = (
        geo.groupby("geolocation_zip_code_prefix", as_index=False)
        .agg(
            geolocation_lat=("geolocation_lat", "median"),
            geolocation_lng=("geolocation_lng", "median"),
            geolocation_city=("geolocation_city", "first"),
            geolocation_state=("geolocation_state", "first"),
        )
    )
    dim_geolocation["geolocation_region"] = dim_geolocation["geolocation_state"].map(BRAZIL_REGIONS).fillna("Other")

    # 6. Clean fact_order_items
    fact_order_items = order_items.copy()
    fact_order_items["shipping_limit_date"] = pd.to_datetime(fact_order_items["shipping_limit_date"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    fact_order_items["total_item_value"] = (fact_order_items["price"] + fact_order_items["freight_value"]).round(2)

    # 7. Clean fact_order_payments
    fact_order_payments = order_payments.copy()
    fact_order_payments["payment_type"] = fact_order_payments["payment_type"].str.strip().str.lower()

    # 8. Clean fact_order_reviews
    fact_order_reviews = order_reviews.drop_duplicates(subset=["review_id", "order_id"]).copy()
    fact_order_reviews["has_comment"] = (
        fact_order_reviews["review_comment_title"].notna() | fact_order_reviews["review_comment_message"].notna()
    ).astype(int)
    fact_order_reviews["review_creation_date"] = pd.to_datetime(fact_order_reviews["review_creation_date"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    fact_order_reviews["review_answer_timestamp"] = pd.to_datetime(fact_order_reviews["review_answer_timestamp"]).dt.strftime("%Y-%m-%d %H:%M:%S")

    # 9. Clean & enrich fact_orders
    fo = orders.copy()
    ts_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in ts_cols:
        fo[col] = pd.to_datetime(fo[col], errors="coerce")

    fo["purchase_date"] = fo["order_purchase_timestamp"].dt.strftime("%Y-%m-%d")
    fo["is_delivered"] = (fo["order_status"] == "delivered").astype(int)
    fo["is_canceled"] = (fo["order_status"] == "canceled").astype(int)

    # Delivery metrics (only meaningful when delivered_customer_date is present)
    delivered_mask = (fo["order_status"] == "delivered") & fo["order_delivered_customer_date"].notna()
    fo["delivery_days"] = np.where(
        delivered_mask,
        (fo["order_delivered_customer_date"] - fo["order_purchase_timestamp"]).dt.total_seconds() / 86400.0,
        np.nan,
    ).round(2)
    fo["estimated_days"] = (
        (fo["order_estimated_delivery_date"] - fo["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    ).round(2)
    fo["delay_days"] = np.where(
        delivered_mask,
        (fo["order_delivered_customer_date"] - fo["order_estimated_delivery_date"]).dt.total_seconds() / 86400.0,
        np.nan,
    ).round(2)
    fo["is_late_delivery"] = np.where(
        delivered_mask,
        (fo["order_delivered_customer_date"] > fo["order_estimated_delivery_date"]).astype(float),
        np.nan,
    )

    # Aggregate order items, payments, reviews onto fact_orders for clean BI & reconciliation
    item_agg = fact_order_items.groupby("order_id", as_index=False).agg(
        order_item_count=("order_item_id", "count"),
        order_items_price=("price", "sum"),
        order_freight_value=("freight_value", "sum"),
        order_total_value=("total_item_value", "sum"),
    )
    pay_agg = fact_order_payments.sort_values(["order_id", "payment_sequential"]).groupby("order_id", as_index=False).agg(
        order_payment_value=("payment_value", "sum"),
        primary_payment_type=("payment_type", "first"),
        max_installments=("payment_installments", "max"),
    )
    rev_agg = fact_order_reviews.groupby("order_id", as_index=False).agg(
        avg_review_score=("review_score", "mean"),
    )

    fo = fo.merge(item_agg, on="order_id", how="left")
    fo = fo.merge(pay_agg, on="order_id", how="left")
    fo = fo.merge(rev_agg, on="order_id", how="left")

    for col in ts_cols:
        fo[col] = fo[col].dt.strftime("%Y-%m-%d %H:%M:%S")

    fact_orders = fo
    dim_date = build_dim_date()

    # 10. Export processed CSVs
    tables = {
        "dim_customers": dim_customers,
        "dim_sellers": dim_sellers,
        "dim_products": dim_products,
        "dim_geolocation": dim_geolocation,
        "dim_date": dim_date,
        "fact_orders": fact_orders,
        "fact_order_items": fact_order_items,
        "fact_order_payments": fact_order_payments,
        "fact_order_reviews": fact_order_reviews,
    }

    for name, df in tables.items():
        out_csv = PROCESSED_DIR / f"{name}.csv"
        df.to_csv(out_csv, index=False)
        print(f"Exported {name}: {len(df):,} rows -> {out_csv.name}")

    # 11. Build SQLite database with indexes
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, index=False, if_exists="replace")

        indexes = [
            "CREATE UNIQUE INDEX idx_dim_customers_id ON dim_customers(customer_id);",
            "CREATE UNIQUE INDEX idx_dim_sellers_id ON dim_sellers(seller_id);",
            "CREATE UNIQUE INDEX idx_dim_products_id ON dim_products(product_id);",
            "CREATE UNIQUE INDEX idx_dim_date_key ON dim_date(date_key);",
            "CREATE UNIQUE INDEX idx_fact_orders_id ON fact_orders(order_id);",
            "CREATE INDEX idx_fact_orders_customer ON fact_orders(customer_id);",
            "CREATE INDEX idx_fact_orders_purchase_date ON fact_orders(purchase_date);",
            "CREATE INDEX idx_fact_orders_status ON fact_orders(order_status);",
            "CREATE INDEX idx_fact_order_items_order ON fact_order_items(order_id);",
            "CREATE INDEX idx_fact_order_items_product ON fact_order_items(product_id);",
            "CREATE INDEX idx_fact_order_items_seller ON fact_order_items(seller_id);",
            "CREATE INDEX idx_fact_order_payments_order ON fact_order_payments(order_id);",
            "CREATE INDEX idx_fact_order_reviews_order ON fact_order_reviews(order_id);",
            "CREATE INDEX idx_dim_customers_unique ON dim_customers(customer_unique_id);",
            "CREATE INDEX idx_dim_customers_state ON dim_customers(customer_state);",
            "CREATE INDEX idx_dim_products_cat ON dim_products(product_category_name_english);",
        ]
        for idx_sql in indexes:
            conn.execute(idx_sql)
        conn.commit()

    print(f"\nSQLite database created at: {DB_PATH}")


if __name__ == "__main__":
    main()
