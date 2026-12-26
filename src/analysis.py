"""
Sales Data Analytics — end-to-end analysis in plain, readable steps.

What this script does (read top to bottom, it is a story):
    1. Creates a small, clearly-labelled SAMPLE sales dataset (seeded, so
       everyone who runs it gets the same numbers). It imitates the shape
       of the famous "Superstore" retail dataset: order date, region,
       category, product, quantity, sales and profit.
    2. Cleans the data (dates, missing values, duplicates).
    3. Answers business questions with Pandas groupby:
       total revenue/profit, best category, best region, top products,
       monthly revenue trend, discount effect.
    4. Saves charts (PNG + SVG) and a cleaned CSV.
    5. Prints every KPI so the README numbers can be checked.

Run:  python src/analysis.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save charts to files, no window needed
import matplotlib.pyplot as plt

# Make every run produce the SAME sample data (important for learning).
rng = np.random.default_rng(seed=42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHART_DIR = os.path.join(BASE_DIR, "charts")


# ----------------------------------------------------------------------
# Step 1: Build the sample dataset
# ----------------------------------------------------------------------
def build_sample_dataset(n_orders: int = 1200) -> pd.DataFrame:
    """Create realistic-looking sample retail orders.

    NOTE: This is SAMPLE data generated for learning — it is not real
    company data. The columns match the Superstore dataset so the same
    code works on the real file later.
    """
    regions = ["South", "North", "East", "West", "Central"]
    # (category, product, base price, typical profit margin)
    catalogue = [
        ("Furniture", "Office Chair", 4500, 0.18),
        ("Furniture", "Study Table", 7200, 0.22),
        ("Furniture", "Bookshelf", 5800, 0.20),
        ("Technology", "Laptop", 55000, 0.12),
        ("Technology", "Smartphone", 22000, 0.10),
        ("Technology", "Headphones", 2500, 0.25),
        ("Technology", "Printer", 9500, 0.08),
        ("Office Supplies", "Notebook Pack", 350, 0.30),
        ("Office Supplies", "Pen Set", 220, 0.35),
        ("Office Supplies", "Desk Organizer", 650, 0.28),
        ("Home Appliances", "Mixer Grinder", 3800, 0.16),
        ("Home Appliances", "Air Cooler", 11500, 0.14),
    ]

    rows = []
    start = pd.Timestamp("2025-01-01")
    for order_id in range(1, n_orders + 1):
        category, product, base_price, margin = catalogue[
            rng.integers(0, len(catalogue))
        ]
        quantity = int(rng.integers(1, 6))
        # Price moves a little around the base price each order.
        unit_price = base_price * rng.normal(1.0, 0.08)
        discount = float(rng.choice([0, 0, 0.05, 0.10, 0.15, 0.25, 0.40]))
        sales = round(unit_price * quantity * (1 - discount), 2)
        # Big discounts eat the profit — sometimes profit goes negative.
        profit = round(sales * (margin - discount * 0.55), 2)
        order_date = start + pd.Timedelta(days=int(rng.integers(0, 365)))
        rows.append(
            {
                "order_id": order_id,
                "order_date": order_date,
                "region": rng.choice(regions),
                "category": category,
                "product": product,
                "quantity": quantity,
                "discount": discount,
                "sales": sales,
                "profit": profit,
            }
        )

    df = pd.DataFrame(rows)

    # Add a few realistic data problems so cleaning has something to fix:
    # 8 missing regions and 5 exact duplicate rows.
    df.loc[rng.choice(df.index, 8, replace=False), "region"] = np.nan
    df = pd.concat([df, df.sample(5, random_state=1)], ignore_index=True)
    return df


# ----------------------------------------------------------------------
# Step 2: Clean the data
# ----------------------------------------------------------------------
def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Fix the common problems: duplicates, missing values, date type."""
    before = len(df)
    df = df.drop_duplicates().copy()
    print(f"Removed {before - len(df)} duplicate rows")

    missing = int(df["region"].isna().sum())
    df["region"] = df["region"].fillna("Unknown")
    print(f"Filled {missing} missing regions with 'Unknown'")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df.sort_values("order_date").reset_index(drop=True)


