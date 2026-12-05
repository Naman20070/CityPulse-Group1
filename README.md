# City Pulse —  Retail Analytics (`clean.py` & `analysis.py` Reference)

**City Pulse** is a Python (`pandas` and `numpy`) data engineering and analytics pipeline for processing retail transaction logs 

> Looking for the repository file structure, environment setup, and commands to run the project? See [PROJECT_GUIDE.md](PROJECT_GUIDE.md).

## Team

| Name      | Roll Number | Role   |
| --------- | ----------- | ------ |
| Naman     | AU25UG040   | Owner  |
| Sarang    | AU25UG054   | Member |
| Rehaan    | AU25UG046   | Member |
| Thanmayee | AU25UG049   | Member |
| Aayush    | AU25UG007   | Member |

---

## Pipeline Overview

```text
data/raw_data.csv ──▶ script/clean.py ──▶ data/cleaned_data.csv ──▶ script/analysis.py ──▶ Console Reports (10 KPIs & Tables)
```

1. **`script/clean.py`** ingests the raw CSV (`data/raw_data.csv`), removes duplicates, normalizes inconsistent text/dates/numbers, imputes missing values using business logic, engineers revenue and time features, asserts zero remaining nulls, and exports `data/cleaned_data.csv`.

2. **`script/analysis.py`** reads `data/cleaned_data.csv` and produces 10 structured business intelligence reports covering revenue, city/zone leaderboards, category/SKU performance, monthly growth, weekday/weekend trends, customer retention, returns/cancellations, delivery satisfaction, discount elasticity, and payment adoption.

---

## 1. `script/clean.py` — Data Cleaning & Feature Engineering

### What This File Does
`script/clean.py` transforms corrupted raw transaction logs into an analysis-ready dataset with zero missing values and standardized types. It reads `data/raw_data.csv`, applies 10 sequential cleaning and enrichment stages, validates data integrity (`assert remaining_nulls == 0`), writes `data/cleaned_data.csv`, and prints a cleaning audit log to the console.

### Module-Level Constants & Mappings

| Constant | Type | Purpose |
| :--- | :--- | :--- |
| `WORD_TO_NUMBER` | `dict[str, int]` | Maps English number words (`"one"` through `"ten"`) to integers `1`–`10` for parsing text-based `Quantity` values. |
| `PAYMENT_MAP` | `dict[str, str]` | Maps lowercase payment variants and abbreviations (`"cc"`, `"credit card"`, `"dc"`, `"debit card"`, `"wallet"`, `"digital wallet"`, `"upi"`, `"cash"`) to canonical tender names. |
| `CITY_MAP` | `dict[str, str]` | Normalizes city typos and aliases (`"mumabi"` → `"Mumbai"`, `"bangalore"` → `"Bengaluru"`, `"new delhi"` → `"Delhi"`, `"hyd"` → `"Hyderabad"`, plus canonical lowercase city names). |
| `ZONE_MAP` | `dict[str, str]` | Maps the 5 canonical cities to geographic regions (`Mumbai`/`Pune` → `"West"`, `Bengaluru`/`Hyderabad` → `"South"`, `Delhi` → `"North"`). |

### Functions in `script/clean.py`

#### `normalize_payment(value)`
- **Purpose:** Standardizes `Payment_Method` entries.
- **Behavior:**
  - Returns `"Unknown"` if `value` is `NaN` or empty after trimming whitespace.
  - Converts `value` to lowercase and looks it up in `PAYMENT_MAP` (e.g., `"cc"` → `"Credit Card"`, `"wallet"` → `"Digital Wallet"`).
  - Falls back to title-cased trimmed text for any unrecognized non-empty value.

#### `normalize_city(value)`
- **Purpose:** Standardizes `Store_City` names and fixes known typos/aliases.
- **Behavior:**
  - Returns `np.nan` if `value` is `NaN` or blank.
  - Looks up the trimmed lowercase string in `CITY_MAP` (e.g., `"bangalore"` → `"Bengaluru"`, `"hyd"` → `"Hyderabad"`).
  - Falls back to `.title()` if the city is not in `CITY_MAP`.

#### `normalize_segment(value)`
- **Purpose:** Standardizes `Customer_Segment` labels.
- **Behavior:**
  - Defaults `NaN` or blank values to `"Regular"`.
  - Explicitly preserves `"VIP"` in uppercase instead of `"Vip"`.
  - Formats all other segments in Title Case (`"Loyalty"`, `"Regular"`, `"New"`).

