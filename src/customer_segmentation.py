
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset location
DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"

# Output directory
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 55)
print("       ENIGMA - CUSTOMER SEGMENTATION")
print("=" * 55)

# Load customer data
df = pd.read_csv(DATA_PATH)

# Convert total GMV to numeric
df["total_gmv"] = pd.to_numeric(
    df["total_gmv"], errors="coerce"
)

# Remove rows without spending information
df = df.dropna(subset=["total_gmv"]).copy()

# Calculate percentile thresholds
vip_limit = df["total_gmv"].quantile(0.95)
high_limit = df["total_gmv"].quantile(0.80)
mid_limit = df["total_gmv"].quantile(0.50)

# Assign customer segments
def assign_segment(spending):
    if spending >= vip_limit:
        return "VIP"
    elif spending >= high_limit:
        return "High"
    elif spending >= mid_limit:
        return "Mid"
    else:
        return "Low"

df["customer_segment"] = df["total_gmv"].apply(
    assign_segment
)

# Segment summary
summary = df.groupby("customer_segment").agg(
    Customers=("total_gmv", "count"),
    Average_Spending=("total_gmv", "mean"),
    Total_GMV=("total_gmv", "sum")
)

# Arrange segment order
summary = summary.reindex(["VIP", "High", "Mid", "Low"])

print("\nCUSTOMER SEGMENTATION RESULTS")
print("-" * 55)
print(summary.round(2).to_string())

# Calculate percentage contribution
summary["Customer_Percentage"] = (
    summary["Customers"] / len(df) * 100
)

summary["GMV_Percentage"] = (
    summary["Total_GMV"] / df["total_gmv"].sum() * 100
)

print("\nSEGMENT CONTRIBUTION")
print("-" * 55)
print(summary.round(2).to_string())

# Save customer segmentation
df.to_csv(
    OUTPUT_DIR / "customer_segments.csv",
    index=False
)

summary.to_csv(
    OUTPUT_DIR / "segment_summary.csv"
)

print("\nFiles saved successfully!")
print("Location: outputs/")
print("1. customer_segments.csv")
print("2. segment_summary.csv")

print("\nCustomer segmentation completed!")
