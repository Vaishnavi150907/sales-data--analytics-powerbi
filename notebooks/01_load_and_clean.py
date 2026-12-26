"""Learning step 1: load the cleaned sample data and inspect it.

Run from the project root:  python notebooks/01_load_and_clean.py
First run src/analysis.py once so data/sample_sales_clean.csv exists.
Then try the TODOs yourself — answers are in LEARNING.md.
"""
import pandas as pd

df = pd.read_csv("data/sample_sales_clean.csv", parse_dates=["order_date"])

print("Shape (rows, columns):", df.shape)
print("\nColumns and types:\n", df.dtypes)
print("\nFirst 5 rows:\n", df.head())
print("\nMissing values per column:\n", df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())

# TODO 1: print total revenue using df["sales"].sum()
# TODO 2: print revenue by region using groupby
# TODO 3: print the product with highest total profit
