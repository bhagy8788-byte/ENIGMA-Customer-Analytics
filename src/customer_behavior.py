
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"

# Output directory
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("       ENIGMA - CUSTOMER BEHAVIOR ANALYSIS")
print("=" * 60)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Spending columns
year_columns = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

for col in year_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 1. Year-wise spending analysis
print("\n1. YEAR-WISE CUSTOMER SPENDING")
print("-" * 50)

yearly_data = []

for year in year_columns:
    yearly_data.append({
        "Year": year,
        "Total_GMV": df[year].sum(),
        "Average_GMV": df[year].mean()
    })

yearly_summary = pd.DataFrame(yearly_data)

print(yearly_summary.round(2).to_string(index=False))

# Identify highest spending year
highest_year = yearly_summary.loc[
    yearly_summary["Total_GMV"].idxmax()
]

print("\nHighest spending year:", highest_year["Year"])

# 2. Cohort analysis
print("\n2. CUSTOMER COHORT ANALYSIS")
print("-" * 50)

if "cohort_year" in df.columns:

    cohort_summary = df.groupby("cohort_year").agg(
        Customers=("total_gmv", "count"),
        Average_Spending=("total_gmv", "mean"),
        Total_Spending=("total_gmv", "sum")
    )

    print(cohort_summary.round(2).to_string())

    cohort_summary.to_csv(
        OUTPUT_DIR / "cohort_analysis.csv"
    )

else:
    print("Cohort information not available.")

# 3. Gender analysis
print("\n3. GENDER ANALYSIS")
print("-" * 50)

if "gender" in df.columns:

    gender_summary = df.groupby("gender").agg(
        Customers=("total_gmv", "count"),
        Average_Spending=("total_gmv", "mean"),
        Total_Spending=("total_gmv", "sum")
    )

    print(gender_summary.round(2).to_string())

    gender_summary.to_csv(
        OUTPUT_DIR / "gender_analysis.csv"
    )

# 4. First order analysis
print("\n4. FIRST ORDER ANALYSIS")
print("-" * 50)

if "first_order_gmv" in df.columns:

    df["first_order_gmv"] = pd.to_numeric(
        df["first_order_gmv"], errors="coerce"
    )

    print(
        "Average first order GMV: ₹",
        round(df["first_order_gmv"].mean(), 2)
    )

    print(
        "Highest first order GMV: ₹",
        round(df["first_order_gmv"].max(), 2)
    )

# 5. Save yearly results
yearly_summary.to_csv(
    OUTPUT_DIR / "yearly_behavior_analysis.csv",
    index=False
)

print("\n" + "=" * 60)
print("CUSTOMER BEHAVIOR ANALYSIS COMPLETED!")
print("Results saved inside the outputs folder.")
print("=" * 60)
