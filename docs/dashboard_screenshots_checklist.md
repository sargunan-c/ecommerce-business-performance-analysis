# Power BI Dashboard Setup & Screenshots Checklist

## Opening & Refreshing the Power BI Project
1. Open **Power BI Desktop** (2024 or newer with `.pbip` / TMDL support enabled under *Options > Preview features > Power BI Project (.pbip) save option* if required by your version).
2. Open `powerbi/olist_ecommerce.pbip`.
3. If you moved the repository to another machine or folder, go to **Transform data > Edit parameters** and update `DataFolder` to point to your local `data/processed` directory.
4. Click **Refresh** on the Home ribbon to load all 8 star-schema CSVs and compute the `_Measures` DAX table.
5. Verify that the **1. Executive Overview** KPI cards match `excel/olist_validation_and_reconciliation.xlsx`:
   - Total Revenue: `R$ 15,735,527.03`
   - Total Orders: `99,441`
   - Average Order Value: `R$ 160.24`
   - Cancellation Rate %: `0.63%`
   - On-Time Delivery Rate %: `91.89%`

## Screenshot Capture Checklist (for Portfolio & GitHub)
- [x] `docs/screenshots/executive-overview.png` — **1. Executive Overview** (5 KPI cards, monthly trend, regional revenue bar chart, order status table, Year & Region slicers).
- [x] `docs/screenshots/seller-performance.png` — **2. Product & Seller Performance** (top categories bar chart, category cancellation & freight table, top sellers table, Category & Seller Region slicers).
- [x] `docs/screenshots/delivery-customer-experience.png` — **3. Delivery & Customer Experience** (on-time/late/delivery-days/review cards, regional delivery & review score combo charts, regional summary table, payment method donut).
- [x] `docs/screenshots/dashboard-full-view.png` — Full dashboard overview capture.
- [x] Power BI Project (`.pbip`) saved in `powerbi/olist_ecommerce.pbip` for version-controlled Git tracking.
