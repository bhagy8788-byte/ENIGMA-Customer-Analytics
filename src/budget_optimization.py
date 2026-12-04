
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "outputs" / "customer_segments.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("       ENIGMA - MARKETING BUDGET OPTIMIZATION")
print("=" * 60)

# --------------------------------------------------
# 2. LOAD CUSTOMER SEGMENT DATA
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

# Automatically identify the segment column
possible_segment_columns = [
    "Customer_Segment",
    "Segment",
    "segment",
    "customer_segment"
]

segment_column = next(
    (col for col in possible_segment_columns if col in df.columns),
    None
)

if segment_column is None:
    raise ValueError(
        "Segment column not found. Available columns: "
        + str(df.columns.tolist())
    )

# Standardize column name
df.rename(columns={segment_column: "Customer_Segment"}, inplace=True)

# Check required columns
if "total_gmv" not in df.columns:
    raise ValueError("The total_gmv column is missing.")

if "idcustomer" not in df.columns:
    raise ValueError("The idcustomer column is missing.")

# --------------------------------------------------
# 3. CALCULATE CUSTOMER GROWTH
# --------------------------------------------------

original_data_path = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"

original_df = pd.read_csv(original_data_path)

year_columns = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

for col in year_columns:
    original_df[col] = pd.to_numeric(
        original_df[col], errors="coerce"
    ).fillna(0)

original_df["Growth_Percentage"] = (
    (original_df["Y6"] - original_df["Y1"])
    / original_df["Y1"].replace(0, pd.NA)
) * 100

growth_data = original_df[
    ["idcustomer", "Growth_Percentage"]
]

df = df.merge(
    growth_data,
    on="idcustomer",
    how="left"
)

# --------------------------------------------------
# 4. RECOMMEND MARKETING STRATEGY
# --------------------------------------------------

def recommend_strategy(row):

    segment = str(row["Customer_Segment"]).strip().upper()
    growth = row["Growth_Percentage"]

    if pd.isna(growth):
        growth = 0

    if segment in ["VIP", "HIGH"] and growth < 0:
        return "Win-Back Offers", "Highest"

    elif segment in ["MID", "LOW"] and growth > 0:
        return "Light Promotional Nudges", "Medium"

    elif segment in ["VIP", "HIGH"] and growth >= 0:
        return "Loyalty Rewards and Exclusive Benefits", "High"

    elif segment == "LOW" and growth <= 0:
        return "Minimal Marketing Spend", "Lowest"

    elif segment == "MID" and growth <= 0:
        return "Targeted Engagement Campaigns", "Medium"

    else:
        return "Personalized Marketing Campaign", "Medium"


df[["Recommended_Action", "Priority"]] = df.apply(
    lambda row: pd.Series(recommend_strategy(row)),
    axis=1
)

# --------------------------------------------------
# 5. GENERATE MARKETING BUDGET SUMMARY
# --------------------------------------------------

budget_summary = df.groupby(
    ["Customer_Segment", "Priority", "Recommended_Action"]
).agg(
    Customer_Count=("idcustomer", "count"),
    Average_GMV=("total_gmv", "mean"),
    Total_GMV=("total_gmv", "sum")
).reset_index()

# --------------------------------------------------
# 6. CALCULATE CUSTOMER AND GMV CONTRIBUTION
# --------------------------------------------------

total_customers = len(df)
total_gmv = df["total_gmv"].sum()

budget_summary["Customer_Percentage"] = (
    budget_summary["Customer_Count"] / total_customers
) * 100

budget_summary["GMV_Contribution_Percentage"] = (
    budget_summary["Total_GMV"] / total_gmv
) * 100

# --------------------------------------------------
# 7. SAVE RESULTS
# --------------------------------------------------

customer_strategy_path = OUTPUT_DIR / "customer_marketing_strategy.csv"
budget_summary_path = OUTPUT_DIR / "marketing_budget_summary.csv"

df.to_csv(customer_strategy_path, index=False)
budget_summary.to_csv(budget_summary_path, index=False)

# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\n1. CUSTOMER MARKETING STRATEGY")
print("-" * 60)

print(
    df[
        [
            "Customer_Segment",
            "Growth_Percentage",
            "Recommended_Action",
            "Priority"
        ]
    ].head(10).to_string(index=False)
)

print("\n2. MARKETING BUDGET SUMMARY")
print("-" * 60)

print(budget_summary.to_string(index=False))

print("\n3. OVERALL DATASET SUMMARY")
print("-" * 60)

print("Total Customers:", total_customers)
print("Total GMV: ₹", round(total_gmv, 2))

print("\n4. OUTPUT FILES")
print("-" * 60)

print("Customer strategy:", customer_strategy_path)
print("Budget summary:", budget_summary_path)

print("\n" + "=" * 60)
print("MARKETING BUDGET OPTIMIZATION COMPLETED!")
print("Results saved inside the outputs folder.")
print("=" * 60)
