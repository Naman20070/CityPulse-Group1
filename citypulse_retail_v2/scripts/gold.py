from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent  # .../citypulse_retail_v2
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

SILVER_PATH = DATA_DIR / "silver_data.csv"

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DISCOUNT_TIER_ORDER = [
    "0% (Full Price)",
    "1%–10% (Low)",
    "11%–20% (Medium)",
    ">20% (Deep)",
]


def save_and_print(title, df, filename, index=False):
    print(f"\n=== {title} ===")
    print(df.to_string(index=index))
    out_path = REPORTS_DIR / filename
    df.to_csv(out_path, index=index)

def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SILVER_PATH)
    completed = df[df["Order_Status"] == "Completed"].copy()

    # 1. Executive Topline KPIs
    total_orders = len(completed)
    total_units = int(completed["Quantity"].sum())
    gross_rev = round(completed["Gross_Revenue"].sum(), 2)
    total_disc = round(completed["Discount_Amount"].sum(), 2)
    net_rev = round(completed["Net_Revenue"].sum(), 2)
    aov = round(completed["Net_Revenue"].mean(), 2)

    kpi_df = pd.DataFrame(
        [
            {"Metric": "Total Completed Orders", "Value": total_orders},
            {"Metric": "Total Units Sold", "Value": total_units},
            {"Metric": "Gross Revenue ($)", "Value": gross_rev},
            {"Metric": "Total Discount Amount ($)", "Value": total_disc},
            {"Metric": "Net Revenue ($)", "Value": net_rev},
            {"Metric": "Average Order Value ($)", "Value": aov},
        ]
    )
    save_and_print("1. Executive Topline KPIs", kpi_df, "gold_kpi_summary.csv")

    # 2. City & Zone Revenue Leaderboard
    city_df = (
        completed.groupby(["Store_Zone", "Store_City"], as_index=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
            AOV=("Net_Revenue", "mean"),
        )
        .sort_values("Net_Revenue", ascending=False)
    )
    city_df["Revenue_Share_Pct"] = (city_df["Net_Revenue"] / net_rev * 100).round(2)
    city_df[["Net_Revenue", "AOV"]] = city_df[["Net_Revenue", "AOV"]].round(2)
    save_and_print("2. City & Zone Revenue Leaderboard", city_df, "gold_city_leaderboard.csv")

    # 3. Category & Top 5 SKU Performance
    cat_df = (
        completed.groupby("Product_Category", as_index=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Units_Sold=("Quantity", "sum"),
            Avg_Discount_Pct=("Discount_Pct", lambda s: s.mean() * 100),
        )
        .sort_values("Net_Revenue", ascending=False)
    )
    cat_df[["Net_Revenue", "Avg_Discount_Pct"]] = cat_df[["Net_Revenue", "Avg_Discount_Pct"]].round(2)
    save_and_print("3a. Category Performance", cat_df, "gold_category_performance.csv")

    top_skus = (
        completed.groupby(["Product_SKU", "Product_Category"], as_index=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Units_Sold=("Quantity", "sum"),
            Order_Count=("Transaction_ID", "count"),
        )
        .sort_values("Net_Revenue", ascending=False)
        .head(5)
    )
    top_skus["Net_Revenue"] = top_skus["Net_Revenue"].round(2)
    save_and_print("3b. Top 5 SKUs by Net Revenue", top_skus, "gold_top5_skus.csv")

    # 4. Monthly Revenue Trend & MoM Growth
    monthly_df = (
        completed.groupby("Order_Month", as_index=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
        )
        .sort_values("Order_Month")
    )
    monthly_df["MoM_Growth_Pct"] = (monthly_df["Net_Revenue"].pct_change() * 100).round(2)
    monthly_df["Net_Revenue"] = monthly_df["Net_Revenue"].round(2)
    save_and_print("4. Monthly Revenue Trend & MoM Growth", monthly_df, "gold_monthly_trend.csv")

    # 5. Day-of-Week Shopping Behavior
    dow_df = (
        completed.groupby("Order_DayOfWeek")
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
            AOV=("Net_Revenue", "mean"),
        )
        .reindex(WEEKDAY_ORDER)
        .reset_index()
    )
    dow_df[["Net_Revenue", "AOV"]] = dow_df[["Net_Revenue", "AOV"]].round(2)
    save_and_print("5a. Day-of-Week Shopping Behavior", dow_df, "gold_day_of_week.csv")

    weekend_df = completed.groupby("Is_Weekend", as_index=False).agg(
        Order_Count=("Transaction_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
        AOV=("Net_Revenue", "mean"),
    )
    weekend_df["Day_Type"] = weekend_df["Is_Weekend"].map({False: "Weekday", True: "Weekend"})
    weekend_df = weekend_df[["Day_Type", "Order_Count", "Net_Revenue", "AOV"]]
    weekend_df[["Net_Revenue", "AOV"]] = weekend_df[["Net_Revenue", "AOV"]].round(2)
    save_and_print("5b. Weekend vs Weekday Comparison", weekend_df, "gold_weekend_vs_weekday.csv")

    # 6. Customer Segment Value & Repeat Rate
    seg_df = (
        completed.groupby("Customer_Segment", as_index=False)
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Total_Net_Revenue=("Net_Revenue", "sum"),
            AOV=("Net_Revenue", "mean"),
            Avg_Discount_Pct=("Discount_Pct", lambda s: s.mean() * 100),
        )
    )
    non_guest = completed[~completed["Is_Guest"]]
    cust_orders = non_guest.groupby(["Customer_Segment", "Customer_ID"]).size()
    repeat_rates = []
    for seg in seg_df["Customer_Segment"]:
        if seg in cust_orders.index.get_level_values(0):
            counts = cust_orders.loc[seg]
            rate = (counts > 1).sum() / len(counts) * 100
        else:
            rate = 0.0
        repeat_rates.append(round(rate, 2))
    seg_df["Repeat_Customer_Rate_Pct"] = repeat_rates
    seg_df[["Total_Net_Revenue", "AOV", "Avg_Discount_Pct"]] = seg_df[
        ["Total_Net_Revenue", "AOV", "Avg_Discount_Pct"]
    ].round(2)
    seg_df = seg_df.sort_values("Total_Net_Revenue", ascending=False)
    save_and_print("6. Customer Segment Value & Repeat Rate", seg_df, "gold_customer_segments.csv")

    # 7. Order Fulfillment & Return/Cancellation Audit (all orders)
    status_df = df.groupby("Order_Status", as_index=False).agg(
        Order_Count=("Transaction_ID", "count"),
        Gross_Revenue_Lost=("Revenue_Lost", "sum"),
    )
    status_df["Share_Pct"] = (status_df["Order_Count"] / len(df) * 100).round(2)
    status_df["Gross_Revenue_Lost"] = status_df["Gross_Revenue_Lost"].round(2)
    status_df = status_df.sort_values("Order_Count", ascending=False)
    save_and_print("7a. Order Status Distribution & Revenue Lost", status_df, "gold_order_status.csv")

    status_cat_pct = (
        pd.crosstab(df["Product_Category"], df["Order_Status"], normalize="index") * 100
    ).round(2)
    status_cat_pct["Gross_Revenue_Lost"] = (
        df.groupby("Product_Category")["Revenue_Lost"].sum().round(2)
    )
    save_and_print(
        "7b. Order Status (%) & Lost Revenue by Category",
        status_cat_pct,
        "gold_status_by_category.csv",
        index=True,
    )

    # 8. Delivery Speed vs. Customer Satisfaction (all orders)
    corr = df["Delivery_Days"].corr(df["Customer_Rating"])
    print(f"\n=== 8. Delivery Speed vs. Customer Satisfaction ===")
    print(f"Pearson correlation (Delivery_Days vs Customer_Rating): {corr:.4f}")
    delivery_df = (
        df.groupby("Delivery_Days", as_index=False)
        .agg(
            Mean_Customer_Rating=("Customer_Rating", "mean"),
            Order_Count=("Transaction_ID", "count"),
        )
        .sort_values("Delivery_Days")
    )
    delivery_df["Mean_Customer_Rating"] = delivery_df["Mean_Customer_Rating"].round(2)
    save_and_print("8. Delivery Days Breakdown", delivery_df, "gold_delivery_vs_rating.csv")

    # 9. Discount Tier Elasticity Analysis (completed orders)
    tier_df = (
        completed.groupby("Discount_Tier")
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Avg_Units_Per_Order=("Quantity", "mean"),
            Avg_Net_Revenue_Per_Order=("Net_Revenue", "mean"),
        )
        .reindex(DISCOUNT_TIER_ORDER)
        .reset_index()
    )
    tier_df[["Avg_Units_Per_Order", "Avg_Net_Revenue_Per_Order"]] = tier_df[
        ["Avg_Units_Per_Order", "Avg_Net_Revenue_Per_Order"]
    ].round(2)
    save_and_print("9. Discount Tier Elasticity", tier_df, "gold_discount_tiers.csv")

    # 10. Payment Method Adoption & City Cross-Tabulation (completed orders)
    pay_df = (
        completed.groupby("Payment_Method", as_index=False)
        .agg(
            Transaction_Count=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
            AOV=("Net_Revenue", "mean"),
        )
        .sort_values("Transaction_Count", ascending=False)
    )
    pay_df["Revenue_Share_Pct"] = (pay_df["Net_Revenue"] / net_rev * 100).round(2)
    pay_df[["Net_Revenue", "AOV"]] = pay_df[["Net_Revenue", "AOV"]].round(2)
    save_and_print("10a. Payment Method Adoption", pay_df, "gold_payment_methods.csv")

    pay_city_ct = (
        pd.crosstab(completed["Store_City"], completed["Payment_Method"], normalize="index") * 100
    ).round(2)
    save_and_print(
        "10b. Payment Method Share (%) by City",
        pay_city_ct,
        "gold_payment_by_city.csv",
        index=True,
    )


if __name__ == "__main__":
    main()