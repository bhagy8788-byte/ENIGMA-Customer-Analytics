
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"
SEGMENT_PATH = BASE_DIR / "outputs" / "customer_segments.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 55)
print("       ENIGMA - DATA VISUALIZATION")
print("=" * 55)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)
segments = pd.read_csv(SEGMENT_PATH)

# Identify the customer segment column
possible_columns = [
    "Customer_Segment",
    "Segment",
    "segment",
    "customer_segment"
]

segment_column = next(
    (col for col in possible_columns if col in segments.columns),
    None
)

if segment_column is None:
    raise ValueError(
        "Segment column not found: "
        + str(segments.columns.tolist())
    )

segments.rename(
    columns={segment_column: "Customer_Segment"},
    inplace=True
)

# --------------------------------------------------
# 3. YEAR-WISE SPENDING CHART
# --------------------------------------------------

year_columns = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

for col in year_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

yearly_spending = df[year_columns].sum()

plt.figure(figsize=(9, 5))
yearly_spending.plot(kind="bar")

plt.title("Year-wise Customer Spending")
plt.xlabel("Year")
plt.ylabel("Total GMV (₹)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "yearly_spending.png", dpi=300)
plt.close()

print("1. Year-wise spending chart created.")

# --------------------------------------------------
# 4. CUSTOMER SEGMENTATION CHART
# --------------------------------------------------

segment_counts = segments["Customer_Segment"].value_counts()

plt.figure(figsize=(8, 5))
segment_counts.plot(kind="bar")

plt.title("Customer Segmentation Analysis")
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "customer_segments.png", dpi=300)
plt.close()

print("2. Customer segmentation chart created.")

# --------------------------------------------------
# 5. COHORT ANALYSIS CHART
# --------------------------------------------------

if "cohort_year" in df.columns:

    cohort_data = df.groupby("cohort_year")["total_gmv"].mean()

    plt.figure(figsize=(8, 5))
    cohort_data.plot(kind="bar")

    plt.title("Average Spending by Customer Cohort")
    plt.xlabel("Cohort Year")
    plt.ylabel("Average Spending (₹)")
    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "cohort_analysis.png", dpi=300)
    plt.close()

    print("3. Cohort analysis chart created.")

# --------------------------------------------------
# 6. GENDER ANALYSIS CHART
# --------------------------------------------------

if "gender" in df.columns:

    gender_data = df.groupby("gender")["total_gmv"].mean()

    plt.figure(figsize=(8, 5))
    gender_data.plot(kind="bar")

    plt.title("Average Spending by Gender")
    plt.xlabel("Gender")
    plt.ylabel("Average Spending (₹)")
    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "gender_analysis.png", dpi=300)
    plt.close()

    print("4. Gender analysis chart created.")

# --------------------------------------------------
# 7. COMPLETION
# --------------------------------------------------

print("\n" + "=" * 55)
print("ALL VISUALIZATIONS CREATED SUCCESSFULLY!")
print("Charts saved in:", OUTPUT_DIR)
print("=" * 55)
