# E-Commerce Business Performance & Operations Analysis (Olist)

A reproducible, end-to-end Business Intelligence and Data Analytics portfolio project analyzing **99,441 real-world e-commerce orders** (2016–2018) from the **Brazilian E-Commerce Public Dataset by Olist**.

## Project Objectives
- **Phase 1 (Data Preparation):** Inspect schemas, keys, nulls, and duplicates across all 9 raw Olist tables; build a clean star schema in CSV and SQLite (`data/processed/olist_ecommerce.db`) without modifying raw files.
- **Phase 2 (SQL Business Analysis):** Solve 10 business questions using multi-table JOINs, CTEs, CASE statements, window functions, date calculations, and subqueries.
- **Phase 3 (Excel Validation):** Reconcile all executive KPIs between SQL and processed tables using Excel formulas, data quality audits, and pivot-ready summary sheets.
- **Phase 4 (Power BI Dashboard):** Build a 3-page interactive Power BI Project (`.pbip`) with TMDL semantic model, star-schema relationships, and 28 DAX measures.
- **Phase 5 (Business Recommendations):** Deliver 3 evidence-backed operational and commercial recommendations with measurement plans.

---

## Dataset Source & License
- **Dataset:** Brazilian E-Commerce Public Dataset by Olist ([Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce))
- **License:** CC BY-NC-SA 4.0
- **Data Rule:** The Olist dataset does not contain a reliable explicit product-return status; therefore, no return rate is fabricated. Cancellations are analyzed strictly using `order_status = 'canceled'`.

---

## Key Executive KPIs (100% Reconciled: SQL ↔ CSV ↔ Excel ↔ DAX)

| KPI Metric | Value |
| --- | ---: |
| **Total Orders** | 99,441 |
| **Delivered Orders** | 96,478 |
| **Canceled Orders** | 625 (0.63%) |
| **Valid Orders** *(excl. canceled & unavailable)* | 98,207 |
| **Valid Product Revenue** | R$ 13,494,400.74 |
| **Valid Freight Revenue** | R$ 2,241,126.29 |
| **Valid Total Revenue (GMV incl. Freight)** | R$ 15,735,527.03 |
| **Average Order Value (Valid)** | R$ 160.24 |
| **On-Time Delivery Rate** *(96,470 timestamped)* | 91.89% |
| **Late Delivery Rate** | 8.11% (avg 9.55 days late) |
| **Overall Avg Review Score** | 4.09 / 5.00 |

---

## Highlights from the 10 SQL Business Questions
1. **Top Revenue Categories:** `health_beauty` (R$ 1.44M, 9.14%), `watches_gifts` (R$ 1.30M, 8.25%), and `bed_bath_table` (R$ 1.24M, 7.88%) lead total revenue.
2. **Highest Cancellation Rates (>=50 orders):** `dvds_blu_ray` (3.39%), `fixed_telephony` (1.38%), and `books_general_interest` (1.37%).
3. **Top Sellers:** Concentrated in São Paulo (`SP`); top seller `6560211a19b47992c3666cc44a7e94c0` fulfilled 1,847 valid orders.
4. **Regional Orders:** **Southeast** generates 68.65% of orders (68,266), followed by **South** (14.23%) and **Northeast** (9.45%).
5. **Late Deliveries:** **8.11%** of delivered orders arrive after the estimated date.
6. **Low Review Score Drivers:** Orders with 1–2 star reviews have a **33.70% late delivery rate** and **20.20 avg delivery days**, versus **3.50% late** and **11.09 avg delivery days** for 4–5 star orders.
7. **Delivery Time by Region:** Southeast averages **10.75 days** (7.45% late), while Northeast averages **20.01 days** (**14.33% late**) and North averages **22.59 days** (9.80% late).
8. **Payment Methods:** `credit_card` accounts for **73.92%** of transactions and **78.34%** of payment value (avg 3.51 installments), followed by `boleto` (19.04% of transactions).
9. **Freight by Category:** `computers` has the highest avg freight (**R$ 48.45**), while `signaling_and_security` (**54.62%**) and furniture categories (**32–36%**) carry the highest freight-to-price ratios.
10. **Customer Segments:** **96.96%** of customers are one-time buyers generating **94.34%** of revenue; only **3.04%** are repeat buyers.

