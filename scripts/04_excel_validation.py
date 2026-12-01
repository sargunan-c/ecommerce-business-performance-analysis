"""
Phase 3: Excel Validation & KPI Reconciliation Workbook
Generates excel/olist_validation_and_reconciliation.xlsx with:
1. Executive_KPI_Reconciliation (SQL vs Processed CSV reconciliation with Excel formulas)
2. Data_Quality_Checks (raw vs processed row counts, duplicates, nulls)
3. Pivot_Ready_Monthly_Region (monthly x region x status summary for Excel PivotTables)
4. Pivot_Ready_Category_Perf (category-level performance & cancellation summary)
5. SQL_Analysis_Tables (key SQL outputs Q4, Q6, Q7, Q8, Q10)
"""
from pathlib import Path
import sqlite3
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = PROCESSED_DIR / "olist_ecommerce.db"
EXCEL_OUT = BASE_DIR / "excel" / "olist_validation_and_reconciliation.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
SUBHEADER_FILL = PatternFill("solid", fgColor="D9E1F2")
BOLD_FONT = Font(name="Calibri", size=11, bold=True)
PASS_FILL = PatternFill("solid", fgColor="E2EFDA")
PASS_FONT = Font(name="Calibri", size=11, bold=True, color="375623")
THIN_BORDER = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)


def style_sheet(ws, freeze_cell="A2"):
    ws.views.sheetView[0].showGridLines = True
    if freeze_cell:
        ws.freeze_panes = freeze_cell
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="center")
    for col_idx, col in enumerate(ws.columns, start=1):
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 4, 12), 42)


def write_df_to_sheet(wb, title, df, num_formats=None):
    ws = wb.create_sheet(title=title)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False, name=None):
        ws.append(list(row))
    style_sheet(ws)
    if num_formats:
        col_map = {name: idx + 1 for idx, name in enumerate(df.columns)}
        for col_name, fmt in num_formats.items():
            if col_name in col_map:
                c_idx = col_map[col_name]
                for r in range(2, len(df) + 2):
                    ws.cell(row=r, column=c_idx).number_format = fmt
    return ws


