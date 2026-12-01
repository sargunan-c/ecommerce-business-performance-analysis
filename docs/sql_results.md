# SQL Business Analysis Results (Olist E-Commerce)

All queries executed directly against `data/processed/olist_ecommerce.db` (SQLite).

## Executive KPI Summary

| total_orders | delivered_orders | canceled_orders | valid_orders | cancellation_rate_pct | valid_product_revenue | valid_freight_revenue | valid_total_revenue | delivered_total_revenue | avg_order_value_valid | on_time_delivery_rate_pct | late_delivery_rate_pct | overall_avg_review_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 99441 | 96478 | 625 | 98207 | 0.63 | 13494400.74 | 2241126.29 | 15735527.03 | 15419773.75 | 160.24 | 91.89 | 8.11 | 4.09 |

## Q1: Which product categories generate the highest revenue?

| revenue_rank | category | total_orders | total_items_sold | product_revenue | freight_revenue | total_revenue | pct_of_total_revenue |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | health_beauty | 8800 | 9634 | 1255695.13 | 181970.65 | 1437665.78 | 9.14 |
| 2 | watches_gifts | 5604 | 5970 | 1198185.21 | 100107.26 | 1298292.47 | 8.25 |
| 3 | bed_bath_table | 9399 | 11097 | 1035964.06 | 204422.07 | 1240386.13 | 7.88 |
| 4 | sports_leisure | 7673 | 8590 | 979740.92 | 167503.71 | 1147244.63 | 7.29 |
| 5 | computers_accessories | 6654 | 7781 | 904322.02 | 146619.56 | 1050941.58 | 6.68 |
| 6 | furniture_decor | 6425 | 8298 | 727465.05 | 172160.99 | 899626.04 | 5.72 |
| 7 | housewares | 5847 | 6915 | 626825.8 | 145209.34 | 772035.14 | 4.91 |
| 8 | cool_stuff | 3616 | 3779 | 620770.49 | 83315.75 | 704086.24 | 4.47 |
| 9 | auto | 3872 | 4204 | 586585.73 | 92020.91 | 678606.64 | 4.31 |
| 10 | garden_tools | 3505 | 4328 | 481009.94 | 98515.26 | 579525.2 | 3.68 |
| 11 | toys | 3855 | 4083 | 479808.54 | 76974.75 | 556783.29 | 3.54 |
| 12 | baby | 2868 | 3043 | 410312.2 | 68007.8 | 478320.0 | 3.04 |
| 13 | perfumery | 3146 | 3402 | 396599.31 | 53981.16 | 450580.47 | 2.86 |
| 14 | telephony | 4183 | 4527 | 322342.64 | 70963.38 | 393306.02 | 2.5 |
| 15 | office_furniture | 1272 | 1690 | 273580.7 | 68492.32 | 342073.02 | 2.17 |

## Q2: Which categories have the highest cancellation rates?

| cancel_rank | category | total_orders | canceled_orders | delivered_orders | cancellation_rate_pct |
| --- | --- | --- | --- | --- | --- |
| 1 | dvds_blu_ray | 59 | 2 | 56 | 3.39 |
| 2 | fixed_telephony | 217 | 3 | 212 | 1.38 |
| 3 | books_general_interest | 512 | 7 | 496 | 1.37 |
| 4 | home_appliances_2 | 234 | 3 | 227 | 1.28 |
| 5 | musical_instruments | 628 | 8 | 611 | 1.27 |
| 6 | small_appliances | 630 | 8 | 609 | 1.27 |
| 7 | construction_tools_safety | 167 | 2 | 159 | 1.2 |
| 8 | costruction_tools_garden | 194 | 2 | 190 | 1.03 |
| 9 | uncategorized | 1451 | 14 | 1392 | 0.96 |
| 10 | fashion_male_clothing | 112 | 1 | 106 | 0.89 |
| 11 | food_drink | 227 | 2 | 221 | 0.88 |
| 12 | fashion_shoes | 240 | 2 | 235 | 0.83 |
| 13 | kitchen_dining_laundry_garden_furniture | 248 | 2 | 241 | 0.81 |
| 14 | toys | 3886 | 31 | 3804 | 0.8 |
| 15 | air_conditioning | 253 | 2 | 246 | 0.79 |

## Q3: Which sellers have the highest order volumes?

