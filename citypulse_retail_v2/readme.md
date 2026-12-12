# City Pulse: Omnichannel Retail Analytics

Medallion analytics pipeline (`Bronze -> Silver -> Gold -> BI`) in Python (`pandas`, `numpy`, `matplotlib`) analyzing 2025 retail orders across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**.

## Architecture & Run Order

| Layer | Script | Input | Output |
| :--- | :--- | :--- | :--- |
| **Bronze** (Clean) | `scripts/bronze.py` | `data/raw_data.csv` | `data/bronze_data.csv` |
| **Silver** (Enrich) | `scripts/silver.py` | `data/bronze_data.csv` | `data/silver_data.csv` |
| **Gold** (KPIs) | `scripts/gold.py` | `data/silver_data.csv` | `reports/gold_*.csv` (14 files) |
| **BI** (Charts) | `scripts/bi.py` | `data/silver_data.csv`, `reports/gold_*.csv` | `reports/*.png` (11 charts) |

```bash
bash setup.sh && source .venv/bin/activate
python scripts/bronze.py && python scripts/silver.py && python scripts/gold.py && python scripts/bi.py
```

---

## 1. Bronze: Data Cleaning (`1,235 -> 1,116 rows, 0 nulls`)

| Step | What We Cleaned | Row Impact |
| :--- | :--- | :--- |
| **Deduplication** | Dropped exact duplicates (30) and duplicate `Transaction_ID`s (5) | `1,235 -> 1,200` |
| **Text & Cities** | Stripped spaces; fixed `VIP`/category casing, payment codes (`CC`, `DC`, `Wallet`), and city typos (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`) | `1,200` |
| **Dates** | Parsed mixed formats (`dayfirst=True`) and dropped unparseable/null `Order_Date` | `1,200 -> 1,153` |
| **Numbers & Discounts** | Converted word quantities (`two`, `three`), stripped `$`/`,` and `days`, scaled discounts to `[0.0, 0.80]` | `1,153` |
| **Outliers** | Dropped `Quantity <= 0` or `> 100`; reset negative `Delivery_Days` and ratings outside `1.0–5.0` | `1,153 -> 1,116` |
| **Imputation** | Filled `Store_Zone` from city, missing customers as `GUEST`/`Regular`, prices by SKU median, ratings by category median, delivery by median | `1,116 (0 nulls)` |

---

## 2. Silver: Feature Engineering (`15 -> 24 columns`)

- **Revenue:** `Gross_Revenue`, `Net_Revenue`, `Discount_Amount`
- **Calendar:** `Order_Month` (`YYYY-MM`), `Order_DayOfWeek`, `Is_Weekend`
- **Tiers & Flags:** `Discount_Tier` (`0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, `>20% (Deep)`), `Is_Guest`
- **Loss Tracking:** `Revenue_Lost` (`Gross_Revenue` on `Returned` and `Cancelled` orders)

---

## 3. Gold: Key Findings

- **Topline (Completed):** **870** orders (77.96%), **2,361** units, **\$330,958.04** net revenue (**\$360,764.58** gross), **\$380.41** AOV.
- **Top City & Category:** **Bengaluru** leads net revenue (**\$86,030.91**, 25.99%); **Electronics** leads categories (**\$208,406.83**), with `SKU-EL-102` #1 (**\$106,781.90**).
- **Timing:** **January** peaked (**\$42,657.72**) and **October** rebounded (**+50.32% MoM**); weekdays drove **\$261,549.49** vs. **\$69,408.55** on weekends.
- **Segments:** **Loyalty** (**\$113,289.08**, \$422.72 AOV, 30.22% repeat) and **Regular** (**\$109,086.25**, \$323.70 AOV, 40.19% repeat) lead revenue.
- **Risk & Delivery:** Returns (9.32%) and cancellations (8.42%) lost **\$90,833.69** gross; slower delivery hurts ratings ($r = -0.6005$, dropping from **4.57** at 0 days to **3.42** at 7 days).
- **Payments:** **UPI** leads order share (**288** orders, 30.80% revenue); **Credit Card** leads AOV (**\$459.38**).

---

## 4. BI Visualizations (`reports/`)

![KPI Summary](reports/01_kpi_summary.png)
![Net Revenue by City](reports/02_city_revenue.png)
![Net Revenue by Category](reports/03_category_revenue.png)
![Top 5 SKUs](reports/04_top5_skus.png)
![Monthly Revenue Trend](reports/05_monthly_trend.png)
![Orders by Day of Week](reports/06_day_of_week.png)
![Customer Segment Value](reports/07_segment_value.png)
![Order Status Distribution](reports/08_order_status.png)
![Delivery Days vs Customer Rating](reports/09_delivery_vs_rating.png)
![Discount Tier Elasticity](reports/10_discount_tier.png)
![Payment Method by City](reports/11_payment_by_city.png)
