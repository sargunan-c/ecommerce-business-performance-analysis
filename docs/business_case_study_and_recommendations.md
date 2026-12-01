# Business Case Study & Actionable Recommendations

## Executive Summary

Analysis of **99,441 orders** (2016-09-04 to 2018-10-17) from the Brazilian E-Commerce Public Dataset by Olist reveals **R\$ 15,735,527.03** in valid total revenue (GMV including freight) across **98,207 valid orders**, with an average order value of **R\$ 160.24**, a **0.63%** order cancellation rate (625 canceled orders), and a **91.89%** on-time delivery rate.

While overall operational performance is strong, three high-leverage structural bottlenecks constrain customer satisfaction, regional growth, and customer lifetime value:
1. **Late deliveries are the primary driver of 1–2 star customer reviews**, especially in the Northeast region.
2. **Repeat purchase rates are critically low (3.04% of customers)**, leaving 94.34% of revenue dependent on one-time buyers.
3. **High freight-to-price ratios in bulky/low-ticket categories** and **high-volume sellers with below-average ratings** create margin and experience friction.

---

## Recommendation 1: Prioritize Northeast Carrier SLA & Pre-Dispatch Monitoring to Cut Late Deliveries

- **Observed Problem:** Late deliveries strongly degrade customer review scores, and the **Northeast** region experiences nearly double the national late-delivery rate.
- **Supporting Metrics (Observed):**
  - Overall late delivery rate: **8.11%** (7,826 of 96,470 delivered orders with timestamps), averaging **9.55 days late** when delayed.
  - Low-review orders (1–2 stars, 12.81% of delivered reviews) have a **33.70% late delivery rate** and **20.20 avg delivery days**, compared to **3.50% late** and **11.09 avg delivery days** for 4–5 star reviews.
  - **Northeast** orders average **20.01 delivery days** with a **14.33% late delivery rate** (vs. **10.75 days** and **7.45% late** in the Southeast), despite Northeast customers having a higher AOV (**R\$ 201.46** vs. **R\$ 151.13** in Southeast).
- **Proposed Action:**
  1. Introduce automated carrier-handoff alerts when `order_approved_at` to `order_delivered_carrier_date` exceeds 48 hours for Northeast-bound shipments.
  2. Diversify regional carrier partnerships or establish forward-staging fulfillment hubs for top-selling Southeast sellers shipping to Northeast capitals.
  3. Recalibrate `order_estimated_delivery_date` buffers for long-haul corridors so customer expectations reflect realistic transit times.
- **Expected Business Impact:** Reducing carrier-handoff delays and aligning estimated delivery windows on Northeast routes should shift a meaningful share of delayed orders from the 1–2 star review bucket toward 4–5 star outcomes, improving regional brand trust and repeat propensity.
- **Measurement Method:** Track weekly **Late Delivery Rate (%)**, **Avg Delay Days (When Late)**, **Carrier Handoff Lead Time**, and **Northeast Avg Review Score** in Power BI (`3. Delivery & Customer Experience` page) using an A/B or pre/post regional cohort comparison over 8–12 weeks.

---

## Recommendation 2: Launch a Post-Purchase Retention & Cross-Sell Program Targeting One-Time High/Mid-Value Buyers

- **Observed Problem:** Olist's revenue is overwhelmingly driven by one-time buyers, with minimal repeat-customer retention.
- **Supporting Metrics (Observed):**
  - **96.96%** of unique customers placed only **1 order** (`One-Time Mid-Value`: 40.89% of customers / 40.76% of revenue; `One-Time High-Value >= 300 BRL`: 10.11% of customers / 36.86% of revenue; `One-Time Low-Value`: 45.96% of customers / 16.72% of revenue).
  - Only **3.04%** of customers are repeat buyers (`Repeat High-Value`: 1.04% of customers, avg LTV **R\$ 570.73**; `Repeat Standard`: 2.00% of customers, avg LTV **R\$ 172.61**), contributing just **5.66%** of total revenue.
- **Proposed Action:**
  1. Trigger a personalized voucher or installment-incentivized cross-sell campaign 14–21 days after confirmed on-time delivery (`review_score >= 4`) for `One-Time High-Value` (9,600 customers) and `One-Time Mid-Value` (38,840 customers) segments.
  2. Pair top-revenue categories (`health_beauty`, `watches_gifts`, `bed_bath_table`, `sports_leisure`, `computers_accessories` — which together represent **39.24%** of total revenue) with complementary product recommendations.
- **Expected Business Impact:** Converting even a modest fraction of satisfied one-time mid/high-value buyers into repeat purchasers increases customer lifetime value (LTV) and reduces customer acquisition cost (CAC) pressure.
- **Measurement Method:** Run a controlled email/voucher experiment (treatment vs. holdout group) among 4–5 star reviewers and measure **90-day Repeat Purchase Rate**, **Incremental Orders per Customer**, and **Segment Revenue Share** via `customer_unique_id` cohorts.

---

## Recommendation 3: Seller Quality Governance & Freight Optimization for High-Volume / High-Freight Categories

- **Observed Problem:** Several high-volume sellers underperform on customer reviews, and bulky/low-ticket categories carry disproportionately high freight-to-price ratios that hurt price competitiveness.
- **Supporting Metrics (Observed):**
  - Among top 15 sellers by order volume, seller `7c67e1448b00f6e969d365cea6b010ab` (982 orders, **R\$ 239,536.44** revenue) has an average review score of **3.34**, and seller `4a3ca9315b744ce9f8e9374361493884` (1,804 orders, **R\$ 235,359.30** revenue) averages **3.80**, compared to **4.24** for top-performing peers (`7a67c85e85bb2ce8582c35f2203ad736`).
  - Freight averages **R\$ 2.24M** (**14.24%** of total valid revenue). Categories such as `signaling_and_security` (**54.62%** avg freight-to-price), `kitchen_dining_laundry_garden_furniture` (**35.85%**), `furniture_bedroom` (**33.37%**), and `garden_tools` (**33.20%**) face heavy shipping cost burdens.
- **Proposed Action:**
  1. Implement a seller scorecard tying marketplace visibility/buy-box placement to on-time dispatch and review score thresholds (flagging high-volume sellers below 3.80).
  2. Negotiate consolidated LTL/volumetric freight tiers or multi-item bundle shipping thresholds for furniture and garden-tools categories to lower per-item freight-to-price ratios.
- **Expected Business Impact:** Improving seller dispatch compliance and reducing freight friction in heavy-item categories strengthens conversion rates and protects net customer satisfaction without relying on unvalidated discount subsidies.
- **Measurement Method:** Monitor **Seller Avg Review Score**, **Seller Late Dispatch Rate**, **Avg Freight-to-Price Ratio (%)**, and **Category Conversion / Order Volume** monthly in the Power BI `2. Product & Seller Performance` page.