| volume_rank | seller_id | seller_city | seller_state | seller_region | total_orders | total_items_sold | product_revenue | total_revenue | avg_review_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6560211a19b47992c3666cc44a7e94c0 | Sao Paulo | SP | Southeast | 1847 | 2025 | 122776.83 | 150522.02 | 3.92 |
| 2 | 4a3ca9315b744ce9f8e9374361493884 | Ibitinga | SP | Southeast | 1804 | 1985 | 200326.12 | 235359.3 | 3.8 |
| 3 | cc419e0650a3c5ba77189a1882b7556a | Santo Andre | SP | Southeast | 1697 | 1766 | 103634.51 | 129169.95 | 4.08 |
| 4 | 1f50f920176fa81dab994f9023523100 | Sao Jose Do Rio Preto | SP | Southeast | 1403 | 1930 | 106889.31 | 142037.48 | 3.99 |
| 5 | da8622b14eb17ae2831f4ac5b9dab84a | Piracicaba | SP | Southeast | 1314 | 1551 | 160236.57 | 185192.32 | 4.06 |
| 6 | 955fee9216a65b617aa5c0531780ce60 | Sao Paulo | SP | Southeast | 1286 | 1498 | 135159.7 | 160582.9 | 4.05 |
| 7 | 7a67c85e85bb2ce8582c35f2203ad736 | Sao Paulo | SP | Southeast | 1159 | 1170 | 141715.54 | 162607.24 | 4.24 |
| 8 | ea8482cd71df3c1969d7b9473ff13abc | Sao Paulo | SP | Southeast | 1145 | 1202 | 37147.53 | 54684.52 | 3.95 |
| 9 | 4869f7a5dfa277a7dca6462dcf3b52b2 | Guariba | SP | Southeast | 1131 | 1155 | 229237.63 | 249393.44 | 4.13 |
| 10 | 3d871de0142ce09b7081e2b9d1733cb1 | Campo Limpo Paulista | SP | Southeast | 1076 | 1143 | 94508.2 | 116835.8 | 4.12 |
| 11 | 7c67e1448b00f6e969d365cea6b010ab | Itaquaquecetuba | SP | Southeast | 982 | 1364 | 187923.89 | 239536.44 | 3.34 |
| 12 | 8b321bb669392f5163d04c59e235e066 | Sao Paulo | SP | Southeast | 943 | 1018 | 17535.69 | 31692.05 | 4.0 |
| 13 | 1025f0e2d44d7041d6cf58b6550e0bfa | Sao Paulo | SP | Southeast | 915 | 1428 | 138968.55 | 172860.69 | 3.85 |
| 14 | 620c87c171fb2a6dd6e8bb4dec959fc6 | Petropolis | RJ | Southeast | 732 | 789 | 113659.4 | 127674.78 | 4.23 |
| 15 | a1043bafd471dff536d0c462352beb48 | Ilicinea | MG | Southeast | 715 | 767 | 101483.16 | 133195.8 | 4.2 |

## Q4: Which regions generate the most orders?

| region | total_orders | unique_customers | order_share_pct | total_revenue | avg_order_value |
| --- | --- | --- | --- | --- | --- |
| Southeast | 68266 | 65900 | 68.65 | 10232323.5 | 151.13 |
| South | 14148 | 13690 | 14.23 | 2296975.8 | 163.58 |
| Northeast | 9394 | 9140 | 9.45 | 1880799.54 | 201.46 |
| Central-West | 5782 | 5595 | 5.81 | 1023062.0 | 178.11 |
| North | 1851 | 1794 | 1.86 | 410392.4 | 223.28 |

## Q5: What percentage of orders are delivered late?

| total_delivered_orders | late_orders | on_time_orders | late_delivery_pct | on_time_delivery_pct | avg_days_late_when_late |
| --- | --- | --- | --- | --- | --- |
| 96470 | 7826 | 88644 | 8.11 | 91.89 | 9.55 |

## Q6: Which factors correlate with low customer review scores?

| score_bucket | review_count | share_pct | late_delivery_rate_pct | avg_delivery_days | avg_freight_share_pct | avg_items_per_order | avg_order_price |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Low (1-2) | 12347 | 12.81 | 33.7 | 20.2 | 21.41 | 1.32 | 159.84 |
| Neutral (3) | 7961 | 8.26 | 10.99 | 14.26 | 21.84 | 1.16 | 127.48 |
| High (4-5) | 76053 | 78.93 | 3.5 | 11.09 | 20.73 | 1.11 | 133.85 |

