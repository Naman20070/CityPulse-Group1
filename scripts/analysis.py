from pathlib import Path
import numpy as np
import pandas as pd


DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

SEGMENT_ORDER = ["VIP", "Loyalty", "Regular", "New"]
DISCOUNT_TIER_ORDER = [
    "0% (Full Price)",
    "1%-10% (Low)",
    "11%-20% (Medium)",
    ">20% (Deep)",
]


def classify_discount_tier(discount_pct):
    if discount_pct == 0.0:
        return "0% (Full Price)"
    if discount_pct <= 0.10:
        return "1%-10% (Low)"
    if discount_pct <= 0.20:
        return "11%-20% (Medium)"
    return ">20% (Deep)"


def load_data(cleaned_path):
    df = pd.read_csv(cleaned_path)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    completed = df[df["Order_Status"] == "Completed"].copy()
    completed["Discount_Amount"] = completed["Gross_Revenue"] - completed["Net_Revenue"]
    return df, completed


def analyze_topline_kpis(completed):
    total_completed_orders = int(len(completed))
    total_units_sold = int(completed["Quantity"].sum())
    gross_revenue = float(completed["Gross_Revenue"].sum())
    total_discount_amount = float(completed["Discount_Amount"].sum())
    net_revenue = float(completed["Net_Revenue"].sum())
    if total_completed_orders > 0:
        aov = net_revenue / total_completed_orders
    else:
        aov = 0.0

    kpi_df = pd.DataFrame(
        [
            {
                "Completed_Orders": total_completed_orders,
                "Total_Units_Sold": total_units_sold,
                "Gross_Revenue": round(gross_revenue, 2),
                "Total_Discount_Amount": round(total_discount_amount, 2),
                "Net_Revenue": round(net_revenue, 2),
                "AOV": round(aov, 2),
            }
        ]
    )
    print("=== 1. EXECUTIVE TOPLINE KPIs (COMPLETED ORDERS) ===")
    print(kpi_df.to_string(index=False))
    return net_revenue


def analyze_city_and_zone(completed, net_revenue):
    print("\n=== 2. CITY & ZONE REVENUE LEADERBOARD ===")
    city_lb = completed.groupby(["Store_Zone", "Store_City"], as_index=False).agg(
        Orders=("Transaction_ID", "count"),
        Units=("Quantity", "sum"),
        Gross_Revenue=("Gross_Revenue", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
    )
    city_lb["AOV"] = (city_lb["Net_Revenue"] / city_lb["Orders"]).round(2)
    city_lb["Revenue_Share_Pct"] = (city_lb["Net_Revenue"] / net_revenue * 100.0).round(2)
    city_lb = city_lb.sort_values("Net_Revenue", ascending=False).reset_index(drop=True)
    print(city_lb.to_string(index=False))

    zone_lb = completed.groupby("Store_Zone", as_index=False).agg(
        Orders=("Transaction_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
    )
    zone_lb["AOV"] = (zone_lb["Net_Revenue"] / zone_lb["Orders"]).round(2)
    zone_lb["Revenue_Share_Pct"] = (zone_lb["Net_Revenue"] / net_revenue * 100.0).round(2)
    zone_lb = zone_lb.sort_values("Net_Revenue", ascending=False).reset_index(drop=True)
    print("\nZone Leaderboard:")
    print(zone_lb.to_string(index=False))


def analyze_category_and_skus(completed, net_revenue):
    print("\n=== 3. CATEGORY & TOP SKU PERFORMANCE ===")
    cat_perf = completed.groupby("Product_Category", as_index=False).agg(
        Orders=("Transaction_ID", "count"),
        Units_Sold=("Quantity", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        Avg_Discount_Pct=("Discount_Pct", lambda s: round(float(s.mean()) * 100.0, 2)),
    )
    cat_perf["Revenue_Share_Pct"] = (cat_perf["Net_Revenue"] / net_revenue * 100.0).round(2)
    cat_perf = cat_perf.sort_values("Net_Revenue", ascending=False).reset_index(drop=True)
    print(cat_perf.to_string(index=False))

    top_skus = (
        completed.groupby(["Product_SKU", "Product_Category"], as_index=False)
        .agg(
            Orders=("Transaction_ID", "count"),
            Units_Sold=("Quantity", "sum"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .sort_values("Net_Revenue", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    print("\nTop 5 SKUs by Net Revenue:")
    print(top_skus.to_string(index=False))


def analyze_monthly_trend(completed):
    print("\n=== 4. MONTHLY REVENUE TREND & MoM GROWTH ===")
    months_2025 = []
    for m in range(1, 13):
        months_2025.append(f"2025-{m:02d}")

    monthly = (
        completed.groupby("Order_Month", as_index=False)
        .agg(
            Orders=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .set_index("Order_Month")
        .reindex(months_2025, fill_value=0)
        .reset_index()
        .rename(columns={"index": "Order_Month"})
    )
    monthly["MoM_Growth_Pct"] = (monthly["Net_Revenue"].pct_change() * 100.0).round(2)
    print(monthly.to_string(index=False))


def analyze_day_of_week(completed):
    print("\n=== 5. DAY-OF-WEEK SHOPPING BEHAVIOR ===")
    dow = (
        completed.groupby("Order_DayOfWeek", as_index=False)
        .agg(
            Orders=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .set_index("Order_DayOfWeek")
        .reindex(DAY_ORDER)
        .reset_index()
    )
    dow["AOV"] = (dow["Net_Revenue"] / dow["Orders"]).round(2)
    print(dow.to_string(index=False))

    completed_copy = completed.copy()
    completed_copy["Day_Type"] = np.where(
        completed_copy["Order_DayOfWeek"].isin(["Saturday", "Sunday"]),
        "Weekend",
        "Weekday",
    )
    wk_summary = completed_copy.groupby("Day_Type", as_index=False).agg(
        Orders=("Transaction_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
    )
    wk_summary["AOV"] = (wk_summary["Net_Revenue"] / wk_summary["Orders"]).round(2)
    print("\nWeekday vs Weekend:")
    print(wk_summary.to_string(index=False))


def analyze_customer_segments(completed):
    print("\n=== 6. CUSTOMER SEGMENT VALUE & REPEAT RATE ===")
    seg_summary = (
        completed.groupby("Customer_Segment", as_index=False)
        .agg(
            Completed_Orders=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
            Avg_Discount_Pct=("Discount_Pct", lambda s: round(float(s.mean()) * 100.0, 2)),
        )
        .set_index("Customer_Segment")
        .reindex(SEGMENT_ORDER)
        .reset_index()
    )
    seg_summary["AOV"] = (seg_summary["Net_Revenue"] / seg_summary["Completed_Orders"]).round(2)

    non_guest = completed[completed["Customer_ID"] != "GUEST"]
    repeat_map = {}
    for seg in SEGMENT_ORDER:
        seg_orders = non_guest[non_guest["Customer_Segment"] == seg]