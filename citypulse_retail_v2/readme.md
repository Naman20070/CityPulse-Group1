# City Pulse: Retail Analytics

A simple Python (`pandas`) data pipeline to clean and prepare 2025 retail order data across 5 cities (**Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**).

## Project Structure

```text
citypulse_retail_v2/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   └── raw_data.csv
├── scripts/
└── reports/
```

## Setup & Run

```bash
bash setup.sh
source .venv/bin/activate
python scripts/bronze.py
python scripts/silver.py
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
