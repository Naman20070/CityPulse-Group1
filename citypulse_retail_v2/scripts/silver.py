from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent  # .../citypulse_retail_v2
DATA_DIR = BASE_DIR / "data"

BRONZE_PATH = DATA_DIR / "bronze_data.csv"
SILVER_PATH = DATA_DIR / "silver_data.csv"

DISCOUNT_BINS = [-0.01, 0.0, 0.10, 0.20, 1.0]
DISCOUNT_LABELS = [
    "0% (Full Price)",
    "1%–10% (Low)",
    "11%–20% (Medium)",
    ">20% (Deep)",
]
WEEKEND_DAYS = {"Saturday", "Sunday"}
LOST_STATUSES = {"Returned", "Cancelled"}


def main():
    df = pd.read_csv(BRONZE_PATH)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    print(f"[Start] Loaded {len(df)} bronze rows")

    # 1. Revenue features
    df["Gross_Revenue"] = (df["Quantity"] * df["Unit_Price"]).round(2)
    df["Net_Revenue"] = (df["Gross_Revenue"] * (1 - df["Discount_Pct"])).round(2)
    df["Discount_Amount"] = (df["Gross_Revenue"] - df["Net_Revenue"]).round(2)

    # 2. Calendar features
    df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
    df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()
    df["Is_Weekend"] = df["Order_DayOfWeek"].isin(WEEKEND_DAYS)

    # 3. Discount tier feature
    df["Discount_Tier"] = pd.cut(
        df["Discount_Pct"],
        bins=DISCOUNT_BINS,
        labels=DISCOUNT_LABELS,
    ).astype(str)

    # 4. Customer flag
    df["Is_Guest"] = df["Customer_ID"] == "GUEST"

    # 5. Revenue loss feature
    df["Revenue_Lost"] = 0.0
    lost_mask = df["Order_Status"].isin(LOST_STATUSES)
    df.loc[lost_mask, "Revenue_Lost"] = df.loc[lost_mask, "Gross_Revenue"]

    # 6. Round monetary columns, verify zero nulls, and export
    money_cols = ["Unit_Price", "Gross_Revenue", "Net_Revenue", "Discount_Amount", "Revenue_Lost"]
    df[money_cols] = df[money_cols].round(2)

    remaining_nulls = int(df.isna().sum().sum())
    print(f"Remaining null values: {remaining_nulls}")
    if remaining_nulls > 0:
        raise ValueError("Silver data contains null values!")

    print(f"Final shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

    df.to_csv(SILVER_PATH, index=False)
    print(f"[Done] Saved enriched data to {SILVER_PATH}")


if __name__ == "__main__":
    main()