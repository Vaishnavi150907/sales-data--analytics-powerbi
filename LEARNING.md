# LEARNING.md — Study notes for Vaishu

Read this slowly. After this, you can explain the whole project yourself.

## The story in one line
"I analysed 1,200 sample retail orders with Python and SQL to find which
products, regions and discounts drive profit, and designed a Power BI
dashboard to present it."

## Step 1 — Data (`build_sample_dataset`)
- A **DataFrame** is a table in Python (rows + columns), like an Excel sheet.
- We generate sample data with a fixed **seed (42)**. Seed = starting number
  for random choices. Same seed → same data every run → numbers in README
  always match.
- Real projects load a CSV with `pd.read_csv(...)` instead. Everything after
  that stays the same.

## Step 2 — Cleaning (`clean`)
Real data is dirty. We fix three things:
1. **Duplicates:** `drop_duplicates()` — same order counted twice would
   inflate revenue.
2. **Missing values:** 8 orders had no region → filled with `"Unknown"`
   using `fillna()`. We do not delete rows, because their sales are real.
3. **Dates:** `pd.to_datetime()` converts text to real dates so we can group
   by month.

Interview line: "Cleaning first, analysis second — wrong data gives wrong
answers, however good the charts look."

## Step 3 — KPIs (`analyse`)
- **KPI** = Key Performance Indicator, the headline numbers.
- `df["sales"].sum()` = total revenue. `df["sales"].mean()` = average order.
- **Profit margin %** = profit ÷ revenue × 100. Ours is 7.52%, meaning
  ₹7.52 profit for every ₹100 of sales.

## Step 4 — groupby (most important concept)
`df.groupby("category")["sales"].sum()` means:
"Split rows into category groups, then add sales inside each group."
This one line answers "which category sells best?" The same pattern works
for region, product, month and discount — only the column name changes.

## Step 5 — Insights (numbers → decisions)
A data analyst's job is not charts; it is **recommendations**:
- Technology = 72% of revenue → protect laptop/smartphone stock first.
- Discount ≥ 25% → average profit negative → cap discounts below 15%.
- South region strongest → test new products there first.

## Step 6 — SQL (`sql/queries.sql`)
Same questions in SQL: `GROUP BY` in SQL = `groupby` in Pandas.
`RANK() OVER (PARTITION BY category ...)` ranks products inside each
category — a favourite interview topic called **window functions**.

## Step 7 — Power BI (`powerbi/dashboard_plan.md`)
- **DAX** is Power BI's formula language. `Total Revenue = SUM(sales[sales])`
  is a **measure** — it recalculates when slicers filter the page.
- Dashboard order: KPI cards → trend → category → region → top products.

## Practice checklist (tick when you can do it without looking)
- [ ] Run `python src/analysis.py` and explain each printed section
- [ ] Change seed to 7, see numbers change, explain why seed matters
- [ ] Write groupby for profit by product from memory
- [ ] Explain discount insight in 2 lines
- [ ] Write SQL query 2 and 4 from memory
- [ ] Explain what a DAX measure is

## Interview questions this project prepares you for
1. How do you clean a dataset? → Step 2 answer.
2. Pandas vs SQL — when which? → Python for exploration/charts, SQL for
   data stored in databases; logic is the same.
3. Tell me one insight from your project. → Discount insight (Step 5).
