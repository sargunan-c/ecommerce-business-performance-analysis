"""
Phase 4: Generate Power BI Project (.pbip) with TMDL Semantic Model & PBIR Report
Creates:
- powerbi/olist_ecommerce.pbip
- powerbi/olist_ecommerce.SemanticModel/ (TMDL model, relationships, M partitions, DAX measures)
- powerbi/olist_ecommerce.Report/ (3-page interactive report definition)
"""
from pathlib import Path
import json
import uuid

BASE_DIR = Path(__file__).resolve().parent.parent
PBI_DIR = BASE_DIR / "powerbi"
PROCESSED_DIR = str((BASE_DIR / "data" / "processed").resolve())

SM_DIR = PBI_DIR / "olist_ecommerce.SemanticModel"
DEF_DIR = SM_DIR / "definition"
TABLES_DIR = DEF_DIR / "tables"
REP_DIR = PBI_DIR / "olist_ecommerce.Report"


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_json(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")


def make_table_tmdl(name: str, columns: list[tuple[str, str, str | None]], csv_filename: str, is_date: bool = False) -> str:
    lines = [f"table {name}"]
    if is_date:
        lines.append("\tdataCategory: Time")
    lines.append("")
    for col_name, dtype, fmt in columns:
        lines.append(f"\tcolumn {col_name}")
        lines.append(f"\t\tdataType: {dtype}")
        if is_date and col_name == "date":
            lines.append("\t\tisKey")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tsummarizeBy: {'none' if dtype in ('string', 'dateTime') else 'sum'}")
        lines.append(f"\t\tsourceColumn: {col_name}")
        lines.append("")

    # M Partition using DataFolder parameter with explicit en-US types
    m_type_map = {
        "string": "type text",
        "int64": "Int64.Type",
        "double": "type number",
        "dateTime": "type datetime",
    }
    type_pairs = []
    for col_name, dtype, _ in columns:
        m_type = "type date" if (is_date and col_name == "date") else m_type_map[dtype]
        type_pairs.append(f'{{"{col_name}", {m_type}}}')
    types_str = ", ".join(type_pairs)

    lines.extend([
        f"\tpartition {name} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f'\t\t\t\tSource = Csv.Document(File.Contents(DataFolder & "\\{csv_filename}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t\t#"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
        f'\t\t\t\t#"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{{types_str}}}, "en-US")',
        "\t\t\tin",
        '\t\t\t\t#"Changed Type"',
    ])
    return "\n".join(lines)


def build_measures_tmdl() -> str:
    measures = [
        ("Total Orders", "DISTINCTCOUNT(fact_orders[order_id])", "#,##0"),
        ("Delivered Orders", 'CALCULATE([Total Orders], fact_orders[order_status] = "delivered")', "#,##0"),
        ("Canceled Orders", 'CALCULATE([Total Orders], fact_orders[order_status] = "canceled")', "#,##0"),
        ("Valid Orders", 'CALCULATE([Total Orders], NOT(fact_orders[order_status] IN {"canceled", "unavailable"}))', "#,##0"),
        ("Cancellation Rate %", "DIVIDE([Canceled Orders], [Total Orders], 0)", "0.00%"),
        ("Total Items Sold", 'CALCULATE(COUNTROWS(fact_order_items), NOT(fact_orders[order_status] IN {"canceled", "unavailable"}))', "#,##0"),
        ("Unique Customers", "DISTINCTCOUNT(dim_customers[customer_unique_id])", "#,##0"),
        ("Valid Product Revenue", 'CALCULATE(SUM(fact_order_items[price]), NOT(fact_orders[order_status] IN {"canceled", "unavailable"}))', "R$ #,##0.00"),
        ("Valid Freight Revenue", 'CALCULATE(SUM(fact_order_items[freight_value]), NOT(fact_orders[order_status] IN {"canceled", "unavailable"}))', "R$ #,##0.00"),
        ("Total Revenue", 'CALCULATE(SUM(fact_order_items[total_item_value]), NOT(fact_orders[order_status] IN {"canceled", "unavailable"}))', "R$ #,##0.00"),
        ("Delivered Total Revenue", 'CALCULATE(SUM(fact_order_items[total_item_value]), fact_orders[order_status] = "delivered")', "R$ #,##0.00"),
        ("Average Order Value", 'DIVIDE([Total Revenue], CALCULATE(DISTINCTCOUNT(fact_orders[order_id]), NOT(fact_orders[order_status] IN {"canceled", "unavailable"}), NOT(ISBLANK(fact_orders[order_total_value]))), 0)', "R$ #,##0.00"),
        ("Avg Freight Cost per Item", "AVERAGE(fact_order_items[freight_value])", "R$ #,##0.00"),
        ("Freight Share of Revenue %", "DIVIDE([Valid Freight Revenue], [Total Revenue], 0)", "0.00%"),
        ("Delivered Orders with Timestamp", 'CALCULATE([Total Orders], fact_orders[order_status] = "delivered", NOT(ISBLANK(fact_orders[is_late_delivery])))', "#,##0"),
        ("Late Deliveries", 'CALCULATE([Total Orders], fact_orders[order_status] = "delivered", fact_orders[is_late_delivery] = 1)', "#,##0"),
        ("On-Time Deliveries", "[Delivered Orders with Timestamp] - [Late Deliveries]", "#,##0"),
        ("Late Delivery Rate %", "DIVIDE([Late Deliveries], [Delivered Orders with Timestamp], 0)", "0.00%"),
        ("On-Time Delivery Rate %", "DIVIDE([On-Time Deliveries], [Delivered Orders with Timestamp], 0)", "0.00%"),
        ("Avg Delivery Days", 'CALCULATE(AVERAGE(fact_orders[delivery_days]), fact_orders[order_status] = "delivered")', "0.00"),
        ("Avg Estimated Delivery Days", 'CALCULATE(AVERAGE(fact_orders[estimated_days]), fact_orders[order_status] = "delivered")', "0.00"),
        ("Avg Delay Days (When Late)", 'CALCULATE(AVERAGE(fact_orders[delay_days]), fact_orders[order_status] = "delivered", fact_orders[is_late_delivery] = 1)', "0.00"),
        ("Avg Review Score", "AVERAGE(fact_order_reviews[review_score])", "0.00"),
        ("Total Reviews", "COUNTROWS(fact_order_reviews)", "#,##0"),
        ("Low Review Share % (1-2 Stars)", "DIVIDE(CALCULATE([Total Reviews], fact_order_reviews[review_score] <= 2), [Total Reviews], 0)", "0.00%"),
        ("High Review Share % (4-5 Stars)", "DIVIDE(CALCULATE([Total Reviews], fact_order_reviews[review_score] >= 4), [Total Reviews], 0)", "0.00%"),
        ("Revenue MoM Growth %", "VAR PrevMonthRev = CALCULATE([Total Revenue], DATEADD(dim_date[date], -1, MONTH)) RETURN DIVIDE([Total Revenue] - PrevMonthRev, PrevMonthRev, BLANK())", "0.00%"),
        ("Orders MoM Growth %", "VAR PrevMonthOrders = CALCULATE([Total Orders], DATEADD(dim_date[date], -1, MONTH)) RETURN DIVIDE([Total Orders] - PrevMonthOrders, PrevMonthOrders, BLANK())", "0.00%"),
    ]
    lines = ["table _Measures", ""]
    for m_name, expr, fmt in measures:
        lines.append(f"\tmeasure '{m_name}' = {expr}")
        lines.append(f"\t\tformatString: {fmt}")
        lines.append("")
    lines.extend([
        "\tcolumn Value",
        "\t\tdataType: int64",
        "\t\tisHidden",
        "\t\tsourceColumn: Value",
        "",
        "\tpartition _Measures = calculated",
        "\t\tmode: import",
        '\t\tsource = ROW("Value", 1)',
    ])
    return "\n".join(lines)


def make_visual(x, y, w, h, vtype, title, projections, order_by=None, extra_cfg=None):
    # Build prototypeQuery (Version 2) so Power BI Desktop binds all fields in projections
    alias_map = {}
    from_list = []
    select_list = []
    seen_refs = set()
    formatted_projections = {}

    for bucket, refs in projections.items():
        formatted_projections[bucket] = []
        for ref in refs:
            qref = ref["queryRef"]
            table, prop = qref.split(".", 1)
            formatted_projections[bucket].append({"queryRef": qref, "active": True})
            if qref in seen_refs:
                continue
            seen_refs.add(qref)
            if table not in alias_map:
                alias = f"t{len(alias_map) + 1}"
                alias_map[table] = alias
                from_list.append({"Name": alias, "Entity": table, "Type": 0})
            else:
                alias = alias_map[table]

            kind = "Measure" if table == "_Measures" else "Column"
            select_list.append({
                kind: {
                    "Expression": {"SourceRef": {"Source": alias}},
                    "Property": prop,
                },
                "Name": qref,
                "NativeReferenceName": prop,
            })

    proto_query = {
        "Version": 2,
        "From": from_list,
        "Select": select_list,
    }
    if order_by:
        ob_table, ob_prop = order_by["queryRef"].split(".", 1)
        ob_kind = "Measure" if ob_table == "_Measures" else "Column"
        proto_query["OrderBy"] = [{
            "Direction": order_by.get("direction", 2),  # 1=Asc, 2=Desc
            "Expression": {
                ob_kind: {
                    "Expression": {"SourceRef": {"Source": alias_map[ob_table]}},
                    "Property": ob_prop,
                }
            },
        }]

    cfg = {
        "name": uuid.uuid4().hex[:16],
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": 0}}],
        "singleVisual": {
            "visualType": vtype,
            "projections": formatted_projections,
            "prototypeQuery": proto_query,
            "drillFilterOtherVisuals": True,
            "vcObjects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}}}]
            },
        },
    }
    if extra_cfg:
        cfg["singleVisual"].update(extra_cfg)
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg)}


