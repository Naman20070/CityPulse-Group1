# City Pulse: Retail Analytics

A simple Python (`pandas` & `matplotlib`) project to clean, organize, summarize, and chart 2025 retail order data across 5 cities (**Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**).

## Project Structure

```text
citypulse_retail_v2/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   └── raw_data.csv
├── scripts/
│   ├── bronze.py
│   ├── silver.py
│   ├── gold.py
│   └── bi.py
└── reports/
```

## Setup & Run

```bash
bash setup.sh
source .venv/bin/activate
python scripts/bronze.py
python scripts/silver.py
python scripts/gold.py
python scripts/bi.py
```

---

## 1. Bronze (`scripts/bronze.py`) — Data Cleaning

Reads `data/raw_data.csv` (1,235 rows) and saves clean data to `data/bronze_data.csv` (1,116 rows, 0 empty values):

| Step | What We Cleaned | Row Impact |
| :--- | :--- | :--- |
| **Remove Duplicates** | Deleted repeated rows and repeated `Transaction_ID` entries | `1,235 -> 1,200` |
| **Fix Text & City Names** | Removed extra spaces, fixed uppercase/lowercase text, expanded payment short forms (`CC`, `DC`, `Wallet`), and fixed city typos (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`) | `1,200` |
| **Fix Dates** | Converted different date formats into one standard format and removed missing or invalid dates | `1,200 -> 1,153` |
| **Clean Numbers & Discounts** | Changed word numbers (`two`, `three`) to digits, removed `$` signs and `days` text, and converted all discounts to clean decimal values | `1,153` |
| **Fix Invalid Values** | Removed invalid order quantities and cleared out impossible delivery days or ratings | `1,153 -> 1,116` |
| **Fill Missing Values** | Filled missing `Store_Zone` from the city, marked missing customers as `GUEST` / `Regular`, and filled missing prices, delivery days, and ratings using typical values | `1,116 (0 blanks)` |

---

## 2. Silver (`scripts/silver.py`) — Adding Useful Columns

Reads `data/bronze_data.csv` (15 columns) and saves enriched data to `data/silver_data.csv` (24 columns):

| Group | New Columns Added | What They Show |
| :--- | :--- | :--- |
| **Revenue** | `Gross_Revenue`, `Net_Revenue`, `Discount_Amount` | Total price before discount, final price after discount, and discount saved |
| **Dates** | `Order_Month`, `Order_DayOfWeek`, `Is_Weekend` | Month (`YYYY-MM`), day name, and whether the order was on a weekend |
| **Discounts & Customers** | `Discount_Tier`, `Is_Guest` | Discount group (`0%`, `1%–10%`, `11%–20%`, `>20%`) and walk-in guest flag |
| **Lost Sales** | `Revenue_Lost` | Order value lost when an order was `Returned` or `Cancelled` |

---

## 3. Gold (`scripts/gold.py`) — Business Summary Tables

Reads `data/silver_data.csv` and saves 14 summary CSV tables in `reports/`:

| Summary | What It Checks | Main Result |
| :--- | :--- | :--- |
| **Overall Sales** | Completed orders, units sold, revenue, and average order value | **870** completed orders, **2,361** units, **\$330,958.04** net revenue (**\$380.41** average order) |
| **Cities & Zones** | Net revenue and order count by city | **Bengaluru** leads revenue (**\$86,030.91**, 25.99% share); **Mumbai** leads order count (**245**) |
| **Categories & Top Products** | Revenue by product category and top 5 product SKUs | **Electronics** leads (**\$208,406.83**); `SKU-EL-102` is #1 (**\$106,781.90**) |
| **Monthly & Weekly Sales** | Sales by month and weekday vs. weekend | **January** was highest (**\$42,657.72**); weekdays made **\$261,549.49** vs. **\$69,408.55** on weekends |
| **Customer Groups** | Spending and repeat orders across `Loyalty`, `Regular`, `New`, `VIP` | **Loyalty** (**\$113,289.08**) and **Regular** (**\$109,086.25**, 40.19% repeat rate) bring most revenue |
| **Returns & Cancellations** | Share of completed, returned, cancelled, and pending orders | **77.96%** completed; returns (9.32%) and cancellations (8.42%) lost **\$90,833.69** |
| **Delivery Speed vs. Rating** | Average customer rating for 0 to 7 delivery days | Faster delivery gets higher ratings (**4.57** at 0 days down to **3.42** at 7 days) |
| **Discounts & Payments** | Order size by discount level and payment share by city | **UPI** is most used (**288** orders, 30.80% share); **Credit Card** has highest average order (**\$459.38**) |

---

## 4. BI (`scripts/bi.py`) — Charts

Reads `data/silver_data.csv` and the Gold CSV tables, and saves 11 chart images in `reports/`:

| Chart File | What It Shows |
| :--- | :--- |
| `01_kpi_summary.png` | Summary card of total orders, units, revenue, discounts, and average order value |
| `02_city_revenue.png` | Bar chart of net revenue and share (%) by city |
| `03_category_revenue.png` | Horizontal bar chart of net revenue by product category |
| `04_top5_skus.png` | Bar chart of the top 5 products by net revenue |
| `05_monthly_trend.png` | Line chart of monthly net revenue across 2025 |
| `06_day_of_week.png` | Bar chart of completed orders from Monday to Sunday |
| `07_segment_value.png` | Bar chart comparing total net revenue and average order value by customer group |
| `08_order_status.png` | Pie chart of completed, returned, cancelled, and pending orders |
| `09_delivery_vs_rating.png` | Line chart showing how average customer rating changes with delivery days |
| `10_discount_tier.png` | Bar chart of average net revenue per order across discount levels |
| `11_payment_by_city.png` | Stacked bar chart of payment method share (%) in each city |
