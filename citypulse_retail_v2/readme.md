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

## 1. Bronze (`scripts/bronze.py`) — Data Cleaning

Reads `data/raw_data.csv` and saves clean data to `data/bronze_data.csv`:
- **Remove Duplicates:** Deleted exact duplicate rows and duplicate `Transaction_ID` entries.
- **Fix Text & City Names:** Trimmed extra spaces, fixed uppercase/lowercase differences, expanded payment short forms (`CC`, `DC`, `Wallet`), and corrected city spellings (`Mumabi` → `Mumbai`, `Bangalore` → `Bengaluru`, `New Delhi` → `Delhi`, `hyd` → `Hyderabad`).
- **Fix Dates:** Converted mixed date formats into a single standard date format and dropped missing or invalid dates.
- **Clean Numbers & Discounts:** Converted word numbers (`two`, `three`), removed `$` signs and `days` text, and converted all discounts into clean decimal values.
- **Handle Outliers & Missing Values:** Removed invalid quantities and filled missing fields (like `Store_Zone`, guest `Customer_ID`, prices, delivery days, and ratings) so no empty values remain.

## 2. Silver (`scripts/silver.py`) — Data Enrichment

Reads `data/bronze_data.csv` and adds new columns to `data/silver_data.csv`:
- **Revenue Columns:** `Gross_Revenue`, `Net_Revenue`, and `Discount_Amount`.
- **Date Columns:** `Order_Month`, `Order_DayOfWeek`, and `Is_Weekend`.
- **Helper Columns:** `Discount_Tier` (grouped discount ranges), `Is_Guest` (walk-in customer flag), and `Revenue_Lost` (revenue from returned or cancelled orders).
