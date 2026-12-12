import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SILVER_PATH = os.path.join("data", "silver_data.csv")
REPORTS_DIR = "reports"


def save_chart(filename):
    """Apply tight layout, save figure to reports/, and close it."""
    plt.tight_layout()
    out_path = os.path.join(REPORTS_DIR, filename)
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved {out_path}")


def plot_kpi_summary(kpi_df):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.axis("off")
    ax.set_title("Executive Topline KPIs (Completed Orders)", fontsize=14, fontweight="bold", pad=12)

    formatted_rows = []
    for _, row in kpi_df.iterrows():
        metric = row["Metric"]
        val = row["Value"]
        val_str = f"${val:,.2f}" if "($)" in metric else f"{int(val):,}"
        formatted_rows.append([metric, val_str])

    table = ax.table(
        cellText=formatted_rows,
        colLabels=["Metric", "Value"],
        cellLoc="left",
        loc="center",
        colWidths=[0.6, 0.3],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)

    for (r, c), cell in table.get_celld().items():
        if r == 0:
            cell.set_facecolor("#1f4e78")
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#f4f7fa")

    save_chart("01_kpi_summary.png")


def plot_city_revenue(city_df):
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(city_df["Store_City"], city_df["Net_Revenue"], color="#2b7bba")
    ax.set_title("Net Revenue by Store City", fontsize=13, fontweight="bold")
    ax.set_xlabel("Store City")
    ax.set_ylabel("Net Revenue ($)")
    ax.set_ylim(0, city_df["Net_Revenue"].max() * 1.18)

    for bar, (_, row) in zip(bars, city_df.iterrows()):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h,
            f"${h:,.0f}\n({row['Revenue_Share_Pct']:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    save_chart("02_city_revenue.png")


def plot_category_revenue(cat_df):
    df_sorted = cat_df.sort_values("Net_Revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.barh(df_sorted["Product_Category"], df_sorted["Net_Revenue"], color="#3b9a9c")
    ax.set_title("Net Revenue by Product Category", fontsize=13, fontweight="bold")
    ax.set_xlabel("Net Revenue ($)")
    ax.set_ylabel("Product Category")
    ax.set_xlim(0, df_sorted["Net_Revenue"].max() * 1.18)

    for bar in bars:
        w = bar.get_width()
        ax.text(w, bar.get_y() + bar.get_height() / 2, f" ${w:,.0f}", va="center", fontsize=9)

    save_chart("03_category_revenue.png")


def plot_top5_skus(sku_df):
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(sku_df["Product_SKU"], sku_df["Net_Revenue"], color="#5c7cfa")
    ax.set_title("Top 5 Product SKUs by Net Revenue", fontsize=13, fontweight="bold")
    ax.set_xlabel("Product SKU")
    ax.set_ylabel("Net Revenue ($)")
    ax.set_ylim(0, sku_df["Net_Revenue"].max() * 1.15)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.0f}", ha="center", va="bottom", fontsize=9)

    save_chart("04_top5_skus.png")


def plot_monthly_trend(monthly_df):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly_df["Order_Month"], monthly_df["Net_Revenue"], marker="o", color="#1f4e78", linewidth=2)
    ax.set_title("Monthly Net Revenue Trend (2025) with MoM Growth", fontsize=13, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Net Revenue ($)")
    ax.set_ylim(0, monthly_df["Net_Revenue"].max() * 1.2)
    plt.xticks(rotation=45)

    for _, row in monthly_df.iterrows():
        mom = row["MoM_Growth_Pct"]
        label = f"${row['Net_Revenue']:,.0f}"
        if pd.notna(mom):
            label += f"\n({mom:+.1f}%)"
        ax.text(row["Order_Month"], row["Net_Revenue"] + 1200, label, ha="center", va="bottom", fontsize=8)

    save_chart("05_monthly_trend.png")


def plot_day_of_week(dow_df):
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(dow_df["Order_DayOfWeek"], dow_df["Order_Count"], color="#4c9f70")
    ax.set_title("Completed Order Count by Day of Week", fontsize=13, fontweight="bold")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Order Count")
    ax.set_ylim(0, dow_df["Order_Count"].max() * 1.15)
    plt.xticks(rotation=20)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"{int(h)}", ha="center", va="bottom", fontsize=9)

    save_chart("06_day_of_week.png")


