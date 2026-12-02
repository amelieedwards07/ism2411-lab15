from calendar import month_abbr, month_name
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd
import seaborn as sns


folder = Path(__file__).resolve().parent
charts = folder / "charts"
charts.mkdir(exist_ok=True)
df = pd.read_csv(folder / "data" / "clean_sales.csv", parse_dates=["order_date"])
sns.set_theme(style="whitegrid")
blue = "#206F87"
orange = "#B75129"


def save(fig, filename):
    fig.savefig(charts / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


# Q1. Which region generated the most revenue?
revenue_by_region = (
    df.groupby("region")["revenue"].sum().reset_index()
    .sort_values("revenue", ascending=False)
)
fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
# Seaborn barplot maps the region and revenue columns directly to the axes.
sns.barplot(data=revenue_by_region, x="region", y="revenue", color=blue, ax=ax)
bars = ax.containers[0]
bars[0].set_facecolor(orange)
ax.bar_label(bars, labels=[f"${value:,.0f}" for value in revenue_by_region["revenue"]], padding=4)
ax.set(title="Total revenue by region", xlabel="Region", ylabel="Total revenue ($)")
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.margins(y=0.15)
save(fig, "q1_revenue_by_region.png")
# South had the most revenue at $575,322.98.

# Q2. Which month brought in the most revenue?
df["month"] = df["order_date"].dt.month
monthly_revenue = df.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)
peak_month = monthly_revenue.idxmax()
peak_revenue = monthly_revenue.max()
monthly_average = monthly_revenue.mean()
fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
ax.plot(monthly_revenue.index, monthly_revenue, color=blue, marker="o")
ax.axhline(monthly_average, color="#555555", linestyle="--", label="Monthly average")
ax.scatter(peak_month, peak_revenue, color=orange, zorder=3)
ax.annotate(f"${peak_revenue:,.0f}", (peak_month, peak_revenue),
            xytext=(-5, 8), textcoords="offset points", ha="right")
ax.set_xticks(range(1, 13), month_abbr[1:])
ax.set(title="Monthly revenue trend", xlabel="Month", ylabel="Total revenue ($)")
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.margins(y=0.18)
ax.legend(loc="upper left")
save(fig, "q2_monthly_trend.png")
# December was the peak month at $198,798.23, or 31.2% above the monthly average.
print(f"Peak month: {month_name[peak_month]} ({peak_revenue / monthly_average - 1:.1%} above average)")

# Q3. What is a typical order worth, and how much do order values vary?
mean_order = df["revenue"].mean()
median_order = df["revenue"].median()
fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
ax.hist(df["revenue"], bins=20, color=blue, edgecolor="white")
ax.axvline(median_order, color=orange, linewidth=2, label=f"Median: ${median_order:,.2f}")
ax.axvline(mean_order, color="#222222", linestyle="--", label=f"Mean: ${mean_order:,.2f}")
ax.set(title="Order revenue distribution", xlabel="Revenue per order ($)", ylabel="Number of orders")
ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.legend()
save(fig, "q3_order_distribution.png")
print(f"Median order size: ${median_order:,.2f}")
print(f"Mean order size: ${mean_order:,.2f}")
# The distribution is right-skewed, so an analyst should use the median to
# describe a typical order because a small share of large orders pulls up the mean.

# Q4. Which product categories contribute the most revenue?
category_revenue = df.groupby("product_category")["revenue"].sum().sort_values()
fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
# Sorted horizontal bars make it easy to compare totals and read long category names.
bars = ax.barh(category_revenue.index, category_revenue, color=blue)
bars[-1].set_facecolor(orange)
ax.bar_label(bars, labels=[f"${value:,.0f}" for value in category_revenue], padding=4)
ax.set(title="Revenue by product category", xlabel="Total revenue ($)", ylabel="Product category")
ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.margins(x=0.20)
save(fig, "q4_custom.png")

# Exercise 6. Compare order volume and average order value across regions.
region_summary = df.groupby("region").agg(
    total_revenue=("revenue", "sum"),
    order_count=("order_id", "size"),
)
region_summary["average_order_value"] = region_summary["total_revenue"] / region_summary["order_count"]
print(region_summary.round(2).to_string())
# South had the most orders (1,457). North had the highest average
# order value ($423.03).

# Self-assessment
# 1. Q1 and Q4 highlight the leading bar and label the totals. Q2 highlights
#    December and shows the average as a dashed line. Q3 takes longer to read
#    because most orders are clustered near the center-left. A title that says
#    "A few large orders pull up the mean" would make the takeaway quicker.
#
# 2. Q1: South drove $575,322.98 in revenue, 26.6% above the $454,532.30
#    average per region.
#    Q2: December brought in $198,798.23, 31.2% above the $151,510.77
#    monthly average.
#    Q3: Mean order revenue was $388.99, about 172.0% above the $143.00
#    median, showing how much large orders pulled up the average.
#
# 3. The histogram took the most interpretation because a few large orders
#    raised the mean. For the capstone, I would look at the distribution and
#    compare the mean and median before deciding how to describe a typical order.