Full query outputs are documented in [docs/sql_results.md](docs/sql_results.md).

---

## Repository Structure

```text
olist-ecommerce-bi-project/
├── data/
│   ├── raw/                          # Untouched original Kaggle CSVs (gitignored in production)
│   └── processed/                    # Cleaned star-schema CSVs, SQLite DB, and SQL query CSV outputs
├── scripts/
│   ├── 01_inspect_raw.py             # Raw schema, null, duplicate & FK integrity audit
│   ├── 02_prepare_data.py            # Cleaning pipeline -> CSVs + SQLite star schema
│   ├── 03_run_sql_analysis.py        # Executes all SQL queries & exports results
│   ├── 04_excel_validation.py        # Builds formula-driven Excel reconciliation workbook
│   └── 05_generate_pbip.py           # Generates Power BI Project (.pbip / TMDL / Report)
├── sql/
│   ├── 01_business_questions.sql     # 10 business analysis SQL queries
│   └── 02_kpi_reconciliation.sql     # Standardized executive KPI query
├── excel/
│   └── olist_validation_and_reconciliation.xlsx
├── powerbi/
│   ├── dax_measures.dax              # Complete DAX measures library
│   ├── olist_ecommerce.pbip          # Power BI Project entry point
│   ├── olist_ecommerce.SemanticModel/
│   └── olist_ecommerce.Report/
├── docs/
│   ├── sql_results.md
│   ├── business_case_study_and_recommendations.md
│   ├── methodology_and_limitations.md
│   └── dashboard_screenshots_checklist.md
├── requirements.txt
└── README.md
```

---

## How to Reproduce

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Inspect raw data
.\.venv\Scripts\python.exe scripts\01_inspect_raw.py

# 3. Clean data & build SQLite star schema
.\.venv\Scripts\python.exe scripts\02_prepare_data.py

# 4. Run 10 SQL business queries & KPI reconciliation
.\.venv\Scripts\python.exe scripts\03_run_sql_analysis.py

# 5. Generate Excel validation workbook
.\.venv\Scripts\python.exe scripts\04_excel_validation.py
```

To view the interactive dashboard, open `powerbi/olist_ecommerce.pbip` in **Power BI Desktop**, click **Refresh**, and follow [docs/dashboard_screenshots_checklist.md](docs/dashboard_screenshots_checklist.md).

---

## Power BI Dashboard Preview (3 Pages, 23 Visuals)

### 1. Executive Overview
- **KPIs:** Total Revenue (`R$ 15,735,527.03`), Total Orders (`99,441`), Average Order Value (`R$ 160.24`), Cancellation Rate (`0.63%`), On-Time Delivery Rate (`91.89%`)
- **Visuals:** Monthly Revenue & Total Orders combo chart, Revenue by Customer Region bar chart, Order Status Breakdown table, and Year & Region slicers.

![Executive Overview](docs/screenshots/executive-overview.png)

### 2. Product & Seller Performance
- **Visuals:** Top Product Categories by Revenue bar chart, Category Revenue, Freight & Cancellation Rate table, Top Sellers by Order Volume & Revenue table, and Category & Seller Region slicers.

![Product & Seller Performance](docs/screenshots/seller-performance.png)

### 3. Delivery & Customer Experience
- **KPIs:** On-Time Delivery Rate (`91.89%`), Late Delivery Rate (`8.11%`), Avg Delivery Days (`12.56`), Avg Review Score (`4.09`)
- **Visuals:** Avg Delivery Days & Late Rate by Region combo chart, Review Score Distribution vs Late Delivery Rate combo chart, Regional Delivery & Customer Experience Summary table, and Orders by Payment Method donut chart.

![Delivery & Customer Experience](docs/screenshots/delivery-customer-experience.png)

### Full Dashboard View
![Dashboard Full View](docs/screenshots/dashboard-full-view.png)

> See [docs/dashboard_screenshots_checklist.md](docs/dashboard_screenshots_checklist.md) for the verified Power BI setup and capture checklist.
