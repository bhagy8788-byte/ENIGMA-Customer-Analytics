
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ENIGMA | Customer Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"
SEGMENT_PATH = BASE_DIR / "outputs" / "customer_segments.csv"

# =====================================================
# 2. FINANCE-STYLE COLOR THEME
# =====================================================

NAVY = "#101B2D"
CARD = "#172B3A"
GREEN = "#10B981"
GOLD = "#D6B36A"
WHITE = "#F1F5F9"
MUTED = "#A7B5C8"
BORDER = "#304253"

st.markdown(f"""
<style>

.stApp {{
    background-color: {NAVY};
    color: {WHITE};
}}

[data-testid="stHeader"] {{
    background-color: {NAVY};
}}

[data-testid="stSidebar"] {{
    background-color: {CARD};
    border-right: 1px solid {BORDER};
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
}}

h1, h2, h3 {{
    color: {WHITE} !important;
    font-weight: 700 !important;
}}

p, label {{
    color: {MUTED};
}}

div[data-testid="stMetric"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}}

div[data-testid="stMetricLabel"] {{
    color: {MUTED};
}}

div[data-testid="stMetricValue"] {{
    color: {GREEN};
    font-weight: 700;
}}

.stButton button {{
    background-color: {GREEN};
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}}

.stButton button:hover {{
    background-color: #059669;
    color: white;
}}

.stDownloadButton button {{
    background-color: {GOLD};
    color: {NAVY};
    border-radius: 8px;
    font-weight: bold;
}}

hr {{
    border-color: {BORDER};
}}

[data-testid="stDataFrame"] {{
    border: 1px solid {BORDER};
    border-radius: 10px;
}}

[data-testid="stSidebar"] label {{
    color: {WHITE};
}}

.enigma-subtitle {{
    color: {GOLD};
    font-size: 13px;
    letter-spacing: 3px;
    font-weight: 600;
}}

.enigma-card {{
    background: {CARD};
    padding: 18px;
    border-radius: 12px;
    border: 1px solid {BORDER};
}}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOAD DATA
# =====================================================

@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        return None, None

    df = pd.read_csv(DATA_PATH)

    numeric_columns = [
        "Y1", "Y2", "Y3", "Y4", "Y5", "Y6",
        "total_gmv"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0)

    segments = None

    if SEGMENT_PATH.exists():
        segments = pd.read_csv(SEGMENT_PATH)

    return df, segments


df, segments = load_data()

if df is None:
    st.error(
        "Dataset not found! Check that cleaned_customer_data (1).csv "
        "is inside the datasets folder."
    )
    st.stop()

if "total_gmv" not in df.columns:
    st.error("The total_gmv column is missing.")
    st.stop()


# =====================================================
# 4. CUSTOMER SEGMENTATION
# =====================================================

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
                segments[["idcustomer", "Customer_Segment"]]
                .drop_duplicates("idcustomer"),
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

df["Customer_Segment"] = df["Customer_Segment"].fillna("Unassigned")


# =====================================================
# 5. CHART THEME
# =====================================================

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=NAVY,
        plot_bgcolor=CARD,
        font=dict(
            color=WHITE,
            family="Arial"
        ),
        title_font=dict(
            color=GOLD,
            size=19
        ),
        margin=dict(l=20, r=20, t=60, b=30),
        legend_title_text=""
    )

    fig.update_xaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER
    )

    fig.update_yaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER
    )

    return fig


# =====================================================
# 6. SIDEBAR
# =====================================================

st.sidebar.markdown(
    f"""
    <h1 style="color:{GOLD}; margin-bottom:0;">ENIGMA</h1>
    <p style="color:{MUTED}; letter-spacing:2px; font-size:11px;">
    CUSTOMER INTELLIGENCE
    </p>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Customer Segmentation",
        "Customer Behavior",
        "Cohort Analysis",
        "Marketing Strategy"
    ]
)

st.sidebar.divider()

