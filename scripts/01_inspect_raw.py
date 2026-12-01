"""
Inspect raw Olist Brazilian E-Commerce CSV files:
- Row counts, column names, inferred dtypes
- Null counts per column
- Duplicate checks on candidate primary keys
- Foreign key relationship checks
- Order status distribution & date range
"""
from pathlib import Path
import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

FILES = {
    "customers": ("olist_customers_dataset.csv", ["customer_id"]),
    "geolocation": ("olist_geolocation_dataset.csv", None),
    "orders": ("olist_orders_dataset.csv", ["order_id"]),
    "order_items": ("olist_order_items_dataset.csv", ["order_id", "order_item_id"]),
    "order_payments": ("olist_order_payments_dataset.csv", ["order_id", "payment_sequential"]),
    "order_reviews": ("olist_order_reviews_dataset.csv", ["review_id"]),
    "products": ("olist_products_dataset.csv", ["product_id"]),
    "sellers": ("olist_sellers_dataset.csv", ["seller_id"]),
    "category_translation": ("product_category_name_translation.csv", ["product_category_name"]),
}


def main():
    dfs = {}
    print("=" * 80)
    print("RAW DATASET SCHEMA & QUALITY INSPECTION")
    print("=" * 80)

    for name, (fname, pk) in FILES.items():
        path = RAW_DIR / fname
        df = pd.read_csv(path)
        dfs[name] = df
        exact_dups = int(df.duplicated().sum())
        pk_dups = int(df.duplicated(subset=pk).sum()) if pk else None
        print(f"\n[{name}] ({fname})")
        print(f"  Rows: {len(df):,} | Cols: {len(df.columns)} | Exact Row Dups: {exact_dups:,} | PK Dups ({pk}): {pk_dups}")
        nulls = df.isna().sum()
        for col in df.columns:
            n_null = int(nulls[col])
            pct = (n_null / len(df) * 100) if len(df) else 0.0
            print(f"    - {col}: {df[col].dtype} | nulls={n_null:,} ({pct:.2f}%) | nunique={df[col].nunique(dropna=True):,}")

    print("\n" + "=" * 80)
    print("ORDER STATUS DISTRIBUTION")
    print("=" * 80)
    print(dfs["orders"]["order_status"].value_counts(dropna=False).to_string())

    print("\n" + "=" * 80)
    print("ORDER DATE RANGE")
    print("=" * 80)
    ts = pd.to_datetime(dfs["orders"]["order_purchase_timestamp"])
    print(f"  Min purchase timestamp: {ts.min()}")
    print(f"  Max purchase timestamp: {ts.max()}")

    print("\n" + "=" * 80)
    print("FOREIGN KEY INTEGRITY CHECKS")
    print("=" * 80)
    orders = dfs["orders"]
    customers = dfs["customers"]
    items = dfs["order_items"]
    payments = dfs["order_payments"]
    reviews = dfs["order_reviews"]
    products = dfs["products"]
    sellers = dfs["sellers"]
    trans = dfs["category_translation"]

    checks = [
        ("orders.customer_id -> customers.customer_id",
         ~orders["customer_id"].isin(customers["customer_id"])),
        ("order_items.order_id -> orders.order_id",
         ~items["order_id"].isin(orders["order_id"])),
        ("order_items.product_id -> products.product_id",
         ~items["product_id"].isin(products["product_id"])),
        ("order_items.seller_id -> sellers.seller_id",
         ~items["seller_id"].isin(sellers["seller_id"])),
        ("order_payments.order_id -> orders.order_id",
         ~payments["order_id"].isin(orders["order_id"])),
        ("order_reviews.order_id -> orders.order_id",
         ~reviews["order_id"].isin(orders["order_id"])),
        ("products.product_category_name -> category_translation.product_category_name",
         products["product_category_name"].notna() & ~products["product_category_name"].isin(trans["product_category_name"])),
    ]
    for label, mask in checks:
        print(f"  {label}: {int(mask.sum()):,} orphan rows")

    # Check orders without items, payments, reviews
    print("\n  Orders without order_items:", int((~orders["order_id"].isin(items["order_id"])).sum()))
    print("  Orders without order_payments:", int((~orders["order_id"].isin(payments["order_id"])).sum()))
    print("  Orders without order_reviews:", int((~orders["order_id"].isin(reviews["order_id"])).sum()))
    print("  Reviews with duplicate review_id:", int(reviews.duplicated(subset=["review_id"]).sum()))
    print("  Reviews with duplicate order_id:", int(reviews.duplicated(subset=["order_id"]).sum()))


if __name__ == "__main__":
    main()