# ----------------------------------------------------------------------
# Step 3: Answer business questions (KPIs)
# ----------------------------------------------------------------------
def analyse(df: pd.DataFrame) -> dict:
    """Compute the headline numbers. Returns a dict for the README."""
    kpis = {}
    kpis["orders"] = len(df)
    kpis["revenue"] = round(df["sales"].sum(), 2)
    kpis["profit"] = round(df["profit"].sum(), 2)
    kpis["profit_margin_pct"] = round(100 * df["profit"].sum() / df["sales"].sum(), 2)
    kpis["avg_order_value"] = round(df["sales"].mean(), 2)

    by_category = (
        df.groupby("category")[["sales", "profit"]]
        .sum()
        .sort_values("sales", ascending=False)
        .round(2)
    )
    by_region = (
        df.groupby("region")[["sales", "profit"]]
        .sum()
        .sort_values("sales", ascending=False)
        .round(2)
    )
    top_products = (
        df.groupby("product")["sales"].sum().sort_values(ascending=False).head(5).round(2)
    )
    monthly = df.groupby("month")["sales"].sum().round(2)
    # Do heavy discounts hurt profit? Compare average profit by discount.
    discount_effect = df.groupby("discount")["profit"].mean().round(2)

    print("\n--- KPIs ---")
    for key, value in kpis.items():
        print(f"{key}: {value}")
    print("\nRevenue & profit by category:\n", by_category)
    print("\nRevenue & profit by region:\n", by_region)
    print("\nTop 5 products by revenue:\n", top_products)
    print("\nMonthly revenue:\n", monthly)
    print("\nAverage profit by discount level:\n", discount_effect)

    kpis["best_category"] = by_category.index[0]
    kpis["best_region"] = by_region.index[0]
    kpis["top_product"] = top_products.index[0]
    kpis["best_month"] = monthly.idxmax().strftime("%Y-%m")
    kpis["best_month_revenue"] = float(monthly.max())
    return kpis


# ----------------------------------------------------------------------
# Step 4: Charts
# ----------------------------------------------------------------------
def save_charts(df: pd.DataFrame) -> None:
    os.makedirs(CHART_DIR, exist_ok=True)

    monthly = df.groupby("month")["sales"].sum()
    plt.figure(figsize=(9, 4))
    monthly.plot(marker="o")
    plt.title("Monthly revenue trend (sample data)")
    plt.ylabel("Revenue (Rs)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "monthly_revenue.png"))
    plt.savefig(os.path.join(CHART_DIR, "monthly_revenue.svg"))
    plt.close()

    by_category = df.groupby("category")["sales"].sum().sort_values()
    plt.figure(figsize=(8, 4))
    by_category.plot(kind="barh", color="#4C78A8")
    plt.title("Revenue by category (sample data)")
    plt.xlabel("Revenue (Rs)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "revenue_by_category.png"))
    plt.savefig(os.path.join(CHART_DIR, "revenue_by_category.svg"))
    plt.close()

    by_region = df.groupby("region")["profit"].sum().sort_values()
    plt.figure(figsize=(8, 4))
    by_region.plot(kind="barh", color="#54A24B")
    plt.title("Profit by region (sample data)")
    plt.xlabel("Profit (Rs)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "profit_by_region.png"))
    plt.savefig(os.path.join(CHART_DIR, "profit_by_region.svg"))
    plt.close()
    print(f"\nCharts saved in {CHART_DIR}")


def main() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    raw = build_sample_dataset()
    df = clean(raw)
    df.to_csv(os.path.join(DATA_DIR, "sample_sales_clean.csv"), index=False)
    print(f"Cleaned data saved: {len(df)} orders")
    analyse(df)
    save_charts(df)


if __name__ == "__main__":
    main()