#### `parse_quantity(value)`
- **Purpose:** Converts mixed-format `Quantity` values into numeric floats (prior to outlier filtering and integer casting).
- **Behavior:**
  - Returns `np.nan` for missing values.
  - Checks `WORD_TO_NUMBER` for text numbers (e.g., `"two"` → `2.0`, `"three"` → `3.0`).
  - Attempts `float(text)`, returning `np.nan` if parsing fails.

#### `parse_price(value)`
- **Purpose:** Sanitizes currency-formatted `Unit_Price` strings into floats.
- **Behavior:**
  - Returns `np.nan` for missing values.
  - Removes `"$"` symbols and `","` thousands separators, trims whitespace, and casts to `float` (returns `np.nan` on `ValueError`).

#### `parse_delivery_days(value)`
- **Purpose:** Extracts numeric lead times from `Delivery_Days` values.
- **Behavior:**
  - Returns `np.nan` for missing values.
  - Strips `"days"` and `"day"` suffixes (case-insensitive) and whitespace, then casts to `float` (returns `np.nan` on `ValueError`).

#### `parse_discount(value)`
- **Purpose:** Normalizes `Discount_Pct` into clean decimal fractions between `0.0` and `0.80`.
- **Behavior:**
  - Returns `0.0` for `NaN` or blank values.
  - If the string ends with `"%"` (e.g., `"15%"`), strips `"%"` and divides by `100.0`.
  - Otherwise parses as `float`; if the number is `> 1.0` (e.g., `10`), divides by `100.0` to convert from percentage points to a decimal fraction.
  - Resets out-of-range rates (`< 0.0` or `> 0.80`) to `0.0`.
  - Rounds valid rates to 4 decimal places.

#### `main()`
- **Purpose:** Orchestrates the end-to-end 10-step cleaning pipeline from `data/raw_data.csv` to `data/cleaned_data.csv`.
- **Pipeline Steps Executed Inside `main()`:**
  1. **Deduplication:** Removes exact duplicate rows (`drop_duplicates()`), then removes duplicate `Transaction_ID` entries keeping the `"first"` record.
  2. **Whitespace & Text Casing Standardization:** Strips whitespace across all `object` columns; standardizes `Customer_Segment` (`normalize_segment`), `Product_Category` (`.title()`), `Order_Status` (`.title()`), and `Payment_Method` (`normalize_payment`).
  3. **Store City Normalization:** Applies `normalize_city` to `Store_City`.
  4. **Multi-Format Date Parsing & Validation:** Parses `Order_Date` with `pd.to_datetime(..., format="mixed", dayfirst=True, errors="coerce")` and drops rows with unparseable/null dates (`NaT`).
  5. **Numeric String Sanitization:** Applies `parse_quantity`, `parse_price`, and `parse_delivery_days` to `Quantity`, `Unit_Price`, and `Delivery_Days`.
  6. **Discount Percentage Normalization:** Applies `parse_discount` to `Discount_Pct`.
  7. **Domain-Driven Missing Value Imputation:**
     - Imputes missing/blank `Store_Zone` from `Store_City` using `ZONE_MAP` (falls back to `"Unknown"`).
     - Fills missing/blank `Customer_ID` with `"GUEST"` and re-normalizes `Customer_Segment`.
     - Converts `Unit_Price <= 0` to `NaN`, then imputes missing prices using the median `Unit_Price` per `Product_SKU` (with overall median fallback), rounded to 2 decimal places.
  8. **Quantity & Delivery Outlier Handling:**
     - Drops rows where `Quantity <= 0` or `Quantity > 100`, then casts `Quantity` to `int`.
     - Converts negative `Delivery_Days` (`< 0`) to `NaN` and imputes missing values with the rounded column median as `int`.
  9. **Customer Rating Validation & Imputation:**
     - Sets out-of-range `Customer_Rating` values (`< 1.0` or `> 5.0`) to `NaN`.
     - Imputes missing ratings with the median rating per `Product_Category` (overall median fallback), rounded to 1 decimal place.
  10. **Feature Engineering, Validation & Export:**
      - Adds `Gross_Revenue` (`round(Quantity * Unit_Price, 2)`).
      - Adds `Net_Revenue` (`round(Gross_Revenue * (1.0 - Discount_Pct), 2)`).
      - Adds `Order_Month` (`YYYY-MM`) and `Order_DayOfWeek` (weekday name).
      - Asserts `remaining_nulls == 0`, exports `data/cleaned_data.csv`, and prints the **City Pulse Cleaning Audit Log**.

---

## 2. `script/analysis.py` — Commercial & Operational Analytics