def col_ref(table, prop):
    return {"queryRef": f"{table}.{prop}"}


def main():
    # 1. .pbip file
    write_json(PBI_DIR / "olist_ecommerce.pbip", {
        "version": "1.0",
        "artifacts": [{"report": {"path": "olist_ecommerce.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })

    # 2. SemanticModel metadata
    write_json(SM_DIR / "definition.pbism", {"version": "4.0", "settings": {}})

    write_text(DEF_DIR / "database.tmdl", """
database
\tcompatibilityLevel: 1567
""")

    write_text(DEF_DIR / "expressions.tmdl", f"""
expression DataFolder = "{PROCESSED_DIR}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
""")

    write_text(DEF_DIR / "model.tmdl", """
model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdefaultMode: import

ref table dim_date
ref table dim_customers
ref table dim_sellers
ref table dim_products
ref table fact_orders
ref table fact_order_items
ref table fact_order_payments
ref table fact_order_reviews
ref table _Measures
""")

    write_text(DEF_DIR / "relationships.tmdl", """
relationship fact_orders_to_dim_date
\tfromColumn: fact_orders.purchase_date
\ttoColumn: dim_date.date_key

relationship fact_orders_to_dim_customers
\tfromColumn: fact_orders.customer_id
\ttoColumn: dim_customers.customer_id

relationship fact_order_items_to_fact_orders
\tcrossFilteringBehavior: bothDirections
\tfromColumn: fact_order_items.order_id
\ttoColumn: fact_orders.order_id

relationship fact_order_items_to_dim_products
\tfromColumn: fact_order_items.product_id
\ttoColumn: dim_products.product_id

relationship fact_order_items_to_dim_sellers
\tfromColumn: fact_order_items.seller_id
\ttoColumn: dim_sellers.seller_id

relationship fact_order_payments_to_fact_orders
\tcrossFilteringBehavior: bothDirections
\tfromColumn: fact_order_payments.order_id
\ttoColumn: fact_orders.order_id

relationship fact_order_reviews_to_fact_orders
\tcrossFilteringBehavior: bothDirections
\tfromColumn: fact_order_reviews.order_id
\ttoColumn: fact_orders.order_id
""")

    # 3. Table TMDL files
    tables_spec = [
        ("dim_date", "dim_date.csv", True, [
            ("date_key", "string", None),
            ("date", "dateTime", "Short Date"),
            ("year", "int64", "0"),
            ("quarter", "int64", "0"),
            ("year_quarter", "string", None),
            ("month", "int64", "0"),
            ("month_name", "string", None),
            ("month_short", "string", None),
            ("year_month", "string", None),
            ("week_of_year", "int64", "0"),
            ("day_of_week", "int64", "0"),
            ("day_name", "string", None),
            ("is_weekend", "int64", "0"),
        ]),
        ("dim_customers", "dim_customers.csv", False, [
            ("customer_id", "string", None),
            ("customer_unique_id", "string", None),
            ("customer_zip_code_prefix", "string", None),
            ("customer_city", "string", None),
            ("customer_state", "string", None),
            ("customer_region", "string", None),
        ]),
        ("dim_sellers", "dim_sellers.csv", False, [
            ("seller_id", "string", None),
            ("seller_zip_code_prefix", "string", None),
            ("seller_city", "string", None),
            ("seller_state", "string", None),
            ("seller_region", "string", None),
        ]),
        ("dim_products", "dim_products.csv", False, [
            ("product_id", "string", None),
            ("product_category_name", "string", None),
            ("product_category_name_english", "string", None),
            ("product_name_length", "double", "0"),
            ("product_description_length", "double", "0"),
            ("product_photos_qty", "double", "0"),
            ("product_weight_g", "double", "#,##0"),
            ("product_length_cm", "double", "0.0"),
            ("product_height_cm", "double", "0.0"),
            ("product_width_cm", "double", "0.0"),
        ]),
        ("fact_orders", "fact_orders.csv", False, [
            ("order_id", "string", None),
            ("customer_id", "string", None),
            ("order_status", "string", None),
            ("order_purchase_timestamp", "dateTime", "General Date"),
            ("order_approved_at", "dateTime", "General Date"),
            ("order_delivered_carrier_date", "dateTime", "General Date"),
            ("order_delivered_customer_date", "dateTime", "General Date"),
            ("order_estimated_delivery_date", "dateTime", "General Date"),
            ("purchase_date", "string", None),
            ("is_delivered", "int64", "0"),
            ("is_canceled", "int64", "0"),
            ("delivery_days", "double", "0.00"),
            ("estimated_days", "double", "0.00"),
            ("delay_days", "double", "0.00"),
            ("is_late_delivery", "double", "0"),
            ("order_item_count", "double", "0"),
            ("order_items_price", "double", "R$ #,##0.00"),
            ("order_freight_value", "double", "R$ #,##0.00"),
            ("order_total_value", "double", "R$ #,##0.00"),
            ("order_payment_value", "double", "R$ #,##0.00"),
            ("primary_payment_type", "string", None),
            ("max_installments", "double", "0"),
            ("avg_review_score", "double", "0.00"),
        ]),
        ("fact_order_items", "fact_order_items.csv", False, [
            ("order_id", "string", None),
            ("order_item_id", "int64", "0"),
            ("product_id", "string", None),
            ("seller_id", "string", None),
            ("shipping_limit_date", "dateTime", "General Date"),
            ("price", "double", "R$ #,##0.00"),
            ("freight_value", "double", "R$ #,##0.00"),
            ("total_item_value", "double", "R$ #,##0.00"),
        ]),
        ("fact_order_payments", "fact_order_payments.csv", False, [
            ("order_id", "string", None),
            ("payment_sequential", "int64", "0"),
            ("payment_type", "string", None),
            ("payment_installments", "int64", "0"),
            ("payment_value", "double", "R$ #,##0.00"),
        ]),
        ("fact_order_reviews", "fact_order_reviews.csv", False, [
            ("review_id", "string", None),
            ("order_id", "string", None),
            ("review_score", "int64", "0"),
            ("review_comment_title", "string", None),
            ("review_comment_message", "string", None),
            ("review_creation_date", "dateTime", "General Date"),
            ("review_answer_timestamp", "dateTime", "General Date"),
            ("has_comment", "int64", "0"),
        ]),
    ]

    for tname, csv_name, is_date, cols in tables_spec:
        write_text(TABLES_DIR / f"{tname}.tmdl", make_table_tmdl(tname, cols, csv_name, is_date=is_date))

    write_text(TABLES_DIR / "_Measures.tmdl", build_measures_tmdl())

    # 4. Report definition (.pbir + report.json with 3 pages)
    write_json(REP_DIR / "definition.pbir", {
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../olist_ecommerce.SemanticModel"}},
    })

    page1_visuals = [
        make_visual(20, 20, 220, 110, "card", "Total Revenue", {"Values": [col_ref("_Measures", "Total Revenue")]}),
        make_visual(255, 20, 220, 110, "card", "Total Orders", {"Values": [col_ref("_Measures", "Total Orders")]}),
        make_visual(490, 20, 220, 110, "card", "Average Order Value", {"Values": [col_ref("_Measures", "Average Order Value")]}),
        make_visual(725, 20, 220, 110, "card", "Cancellation Rate %", {"Values": [col_ref("_Measures", "Cancellation Rate %")]}),
        make_visual(960, 20, 220, 110, "card", "On-Time Delivery Rate %", {"Values": [col_ref("_Measures", "On-Time Delivery Rate %")]}),
        make_visual(20, 150, 760, 270, "lineClusteredColumnComboChart", "Monthly Revenue & Total Orders", {
            "Category": [col_ref("dim_date", "year_month")],
            "Y": [col_ref("_Measures", "Total Revenue")],
            "Y2": [col_ref("_Measures", "Total Orders")],
        }, order_by={"queryRef": "dim_date.year_month", "direction": 1}),
        make_visual(800, 150, 440, 270, "barChart", "Revenue by Customer Region", {
            "Category": [col_ref("dim_customers", "customer_region")],
            "Y": [col_ref("_Measures", "Total Revenue")],
        }, order_by={"queryRef": "_Measures.Total Revenue", "direction": 2}),
        make_visual(20, 440, 600, 250, "tableEx", "Order Status Breakdown", {
            "Values": [col_ref("fact_orders", "order_status"), col_ref("_Measures", "Total Orders"), col_ref("_Measures", "Total Revenue")]
        }),
        make_visual(640, 440, 290, 250, "slicer", "Filter by Year", {"Values": [col_ref("dim_date", "year")]}),
        make_visual(950, 440, 290, 250, "slicer", "Filter by Region", {"Values": [col_ref("dim_customers", "customer_region")]}),
    ]

    page2_visuals = [
        make_visual(20, 20, 600, 320, "barChart", "Top Product Categories by Revenue", {
            "Category": [col_ref("dim_products", "product_category_name_english")],
            "Y": [col_ref("_Measures", "Total Revenue")],
        }, order_by={"queryRef": "_Measures.Total Revenue", "direction": 2}),
        make_visual(640, 20, 600, 320, "tableEx", "Category Revenue, Freight & Cancellation Rate", {
            "Values": [
                col_ref("dim_products", "product_category_name_english"),
                col_ref("_Measures", "Total Orders"),
                col_ref("_Measures", "Total Revenue"),
                col_ref("_Measures", "Avg Freight Cost per Item"),
                col_ref("_Measures", "Cancellation Rate %"),
            ]
        }),
        make_visual(20, 360, 880, 330, "tableEx", "Top Sellers by Order Volume & Revenue", {
            "Values": [
                col_ref("dim_sellers", "seller_id"),
                col_ref("dim_sellers", "seller_city"),
                col_ref("dim_sellers", "seller_state"),
                col_ref("_Measures", "Total Orders"),
                col_ref("_Measures", "Total Revenue"),
                col_ref("_Measures", "Avg Review Score"),
            ]
        }),
        make_visual(920, 360, 320, 160, "slicer", "Filter by Category", {"Values": [col_ref("dim_products", "product_category_name_english")]}),
        make_visual(920, 535, 320, 155, "slicer", "Filter by Seller Region", {"Values": [col_ref("dim_sellers", "seller_region")]}),
    ]

    page3_visuals = [
        make_visual(20, 20, 285, 110, "card", "On-Time Delivery Rate %", {"Values": [col_ref("_Measures", "On-Time Delivery Rate %")]}),
        make_visual(325, 20, 285, 110, "card", "Late Delivery Rate %", {"Values": [col_ref("_Measures", "Late Delivery Rate %")]}),
        make_visual(630, 20, 285, 110, "card", "Avg Delivery Days", {"Values": [col_ref("_Measures", "Avg Delivery Days")]}),
        make_visual(935, 20, 285, 110, "card", "Avg Review Score", {"Values": [col_ref("_Measures", "Avg Review Score")]}),
        make_visual(20, 150, 600, 260, "lineClusteredColumnComboChart", "Avg Delivery Days & Late Rate by Region", {
            "Category": [col_ref("dim_customers", "customer_region")],
            "Y": [col_ref("_Measures", "Avg Delivery Days")],
            "Y2": [col_ref("_Measures", "Late Delivery Rate %")],
        }, order_by={"queryRef": "_Measures.Avg Delivery Days", "direction": 2}),
        make_visual(640, 150, 600, 260, "lineClusteredColumnComboChart", "Review Score Distribution vs Late Delivery Rate", {
            "Category": [col_ref("fact_order_reviews", "review_score")],
            "Y": [col_ref("_Measures", "Total Reviews")],
            "Y2": [col_ref("_Measures", "Late Delivery Rate %")],
        }, order_by={"queryRef": "fact_order_reviews.review_score", "direction": 1}),
        make_visual(20, 430, 760, 260, "tableEx", "Regional Delivery & Customer Experience Summary", {
            "Values": [
                col_ref("dim_customers", "customer_region"),
                col_ref("_Measures", "Delivered Orders"),
                col_ref("_Measures", "Avg Delivery Days"),
                col_ref("_Measures", "Avg Estimated Delivery Days"),
                col_ref("_Measures", "Late Delivery Rate %"),
                col_ref("_Measures", "Avg Review Score"),
            ]
        }),
        make_visual(800, 430, 440, 260, "donutChart", "Orders by Payment Method", {
            "Category": [col_ref("fact_order_payments", "payment_type")],
            "Y": [col_ref("_Measures", "Total Orders")],
        }),
    ]

    report_json = {
        "config": json.dumps({"version": "5.53", "themeCollection": {"baseTheme": {"name": "CY24SU06", "version": "5.53", "type": 2}}}),
        "layoutOptimization": 0,
        "sections": [
            {"name": "ReportSection1", "displayName": "1. Executive Overview", "width": 1280, "height": 720, "displayOption": 1, "ordinal": 0, "visualContainers": page1_visuals},
            {"name": "ReportSection2", "displayName": "2. Product & Seller Performance", "width": 1280, "height": 720, "displayOption": 1, "ordinal": 1, "visualContainers": page2_visuals},
            {"name": "ReportSection3", "displayName": "3. Delivery & Customer Experience", "width": 1280, "height": 720, "displayOption": 1, "ordinal": 2, "visualContainers": page3_visuals},
        ],
    }
    write_json(REP_DIR / "report.json", report_json)
    print(f"Generated Power BI Project (.pbip) at {PBI_DIR / 'olist_ecommerce.pbip'}")


if __name__ == "__main__":
    main()
