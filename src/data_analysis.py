
import pandas as pd
import numpy as np
from pathlib import Path

# Project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# Load cleaned customer dataset
DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"

print("=" * 55)
print("       ENIGMA - CUSTOMER DATA ANALYSIS")
print("=" * 55)

# Read dataset
df = pd.read_csv(DATA_PATH)

# Check dataset
print("\n1. DATASET INFORMATION")
print("-" * 40)

print("Total customers:", len(df))
print("Total columns:", len(df.columns))

print("\nColumn names:")
print(df.columns.tolist())

# Spending columns
year_columns = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

# Convert spending values to numeric
for col in year_columns + ["total_gmv"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Customer spending analysis
print("\n2. CUSTOMER SPENDING ANALYSIS")
print("-" * 40)

print("Total GMV: ₹", round(df["total_gmv"].sum(), 2))
print("Average customer spending: ₹",
      round(df["total_gmv"].mean(), 2))

print("Highest customer spending: ₹",
      round(df["total_gmv"].max(), 2))

print("Lowest customer spending: ₹",
      round(df["total_gmv"].min(), 2))

# Year-wise spending analysis
print("\n3. YEAR-WISE SPENDING ANALYSIS")
print("-" * 40)

yearly_summary = pd.DataFrame({
    "Year": year_columns,
    "Total_Spending": [df[col].sum() for col in year_columns],
    "Average_Spending": [df[col].mean() for col in year_columns]
})

print(yearly_summary.to_string(index=False))

# Customer gender analysis
print("\n4. GENDER ANALYSIS")
print("-" * 40)

if "gender" in df.columns:
    print(df["gender"].value_counts(dropna=False))

# Outlier analysis
print("\n5. OUTLIER ANALYSIS")
print("-" * 40)

if "is_outlier" in df.columns:
    print("Outlier customers:", df["is_outlier"].sum())
    print("Non-outlier customers:",
          (~df["is_outlier"].fillna(False)).sum())

# Missing values
print("\n6. MISSING VALUE ANALYSIS")
print("-" * 40)

print(df.isnull().sum())

# Save yearly summary
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

yearly_summary.to_csv(
    OUTPUT_DIR / "yearly_spending_summary.csv",
    index=False
)

print("\nAnalysis completed successfully!")
print("Yearly summary saved inside the outputs folder.")
