
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ENIGMA | Customer Intelligence",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"
SEGMENT_PATH = BASE_DIR / "outputs" / "customer_segments.csv"

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1020;
    color: #ffffff;
}

[data-testid="stSidebar"] {
    background-color: #111a30;
}

.block-container {
    padding-top: 2rem;
}

h1, h2, h3 {
    color: #ffffff;
}

div[data-testid="stMetric"] {
    background: #17243d;
    border: 1px solid #293957;
    padding: 20px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #aab8d0;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD CUSTOMER DATA
# ==========================================

@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        return None, None

    df = pd.read_csv(DATA_PATH)

    for col in ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6", "total_gmv"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    segments = None

    if SEGMENT_PATH.exists():
        segments = pd.read_csv(SEGMENT_PATH)

    return df, segments


df, segments = load_data()

# ==========================================
# CHECK DATA
# ==========================================

if df is None:

    st.error(
        "Dataset not found. Please check the datasets folder "
        "and cleaned_customer_data (1).csv file."
    )

    st.stop()

if "total_gmv" not in df.columns:

    st.error("The total_gmv column is missing from the dataset.")
    st.stop()

# ==========================================
# CUSTOMER SEGMENTATION
# ==========================================

if segments is not None:

    possible_columns = [
        "Customer_Segment",
        "Segment",
        "segment",
        "customer_segment"
    ]

    segment_column = next(
        (c for c in possible_columns if c in segments.columns),
        None
    )

    if segment_column and "idcustomer" in segments.columns:

        segments = segments.rename(
            columns={segment_column: "Customer_Segment"}
        )

        if "idcustomer" in df.columns:
            df = df.merge(
                segments[["idcustomer", "Customer_Segment"]].drop_duplicates(
                    "idcustomer"
                ),
                on="idcustomer",
                how="left"
            )

if "Customer_Segment" not in df.columns:

    q50 = df["total_gmv"].quantile(0.50)
    q80 = df["total_gmv"].quantile(0.80)
    q95 = df["total_gmv"].quantile(0.95)

    df["Customer_Segment"] = "Low"
    df.loc[df["total_gmv"] >= q50, "Customer_Segment"] = "Mid"
    df.loc[df["total_gmv"] >= q80, "Customer_Segment"] = "High"
    df.loc[df["total_gmv"] >= q95, "Customer_Segment"] = "VIP"

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🌐 ENIGMA")
st.sidebar.caption("CUSTOMER INTELLIGENCE PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Customer Segmentation",
        "Customer Behavior",
        "Cohort Analysis",
        "Marketing Strategy"
    ]
)

st.sidebar.divider()
st.sidebar.info("Customer Analytics & Marketing Intelligence")

# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("📊 Customer Intelligence Dashboard")

    st.write(
        "Understand customer spending, identify valuable segments "
        "and discover marketing opportunities."
    )

    total_customers = len(df)
    total_gmv = df["total_gmv"].sum()
    avg_gmv = df["total_gmv"].mean()

    vip_count = (df["Customer_Segment"] == "VIP").sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", f"{total_customers:,}")
    c2.metric("Total GMV", f"₹{total_gmv / 10000000:.2f} Cr")
    c3.metric("Average GMV", f"₹{avg_gmv:,.0f}")
    c4.metric("VIP Customers", f"{vip_count:,}")

    st.divider()

    st.subheader("Year-wise Customer Spending")

    years = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

    available_years = [y for y in years if y in df.columns]

    if available_years:

        yearly = pd.DataFrame({
            "Year": available_years,
            "Total GMV": [
                df[y].sum() for y in available_years
            ]
        })

        fig = px.bar(
            yearly,
            x="Year",
            y="Total GMV",
            text_auto=".2s",
            title="Customer Spending Across Six Years"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1020",
            plot_bgcolor="#0b1020"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Customer Segment Distribution")

    segment_counts = df["Customer_Segment"].value_counts().reset_index()
    segment_counts.columns = ["Segment", "Customers"]

    fig = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        hole=0.5,
        title="Customer Segments"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1020"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# CUSTOMER SEGMENTATION
# ==========================================

elif page == "Customer Segmentation":

    st.title("👥 Customer Segmentation")

    st.write(
        "Customers are classified into VIP, High, Mid and Low "
        "segments based on spending percentiles."
    )

    summary = df.groupby("Customer_Segment").agg(
        Customers=("total_gmv", "count"),
        Average_GMV=("total_gmv", "mean"),
        Total_GMV=("total_gmv", "sum")
    ).reset_index()

    total = summary["Total_GMV"].sum()

    summary["GMV Contribution (%)"] = (
        summary["Total_GMV"] / total * 100
    )

    st.dataframe(
        summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        summary,
        x="Customer_Segment",
        y="Customers",
        color="Customer_Segment",
        title="Number of Customers in Each Segment"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#0b1020"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# CUSTOMER BEHAVIOR
# ==========================================

elif page == "Customer Behavior":

    st.title("📈 Customer Behavior Analysis")

    years = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]
    available_years = [y for y in years if y in df.columns]

    yearly = pd.DataFrame({
        "Year": available_years,
        "Total Spending": [df[y].sum() for y in available_years],
        "Average Spending": [df[y].mean() for y in available_years]
    })

    st.subheader("Year-wise Spending")

    fig = px.line(
        yearly,
        x="Year",
        y="Total Spending",
        markers=True,
        title="Customer Spending Trend"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#0b1020"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        yearly.round(2),
        use_container_width=True,
        hide_index=True
    )

    if "gender" in df.columns:

        st.subheader("Gender-wise Average Spending")

        gender_data = df.groupby("gender")["total_gmv"].mean().reset_index()

        fig = px.bar(
            gender_data,
            x="gender",
            y="total_gmv",
            title="Average Spending by Gender"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1020",
            plot_bgcolor="#0b1020"
        )

        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# COHORT ANALYSIS
# ==========================================

elif page == "Cohort Analysis":

    st.title("📅 Customer Cohort Analysis")

    if "cohort_year" in df.columns:

        cohort = df.groupby("cohort_year").agg(
            Customers=("total_gmv", "count"),
            Average_Spending=("total_gmv", "mean"),
            Total_Spending=("total_gmv", "sum")
        ).reset_index()

        st.dataframe(
            cohort.round(2),
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            cohort,
            x="cohort_year",
            y="Average_Spending",
            color="cohort_year",
            title="Average Spending by Customer Cohort"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1020",
            plot_bgcolor="#0b1020"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Cohort year information is unavailable.")

# ==========================================
# MARKETING STRATEGY
# ==========================================

elif page == "Marketing Strategy":

    st.title("🎯 Marketing Strategy & Recommendations")

    st.write(
        "Explore recommended marketing actions for each customer segment."
    )

    strategy_path = (
        BASE_DIR / "outputs" / "customer_marketing_strategy.csv"
    )

    if strategy_path.exists():

        strategy = pd.read_csv(strategy_path)

        st.dataframe(
            strategy.head(100),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Marketing Strategy CSV",
            data=strategy.to_csv(index=False),
            file_name="enigma_marketing_strategy.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Run budget_optimization.py to generate marketing "
            "recommendations first."
        )

    st.subheader("Segment-wise Marketing Recommendations")

    recommendations = pd.DataFrame({
        "Segment": ["VIP", "High", "Mid", "Low"],
        "Recommended Strategy": [
            "Exclusive loyalty rewards",
            "Retention and win-back offers",
            "Targeted promotional campaigns",
            "Low-cost engagement campaigns"
        ]
    })

    st.dataframe(
        recommendations,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# FOOTER
# ==========================================

st.sidebar.caption("ENIGMA | Customer Intelligence")
st.sidebar.caption("Educational Analytics Project")
