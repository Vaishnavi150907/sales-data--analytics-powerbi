# Power BI Dashboard Plan

> Status: **design + DAX measures documented.** No `.pbix` file exists yet —
> the dashboard will be built in Power BI Desktop from
> `data/sample_sales_clean.csv` following this plan. This file exists so the
> design decisions are recorded before building.

## Data model

- One fact table: `sales` (the cleaned CSV).
- Add a date table for time intelligence:
  `Calendar = CALENDAR(MIN(sales[order_date]), MAX(sales[order_date]))`
  with Year, Month, MonthName columns; relate `Calendar[Date]` →
  `sales[order_date]`.

## DAX measures

```dax
Total Revenue = SUM(sales[sales])

Total Profit = SUM(sales[profit])

Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)

Total Orders = COUNTROWS(sales)

Avg Order Value = DIVIDE([Total Revenue], [Total Orders], 0)

Revenue LY = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(Calendar[Date]))

Revenue Growth % = DIVIDE([Total Revenue] - [Revenue LY], [Revenue LY], 0)

Loss Orders = CALCULATE([Total Orders], sales[profit] < 0)
```

## Page layout (one page, top to bottom)

1. **KPI cards row:** Total Revenue · Total Profit · Profit Margin % ·
   Total Orders · Avg Order Value.
2. **Line chart:** Monthly revenue trend (Calendar Month vs Total Revenue).
3. **Bar chart:** Revenue by Category.
4. **Bar chart:** Profit by Region.
5. **Table:** Top 5 products by revenue with profit margin.
6. **Slicers:** Region, Category, Month — so a manager can filter live.

## Design choices to explain in interviews

- KPI cards first: decision-makers see headline numbers in 5 seconds.
- One page only: everything answers "how are sales, where, and why".
- Discount insight (25%+ discount = negative average profit) gets a
  conditional-format callout so it cannot be missed.