## Q7: What is average delivery time by region?

| region | delivered_orders | avg_actual_delivery_days | avg_estimated_days | late_delivery_pct | speed_rank |
| --- | --- | --- | --- | --- | --- |
| Southeast | 66193 | 10.75 | 21.61 | 7.45 | 1 |
| South | 13813 | 14.03 | 26.41 | 7.05 | 2 |
| Central-West | 5624 | 15.02 | 26.65 | 7.97 | 3 |
| Northeast | 9044 | 20.01 | 30.65 | 14.33 | 4 |
| North | 1796 | 22.59 | 37.52 | 9.8 | 5 |

## Q8: Which payment methods are most popular?

| payment_type | payment_transactions | distinct_orders | transaction_share_pct | total_payment_value | value_share_pct | avg_payment_value | avg_installments |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit_card | 76795 | 76505 | 73.92 | 12542084.19 | 78.34 | 163.32 | 3.51 |
| boleto | 19784 | 19784 | 19.04 | 2869361.27 | 17.92 | 145.03 | 1.0 |
| voucher | 5775 | 3866 | 5.56 | 379436.87 | 2.37 | 65.7 | 1.0 |
| debit_card | 1529 | 1528 | 1.47 | 217989.79 | 1.36 | 142.57 | 1.0 |
| not_defined | 3 | 3 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 |

## Q9: How does freight cost vary by product category?

| freight_rank | category | items_sold | avg_item_price | avg_freight_cost | min_freight_cost | max_freight_cost | avg_freight_to_price_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | computers | 203 | 1098.34 | 48.45 | 15.09 | 193.21 | 5.66 |
| 2 | home_appliances_2 | 238 | 476.12 | 44.54 | 7.95 | 170.8 | 19.93 |
| 3 | kitchen_dining_laundry_garden_furniture | 281 | 164.87 | 42.7 | 4.49 | 251.39 | 35.85 |
| 4 | furniture_bedroom | 109 | 183.75 | 42.5 | 8.72 | 147.65 | 33.37 |
| 5 | office_furniture | 1691 | 162.01 | 40.55 | 0.0 | 256.13 | 27.49 |
| 6 | furniture_living_room | 503 | 137.01 | 35.72 | 0.56 | 237.11 | 32.56 |
| 7 | signaling_and_security | 199 | 108.09 | 32.7 | 5.75 | 299.16 | 54.62 |
| 8 | industry_commerce_and_business | 268 | 148.02 | 29.42 | 7.95 | 317.47 | 28.71 |
| 9 | luggage_accessories | 1092 | 128.6 | 27.88 | 3.12 | 170.11 | 26.08 |
| 10 | agro_industry_and_commerce | 212 | 342.12 | 27.56 | 7.39 | 194.55 | 27.42 |
| 11 | musical_instruments | 680 | 281.62 | 27.41 | 0.13 | 294.76 | 25.31 |
| 12 | construction_tools_lights | 304 | 135.13 | 24.95 | 7.39 | 143.76 | 25.6 |
| 13 | small_appliances | 679 | 280.78 | 23.59 | 7.01 | 195.76 | 25.31 |
| 14 | home_construction | 604 | 137.56 | 22.9 | 3.33 | 162.92 | 26.74 |
| 15 | garden_tools | 4347 | 111.63 | 22.77 | 0.0 | 269.0 | 33.2 |

## Q10: Which customer segments contribute most to revenue?

| customer_segment | customer_count | customer_share_pct | total_orders | segment_revenue | revenue_share_pct | avg_customer_ltv |
| --- | --- | --- | --- | --- | --- | --- |
| One-Time Mid-Value (100-299 BRL) | 38840 | 40.89 | 38840 | 6413862.68 | 40.76 | 165.14 |
| One-Time High-Value (>=300 BRL) | 9600 | 10.11 | 9600 | 5800529.82 | 36.86 | 604.22 |
| One-Time Low-Value (<100 BRL) | 43662 | 45.96 | 43662 | 2630876.03 | 16.72 | 60.26 |
| Repeat High-Value | 984 | 1.04 | 2200 | 561602.53 | 3.57 | 570.73 |
| Repeat Standard | 1904 | 2.0 | 3905 | 328655.97 | 2.09 | 172.61 |