### What This File Does
`script/analysis.py` ingests `data/cleaned_data.csv`, parses `Order_Date`, isolates `"Completed"` orders for commercial/revenue KPIs (while using the full dataset for fulfillment status, delivery-vs-rating correlation, and city payment mix), and prints **10 formatted analytical reports** to stdout.

### Module-Level Constants

| Constant | Type | Purpose |
| :--- | :--- | :--- |
| `DAY_ORDER` | `list[str]` | Ordered list from `"Monday"` to `"Sunday"` used to sort day-of-week reports chronologically. |
| `SEGMENT_ORDER` | `list[str]` | Canonical display order for customer tiers: `["VIP", "Loyalty", "Regular", "New"]`. |
| `DISCOUNT_TIER_ORDER` | `list[str]` | Canonical display order for discount brackets: `["0% (Full Price)", "1%-10% (Low)", "11%-20% (Medium)", ">20% (Deep)"]`. |

### Functions in `script/analysis.py`

#### `classify_discount_tier(discount_pct)`
- **Purpose:** Categorizes a decimal discount rate into a human-readable promotional tier.
- **Behavior:**
  - `0.0` → `"0% (Full Price)"`
  - `<= 0.10` → `"1%-10% (Low)"`
  - `<= 0.20` → `"11%-20% (Medium)"`
  - `> 0.20` → `">20% (Deep)"`

#### `main()`
- **Purpose:** Loads `data/cleaned_data.csv` and computes/prints all 10 analytical sections in sequence.
- **Analytical Sections Computed Inside `main()`:**
  1. **Executive Topline KPIs (`Completed` orders):** Computes `Completed_Orders`, `Total_Units_Sold`, `Gross_Revenue`, `Total_Discount_Amount`, `Net_Revenue`, and `AOV` (Average Order Value).
  2. **City & Zone Revenue Leaderboard (`Completed` orders):** Ranks `(Store_Zone, Store_City)` and `Store_Zone` by `Net_Revenue`, including `Orders`, `Units` (city table), `Gross_Revenue` (city table), `AOV`, and `Revenue_Share_Pct`.
  3. **Category & Top SKU Performance (`Completed` orders):** Aggregates `Orders`, `Units_Sold`, `Net_Revenue`, `Avg_Discount_Pct`, and `Revenue_Share_Pct` by `Product_Category`, followed by the **Top 5 SKUs** ranked by `Net_Revenue`.
  4. **Monthly Revenue Trend & MoM Growth (`Completed` orders):** Groups across all 12 months (`2025-01` through `2025-12`, filling missing months with `0`) and calculates `MoM_Growth_Pct` via `.pct_change()`.
  5. **Day-of-Week Shopping Behavior (`Completed` orders):** Compares `Orders`, `Net_Revenue`, and `AOV` across `DAY_ORDER`, then contrasts `"Weekend"` (`Saturday`, `Sunday`) vs. `"Weekday"` (`Monday`–`Friday`).
  6. **Customer Segment Value & Repeat Rate (`Completed` orders):** Compares `SEGMENT_ORDER` tiers across `Completed_Orders`, `Net_Revenue`, `Avg_Discount_Pct`, `AOV`, and `Repeat_Customer_Rate_Pct` (share of non-`"GUEST"` customers with more than 1 completed order).
  7. **Order Fulfillment & Return/Cancellation Audit (All orders):** Calculates percentage shares of `Order_Status` (`Completed`, `Returned`, `Cancelled`, `Pending`) overall and per `Product_Category` (`pd.crosstab`), plus total `Gross_Revenue` lost to `Returned` and `Cancelled` orders.
  8. **Delivery Speed vs. Customer Satisfaction (All orders):** Computes the Pearson correlation (`df["Delivery_Days"].corr(df["Customer_Rating"])`) and prints `Orders` and `Mean_Rating` for each `Delivery_Days` value between `0` and `7`.
  9. **Discount Tier Elasticity Analysis (`Completed` orders):** Uses `classify_discount_tier` to compare `Orders`, `Avg_Units_Per_Order`, `Avg_Net_Rev_Per_Order`, and `Total_Net_Revenue` across `DISCOUNT_TIER_ORDER`.
  10. **Payment Method Adoption & City Cross-Tabulation:** Computes `Transactions`, `Net_Revenue`, `Revenue_Share_Pct`, and `AOV` by `Payment_Method` on completed orders, then prints a row-normalized `pd.crosstab()` showing `Payment_Method` share (%) per `Store_City` across all orders.