st.sidebar.markdown(
    f"""
    <p style="color:{GREEN}; font-weight:bold;">
    ● DATA ANALYTICS ACTIVE
    </p>
    <p style="font-size:11px; color:{MUTED};">
    ENIGMA CUSTOMER ANALYTICS PLATFORM<br>
    Educational Project
    </p>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 7. HEADER
# =====================================================

st.markdown(
    '<p class="enigma-subtitle">CUSTOMER INTELLIGENCE PLATFORM</p>',
    unsafe_allow_html=True
)


# =====================================================
# 8. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title("Executive Dashboard")

    st.write(
        "Monitor customer spending, discover valuable segments "
        "and understand business performance."
    )

    total_customers = len(df)
    total_gmv = df["total_gmv"].sum()
    average_gmv = df["total_gmv"].mean()

    vip_count = (
        df["Customer_Segment"] == "VIP"
    ).sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    c2.metric(
        "Total GMV",
        f"₹{total_gmv / 10000000:.2f} Cr"
    )

    c3.metric(
        "Average GMV",
        f"₹{average_gmv:,.0f}"
    )

    c4.metric(
        "VIP Customers",
        f"{vip_count:,}"
    )

    st.divider()

    # Yearly spending

    st.subheader("Financial Performance")

    years = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

    available_years = [
        y for y in years if y in df.columns
    ]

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
            title="Year-wise Customer Spending",
            color_discrete_sequence=[GREEN]
        )

        fig.update_traces(
            marker_line_color=GOLD,
            marker_line_width=1
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    # Segment distribution

    st.subheader("Customer Portfolio")

    segment_counts = (
        df["Customer_Segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = ["Segment", "Customers"]

    fig = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        hole=0.55,
        title="Customer Segment Distribution",
        color="Segment",
        color_discrete_map={
            "VIP": GOLD,
            "High": GREEN,
            "Mid": "#3B82F6",
            "Low": "#64748B",
            "Unassigned": "#94A3B8"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# =====================================================
# 9. CUSTOMER SEGMENTATION
# =====================================================

elif page == "Customer Segmentation":

    st.title("Customer Segmentation")

    st.write(
        "Analyze customers according to their historical spending value."
    )

    summary = df.groupby(
        "Customer_Segment"
    ).agg(
        Customers=("total_gmv", "count"),
        Average_GMV=("total_gmv", "mean"),
        Total_GMV=("total_gmv", "sum")
    ).reset_index()

    total_gmv = summary["Total_GMV"].sum()

    summary["GMV Contribution (%)"] = (
        summary["Total_GMV"] / total_gmv * 100
        if total_gmv else 0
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
        title="Customers by Segment",
        color_discrete_map={
            "VIP": GOLD,
            "High": GREEN,
            "Mid": "#3B82F6",
            "Low": "#64748B"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    fig = px.bar(
        summary,
        x="Customer_Segment",
        y="GMV Contribution (%)",
        color="Customer_Segment",
        title="GMV Contribution by Segment"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# =====================================================
# 10. CUSTOMER BEHAVIOR
# =====================================================

elif page == "Customer Behavior":

    st.title("Customer Behavior Analysis")

    years = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]

    available_years = [
        y for y in years if y in df.columns
    ]

    yearly = pd.DataFrame({
        "Year": available_years,
        "Total Spending": [
            df[y].sum() for y in available_years
        ],
        "Average Spending": [
            df[y].mean() for y in available_years
        ]
    })

    st.subheader("Spending Trends")

    fig = px.line(
        yearly,
        x="Year",
        y="Total Spending",
        markers=True,
        title="Customer Spending Growth",
        color_discrete_sequence=[GREEN]
    )

    fig.update_traces(
        line=dict(width=4),
        marker=dict(size=10, color=GOLD)
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.subheader("Year-wise Analysis")

    st.dataframe(
        yearly.round(2),
        use_container_width=True,
        hide_index=True
    )

    if "gender" in df.columns:

        st.subheader("Gender-wise Spending")

        gender_data = (
            df.groupby("gender")["total_gmv"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            gender_data,
            x="gender",
            y="total_gmv",
            title="Average Spending by Gender",
            color_discrete_sequence=[GOLD]
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


# =====================================================
# 11. COHORT ANALYSIS
# =====================================================

elif page == "Cohort Analysis":

    st.title("Customer Cohort Analysis")

    if "cohort_year" in df.columns:

        cohort = df.groupby(
            "cohort_year"
        ).agg(
            Customers=("total_gmv", "count"),
            Average_Spending=("total_gmv", "mean"),
            Total_Spending=("total_gmv", "sum")
        ).reset_index()

        st.subheader("Cohort Performance")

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
            title="Average Spending by Cohort",
            text_auto=".2s"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:

        st.warning("Cohort year data is unavailable.")


# =====================================================
# 12. MARKETING STRATEGY
# =====================================================

elif page == "Marketing Strategy":

    st.title("Marketing Strategy & Budget Insights")

    st.write(
        "Explore suggested customer retention and promotional strategies."
    )

    strategy_path = (
        BASE_DIR
        / "outputs"
        / "customer_marketing_strategy.csv"
    )

    if strategy_path.exists():

        strategy = pd.read_csv(strategy_path)

        st.subheader("Customer Marketing Recommendations")

        st.dataframe(
            strategy.head(100),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Marketing Strategy",
            data=strategy.to_csv(index=False),
            file_name="enigma_marketing_strategy.csv",
            mime="text/csv"
        )

        if "Priority" in strategy.columns:

            priority_data = (
                strategy["Priority"]
                .value_counts()
                .reset_index()
            )

            priority_data.columns = [
                "Priority", "Customers"
            ]

            fig = px.bar(
                priority_data,
                x="Priority",
                y="Customers",
                color="Priority",
                title="Marketing Priority Distribution"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

    else:

        st.info(
            "Marketing strategy file not found. "
            "Run python src/budget_optimization.py first."
        )

    st.divider()

    st.subheader("Recommended Marketing Actions")

    recommendations = pd.DataFrame({
        "Segment": ["VIP", "High", "Mid", "Low"],
        "Marketing Strategy": [
            "Exclusive Loyalty Rewards",
            "Retention and Win-Back Offers",
            "Targeted Promotional Campaigns",
            "Low-Cost Engagement Campaigns"
        ]
    })

    st.dataframe(
        recommendations,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 13. FOOTER
# =====================================================

st.divider()

st.markdown(
    f"""
    <div style="text-align:center; padding:15px;">
        <h3 style="color:{GOLD};">ENIGMA</h3>
        <p style="color:{MUTED}; font-size:12px;">
            Customer Intelligence & Marketing Analytics Platform
        </p>
        <p style="color:{MUTED}; font-size:11px;">
            Educational Project | Python • Pandas • Plotly • Streamlit
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