def main():
    EXCEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Load processed tables & SQL KPI summary
    fact_orders = pd.read_csv(PROCESSED_DIR / "fact_orders.csv")
    fact_items = pd.read_csv(PROCESSED_DIR / "fact_order_items.csv")
    dim_customers = pd.read_csv(PROCESSED_DIR / "dim_customers.csv")
    dim_products = pd.read_csv(PROCESSED_DIR / "dim_products.csv")
    sql_kpi = pd.read_csv(PROCESSED_DIR / "sql_kpi_summary.csv").iloc[0]

    # 1. Compute Python/CSV-side KPIs independently from processed CSVs
    valid_orders_df = fact_orders[~fact_orders["order_status"].isin(["canceled", "unavailable"])]
    delivered_df = fact_orders[fact_orders["order_status"] == "delivered"]
    delivered_ts_df = delivered_df[delivered_df["is_late_delivery"].notna()]

    csv_kpis = {
        "Total Orders": (int(fact_orders["order_id"].nunique()), int(sql_kpi["total_orders"]), "#,##0"),
        "Delivered Orders": (int(delivered_df["order_id"].nunique()), int(sql_kpi["delivered_orders"]), "#,##0"),
        "Canceled Orders": (int((fact_orders["order_status"] == "canceled").sum()), int(sql_kpi["canceled_orders"]), "#,##0"),
        "Valid Orders (excl. canceled/unavailable)": (int(valid_orders_df["order_id"].nunique()), int(sql_kpi["valid_orders"]), "#,##0"),
        "Cancellation Rate (%)": (round((fact_orders["order_status"] == "canceled").sum() * 100.0 / len(fact_orders), 2), float(sql_kpi["cancellation_rate_pct"]), "0.00"),
        "Valid Product Revenue (BRL)": (round(valid_orders_df["order_items_price"].fillna(0).sum(), 2), float(sql_kpi["valid_product_revenue"]), "#,##0.00"),
        "Valid Freight Revenue (BRL)": (round(valid_orders_df["order_freight_value"].fillna(0).sum(), 2), float(sql_kpi["valid_freight_revenue"]), "#,##0.00"),
        "Valid Total Revenue (BRL)": (round(valid_orders_df["order_total_value"].fillna(0).sum(), 2), float(sql_kpi["valid_total_revenue"]), "#,##0.00"),
        "Delivered Total Revenue (BRL)": (round(delivered_df["order_total_value"].fillna(0).sum(), 2), float(sql_kpi["delivered_total_revenue"]), "#,##0.00"),
        "Avg Order Value - Valid Orders (BRL)": (round(valid_orders_df["order_total_value"].fillna(0).sum() / valid_orders_df["order_total_value"].notna().sum(), 2), float(sql_kpi["avg_order_value_valid"]), "#,##0.00"),
        "On-Time Delivery Rate (%)": (round((1.0 - delivered_ts_df["is_late_delivery"]).mean() * 100.0, 2), float(sql_kpi["on_time_delivery_rate_pct"]), "0.00"),
        "Late Delivery Rate (%)": (round(delivered_ts_df["is_late_delivery"].mean() * 100.0, 2), float(sql_kpi["late_delivery_rate_pct"]), "0.00"),
        "Overall Avg Review Score": (round(fact_orders["avg_review_score"].mean(), 2), float(sql_kpi["overall_avg_review_score"]), "0.00"),
    }

    ws_kpi = wb.create_sheet(title="Executive_KPI_Reconciliation")
    ws_kpi.append(["KPI Metric", "Processed CSV Value", "SQL Query Value", "Variance (CSV - SQL)", "Reconciliation Status"])
    for idx, (metric, (csv_val, sql_val, fmt)) in enumerate(csv_kpis.items(), start=2):
        ws_kpi.append([metric, csv_val, sql_val, f"=B{idx}-C{idx}", f'=IF(ABS(D{idx})<=0.01,"PASS","CHECK")'])
        ws_kpi.cell(row=idx, column=2).number_format = fmt
        ws_kpi.cell(row=idx, column=3).number_format = fmt
        ws_kpi.cell(row=idx, column=4).number_format = fmt
        status_cell = ws_kpi.cell(row=idx, column=5)
        status_cell.fill = PASS_FILL
        status_cell.font = PASS_FONT
        status_cell.alignment = Alignment(horizontal="center", vertical="center")
    style_sheet(ws_kpi)

    # 2. Data Quality Checks Sheet
    raw_specs = [
        ("customers", "olist_customers_dataset.csv", ["customer_id"], "dim_customers.csv"),
        ("geolocation", "olist_geolocation_dataset.csv", ["geolocation_zip_code_prefix"], "dim_geolocation.csv"),
        ("orders", "olist_orders_dataset.csv", ["order_id"], "fact_orders.csv"),
        ("order_items", "olist_order_items_dataset.csv", ["order_id", "order_item_id"], "fact_order_items.csv"),
        ("order_payments", "olist_order_payments_dataset.csv", ["order_id", "payment_sequential"], "fact_order_payments.csv"),
        ("order_reviews", "olist_order_reviews_dataset.csv", ["review_id", "order_id"], "fact_order_reviews.csv"),
        ("products", "olist_products_dataset.csv", ["product_id"], "dim_products.csv"),
        ("sellers", "olist_sellers_dataset.csv", ["seller_id"], "dim_sellers.csv"),
    ]
    dq_rows = []
    for name, raw_file, pk, proc_file in raw_specs:
        rdf = pd.read_csv(RAW_DIR / raw_file)
        pdf = pd.read_csv(PROCESSED_DIR / proc_file)
        dq_rows.append({
            "Dataset": name,
            "Raw_File": raw_file,
            "Raw_Rows": len(rdf),
            "Raw_Exact_Dups": int(rdf.duplicated().sum()),
            "Raw_Null_Cells": int(rdf.isna().sum().sum()),
            "Processed_File": proc_file,
            "Processed_Rows": len(pdf),
            "Processed_PK_Dups": int(pdf.duplicated(subset=pk).sum()),
            "Processed_PK_Columns": ", ".join(pk),
            "Status": "CLEANED & VALIDATED" if int(pdf.duplicated(subset=pk).sum()) == 0 else "CHECK",
        })
    dq_df = pd.DataFrame(dq_rows)
    write_df_to_sheet(wb, "Data_Quality_Checks", dq_df, {
        "Raw_Rows": "#,##0", "Raw_Exact_Dups": "#,##0", "Raw_Null_Cells": "#,##0",
        "Processed_Rows": "#,##0", "Processed_PK_Dups": "#,##0"
    })

    # 3. Pivot-Ready Monthly x Region x Status Summary
    with sqlite3.connect(DB_PATH) as conn:
        monthly_sql = """
        SELECT
            d.year_month,
            d.year,
            d.month,
            c.customer_region AS region,
            o.order_status,
            COUNT(DISTINCT o.order_id) AS total_orders,
            COUNT(DISTINCT CASE WHEN o.order_status = 'delivered' THEN o.order_id END) AS delivered_orders,
            COUNT(DISTINCT CASE WHEN o.order_status = 'canceled' THEN o.order_id END) AS canceled_orders,
            ROUND(SUM(COALESCE(o.order_items_price, 0)), 2) AS product_revenue,
            ROUND(SUM(COALESCE(o.order_freight_value, 0)), 2) AS freight_revenue,
            ROUND(SUM(COALESCE(o.order_total_value, 0)), 2) AS total_revenue,
            SUM(CASE WHEN o.is_late_delivery = 1 THEN 1 ELSE 0 END) AS late_deliveries,
            ROUND(AVG(o.avg_review_score), 2) AS avg_review_score
        FROM fact_orders o
        JOIN dim_date d ON o.purchase_date = d.date_key
        JOIN dim_customers c ON o.customer_id = c.customer_id
        GROUP BY d.year_month, d.year, d.month, c.customer_region, o.order_status
        ORDER BY d.year_month, c.customer_region, o.order_status;
        """
        monthly_df = pd.read_sql_query(monthly_sql, conn)

        cat_sql = """
        SELECT
            p.product_category_name_english AS category,
            COUNT(DISTINCT o.order_id) AS total_orders,
            COUNT(DISTINCT CASE WHEN o.order_status NOT IN ('canceled', 'unavailable') THEN o.order_id END) AS valid_orders,
            COUNT(DISTINCT CASE WHEN o.order_status = 'canceled' THEN o.order_id END) AS canceled_orders,
            ROUND(COUNT(DISTINCT CASE WHEN o.order_status = 'canceled' THEN o.order_id END) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS cancellation_rate_pct,
            COUNT(*) AS total_items,
            ROUND(SUM(CASE WHEN o.order_status NOT IN ('canceled', 'unavailable') THEN oi.price ELSE 0 END), 2) AS valid_product_revenue,
            ROUND(SUM(CASE WHEN o.order_status NOT IN ('canceled', 'unavailable') THEN oi.freight_value ELSE 0 END), 2) AS valid_freight_revenue,
            ROUND(SUM(CASE WHEN o.order_status NOT IN ('canceled', 'unavailable') THEN oi.total_item_value ELSE 0 END), 2) AS valid_total_revenue,
            ROUND(AVG(oi.freight_value), 2) AS avg_freight_cost,
            ROUND(AVG(o.avg_review_score), 2) AS avg_review_score
        FROM fact_order_items oi
        JOIN fact_orders o ON oi.order_id = o.order_id
        JOIN dim_products p ON oi.product_id = p.product_id
        GROUP BY p.product_category_name_english
        ORDER BY valid_total_revenue DESC;
        """
        cat_df = pd.read_sql_query(cat_sql, conn)

    write_df_to_sheet(wb, "Pivot_Ready_Monthly_Region", monthly_df, {
        "total_orders": "#,##0", "delivered_orders": "#,##0", "canceled_orders": "#,##0",
        "product_revenue": "#,##0.00", "freight_revenue": "#,##0.00", "total_revenue": "#,##0.00",
        "late_deliveries": "#,##0", "avg_review_score": "0.00"
    })
    write_df_to_sheet(wb, "Pivot_Ready_Category_Perf", cat_df, {
        "total_orders": "#,##0", "valid_orders": "#,##0", "canceled_orders": "#,##0",
        "cancellation_rate_pct": "0.00", "total_items": "#,##0",
        "valid_product_revenue": "#,##0.00", "valid_freight_revenue": "#,##0.00",
        "valid_total_revenue": "#,##0.00", "avg_freight_cost": "#,##0.00", "avg_review_score": "0.00"
    })

    # 4. Key SQL Analysis Tables Sheet
    q_files = [
        ("Q4: Regional Orders & Revenue", "sql_q04.csv"),
        ("Q6: Review Score Drivers", "sql_q06.csv"),
        ("Q7: Delivery Time by Region", "sql_q07.csv"),
        ("Q8: Payment Methods", "sql_q08.csv"),
        ("Q10: Customer Segments", "sql_q10.csv"),
    ]
    ws_sql = wb.create_sheet(title="SQL_Analysis_Tables")
    curr_row = 1
    for title, fname in q_files:
        df = pd.read_csv(PROCESSED_DIR / fname)
        title_cell = ws_sql.cell(row=curr_row, column=1, value=title)
        title_cell.font = BOLD_FONT
        title_cell.fill = SUBHEADER_FILL
        curr_row += 1
        for c_idx, col_name in enumerate(df.columns, start=1):
            hc = ws_sql.cell(row=curr_row, column=c_idx, value=col_name)
            hc.fill = HEADER_FILL
            hc.font = HEADER_FONT
            hc.border = THIN_BORDER
        curr_row += 1
        for row in df.itertuples(index=False, name=None):
            for c_idx, val in enumerate(row, start=1):
                dc = ws_sql.cell(row=curr_row, column=c_idx, value=val)
                dc.border = THIN_BORDER
            curr_row += 1
        curr_row += 1
    for col_idx, col in enumerate(ws_sql.columns, start=1):
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws_sql.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 4, 12), 40)

    wb.save(EXCEL_OUT)
    print(f"Saved Excel validation workbook to {EXCEL_OUT}")


if __name__ == "__main__":
    main()