def plot_segment_value(seg_df):
    x = np.arange(len(seg_df))
    width = 0.36

    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax2 = ax1.twinx()

    bars1 = ax1.bar(x - width / 2, seg_df["Total_Net_Revenue"], width, label="Net Revenue ($)", color="#2b7bba")
    bars2 = ax2.bar(x + width / 2, seg_df["AOV"], width, label="AOV ($)", color="#f28e2b")

    ax1.set_title("Net Revenue and AOV by Customer Segment", fontsize=13, fontweight="bold")
    ax1.set_xlabel("Customer Segment")
    ax1.set_ylabel("Total Net Revenue ($)", color="#2b7bba")
    ax2.set_ylabel("Average Order Value ($)", color="#f28e2b")
    ax1.set_xticks(x)
    ax1.set_xticklabels(seg_df["Customer_Segment"])
    ax1.set_ylim(0, seg_df["Total_Net_Revenue"].max() * 1.18)
    ax2.set_ylim(0, seg_df["AOV"].max() * 1.18)

    for bar in bars1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.0f}", ha="center", va="bottom", fontsize=8)
    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.0f}", ha="center", va="bottom", fontsize=8)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    save_chart("07_segment_value.png")


def plot_order_status(status_df):
    fig, ax = plt.subplots(figsize=(7, 5.5))
    colors = ["#4c9f70", "#e15759", "#f28e2b", "#76b7b2"]
    ax.pie(
        status_df["Order_Count"],
        labels=status_df["Order_Status"],
        autopct="%1.1f%%",
        startangle=140,
        colors=colors[: len(status_df)],
    )
    ax.set_title("Order Status Distribution", fontsize=13, fontweight="bold")
    save_chart("08_order_status.png")


def plot_delivery_vs_rating(delivery_df, silver_df):
    corr = silver_df["Delivery_Days"].corr(silver_df["Customer_Rating"])
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(
        delivery_df["Delivery_Days"],
        delivery_df["Mean_Customer_Rating"],
        marker="o",
        color="#d62728",
        linewidth=2,
    )
    ax.set_title(f"Mean Customer Rating by Delivery Days (r = {corr:.2f})", fontsize=13, fontweight="bold")
    ax.set_xlabel("Delivery Days")
    ax.set_ylabel("Mean Customer Rating (1–5)")
    ax.set_ylim(1.0, 5.2)
    ax.set_xticks(delivery_df["Delivery_Days"])

    for _, row in delivery_df.iterrows():
        ax.text(
            row["Delivery_Days"],
            row["Mean_Customer_Rating"] + 0.08,
            f"{row['Mean_Customer_Rating']:.2f}",
            ha="center",
            fontsize=9,
        )

    save_chart("09_delivery_vs_rating.png")


def plot_discount_tier(tier_df):
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(tier_df["Discount_Tier"], tier_df["Avg_Net_Revenue_Per_Order"], color="#7b68ee")
    ax.set_title("Average Net Revenue per Order by Discount Tier", fontsize=13, fontweight="bold")
    ax.set_xlabel("Discount Tier")
    ax.set_ylabel("Average Net Revenue per Order ($)")
    ax.set_ylim(0, tier_df["Avg_Net_Revenue_Per_Order"].max() * 1.15)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.2f}", ha="center", va="bottom", fontsize=9)

    save_chart("10_discount_tier.png")


def plot_payment_by_city(pay_city_df):
    ax = pay_city_df.plot(kind="bar", stacked=True, figsize=(9.5, 5.5), colormap="tab10")
    ax.set_title("Payment Method Share (%) by Store City", fontsize=13, fontweight="bold")
    ax.set_xlabel("Store City")
    ax.set_ylabel("Share of Completed Orders (%)")
    ax.set_ylim(0, 105)
    plt.xticks(rotation=0)
    ax.legend(title="Payment Method", bbox_to_anchor=(1.02, 1), loc="upper left")
    save_chart("11_payment_by_city.png")


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    silver_df = pd.read_csv(SILVER_PATH)

    kpi_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_kpi_summary.csv"))
    city_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_city_leaderboard.csv"))
    cat_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_category_performance.csv"))
    sku_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_top5_skus.csv"))
    monthly_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_monthly_trend.csv"))
    dow_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_day_of_week.csv"))
    seg_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_customer_segments.csv"))
    status_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_order_status.csv"))
    delivery_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_delivery_vs_rating.csv"))
    tier_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_discount_tiers.csv"))
    pay_city_df = pd.read_csv(os.path.join(REPORTS_DIR, "gold_payment_by_city.csv"), index_col=0)

    plot_kpi_summary(kpi_df)
    plot_city_revenue(city_df)
    plot_category_revenue(cat_df)
    plot_top5_skus(sku_df)
    plot_monthly_trend(monthly_df)
    plot_day_of_week(dow_df)
    plot_segment_value(seg_df)
    plot_order_status(status_df)
    plot_delivery_vs_rating(delivery_df, silver_df)
    plot_discount_tier(tier_df)
    plot_payment_by_city(pay_city_df)

    print("[Done] Generated all 11 BI charts in reports/")


if __name__ == "__main__":
    main()