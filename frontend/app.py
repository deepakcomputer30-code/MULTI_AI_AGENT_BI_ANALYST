
import sys
import hashlib
from pathlib import Path
from io import BytesIO

import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------
# PROJECT CONFIGURATION
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from workflow.graph import run_multi_agent_system


UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Multi-Agent BI Analyst",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: #E5E7EB;
}

[data-testid="stSidebar"] {
    background-color: #111C2F;
    border-right: 1px solid #263449;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

.main-header {
    font-size: 32px;
    font-weight: 750;
    color: #F8FAFC;
    letter-spacing: -1px;
}

.sub-header {
    color: #94A3B8;
    font-size: 14px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #F1F5F9;
    margin-top: 10px;
}

.metric-card {
    background: linear-gradient(135deg, #172B45, #142238);
    border: 1px solid #29415F;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
}

.metric-label {
    color: #9DB2CC;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 750;
    margin-top: 10px;
}

.metric-note {
    color: #75D6A0;
    font-size: 12px;
    margin-top: 5px;
}

.status-pill {
    background-color: #123B35;
    color: #6EE7B7;
    border-radius: 20px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 700;
}

div[data-testid="stMetric"] {
    background-color: #172B45;
    border: 1px solid #29415F;
    padding: 16px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #AFC2D8;
}

div[data-testid="stMetricValue"] {
    color: white;
}

div[data-testid="stTabs"] button {
    color: #AFC2D8;
    font-weight: 600;
}

.stButton button {
    border-radius: 9px;
    font-weight: 650;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# PLOTLY THEME
# --------------------------------

CHART_TEMPLATE = "plotly_dark"

CHART_COLORS = [
    "#38BDF8",
    "#818CF8",
    "#34D399",
    "#FBBF24",
    "#F472B6",
    "#A78BFA"
]


# --------------------------------
# HELPER FUNCTIONS
# --------------------------------

def money(value):
    return f"₹{value:,.0f}"


def prepare_business_data(data):

    df = data.copy()

    numeric_columns = ["quantity", "price", "cost"]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

    df = df.dropna(
        subset=["quantity", "price", "cost"]
    ).copy()

    if "revenue" in df.columns:
        df["revenue"] = pd.to_numeric(
            df["revenue"], errors="coerce"
        )
    else:
        df["revenue"] = df["quantity"] * df["price"]

    df = df.dropna(subset=["revenue"]).copy()

    df["total_cost"] = df["quantity"] * df["cost"]
    df["profit"] = df["revenue"] - df["total_cost"]

    if "order_status" in df.columns:
        df = df[
            df["order_status"].astype(str).str.lower()
            != "cancelled"
        ].copy()

    if "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(
            df["order_date"], errors="coerce"
        )

    return df


def make_chart(fig):

    fig.update_layout(
        template=CHART_TEMPLATE,
        paper_bgcolor="#142238",
        plot_bgcolor="#142238",
        font=dict(
            color="#DCE6F1",
            family="Arial"
        ),
        margin=dict(l=20, r=20, t=65, b=30),
        title_font=dict(size=17),
        legend_title_text=""
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#293B52",
        zeroline=False
    )

    return fig


# --------------------------------
# SIDEBAR
# --------------------------------

with st.sidebar:

    st.markdown("## 🤖 Multi-Agent BI")

    st.caption("Enterprise Business Intelligence Platform")

    st.divider()

    st.markdown("### System Status")

    st.success("Streamlit Interface Ready")
    st.success("LangGraph Workflow Configured")

    st.info(
        "Groq connectivity is verified when an analysis runs."
    )

    st.divider()

    st.markdown("### AI Agents")

    st.markdown("""
    - 🧠 Supervisor Agent
    - 📊 Data Analyst Agent
    - 🗄️ SQL Agent
    - 📈 BI Agent
    - 🎨 Visualization Agent
    - 📝 Report Writer Agent
    """)

    st.divider()

    st.caption("Built with Python • Groq • LangGraph • Plotly")


# --------------------------------
# HEADER
# --------------------------------

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.markdown(
        '<div class="main-header">Business Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-header">AI-powered business analytics and multi-agent intelligence</div>',
        unsafe_allow_html=True
    )

with header_col2:

    st.markdown(
        '<div style="text-align:right; padding-top:12px;">'
        '<span class="status-pill">● WORKSPACE</span>'
        '</div>',
        unsafe_allow_html=True
    )

st.divider()


# --------------------------------
# FILE UPLOAD
# --------------------------------

st.markdown(
    '<div class="section-title">📂 Dataset Workspace</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload your business dataset",
    type=["csv", "xlsx"],
    help="Supported formats: CSV and Excel"
)


if uploaded_file is None:

    st.info(
        "Upload a CSV or Excel file to start your business analysis."
    )

    st.markdown("""
    ### Platform capabilities

    - Upload and preview business datasets.
    - Generate SQL using an AI agent.
    - Calculate business KPIs.
    - Create interactive visualizations.
    - Generate AI-powered business reports.
    - Coordinate six specialized AI agents.
    """)

    st.stop()


# --------------------------------
# READ DATASET
# --------------------------------

try:

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()[:12]

    safe_name = Path(uploaded_file.name).stem

    file_path = UPLOAD_DIR / (
        f"{safe_name}_{file_hash}.csv"
    )

    if uploaded_file.name.lower().endswith(".csv"):

        raw_df = pd.read_csv(
            BytesIO(file_bytes)
        )

    else:

        raw_df = pd.read_excel(
            BytesIO(file_bytes)
        )

    raw_df.to_csv(file_path, index=False)

    current_file = str(file_path)

    if st.session_state.get("analysis_file") != current_file:

        st.session_state.pop("analysis_result", None)
        st.session_state["analysis_file"] = current_file

    st.success(
        f"Dataset loaded: {uploaded_file.name}"
    )

    # --------------------------------
    # DATASET INFORMATION
    # --------------------------------

    info1, info2, info3 = st.columns(3)

    info1.metric("Total Records", f"{len(raw_df):,}")
    info2.metric("Total Columns", len(raw_df.columns))
    info3.metric(
        "Missing Values",
        f"{int(raw_df.isnull().sum().sum()):,}"
    )

    with st.expander("Preview Uploaded Dataset"):

        st.dataframe(
            raw_df.head(20),
            use_container_width=True,
            height=300
        )

        st.write("Dataset columns:", list(raw_df.columns))


    # --------------------------------
    # AI ANALYSIS REQUEST
    # --------------------------------

    st.divider()

    st.markdown(
        '<div class="section-title">💬 Ask Your AI Business Analyst</div>',
        unsafe_allow_html=True
    )

    question = st.text_area(
        "Enter your business question",
        value=(
            "Analyze my sales data. Calculate revenue, "
            "profit, profit margin, top products and "
            "regional sales. Generate charts and a report."
        ),
        height=100
    )

    if st.button(
        "🚀 Run Multi-Agent Analysis",
        type="primary",
        use_container_width=True
    ):

        if not question.strip():

            st.warning("Please enter a business question.")

        else:

            try:

                with st.spinner(
                    "AI Agents are analyzing your dataset..."
                ):

                    result = run_multi_agent_system(
                        user_request=question,
                        file_path=str(file_path)
                    )

                st.session_state["analysis_result"] = result
                st.session_state["analysis_file"] = current_file

                st.success("Analysis completed successfully!")

            except Exception as error:

                st.error(f"Analysis failed: {error}")


    # --------------------------------
    # RESULTS
    # --------------------------------

    result = st.session_state.get("analysis_result")

    if (
        result
        and st.session_state.get("analysis_file") == current_file
    ):

        # Prepare data for charts and filters
        df = prepare_business_data(raw_df)

        # --------------------------------
        # FILTERS
        # --------------------------------

        st.divider()

        st.markdown(
            '<div class="section-title">🎛️ Dashboard Filters</div>',
            unsafe_allow_html=True
        )

        filter1, filter2 = st.columns(2)

        if "region" in df.columns:

            regions = sorted(
                df["region"].dropna().astype(str).unique()
            )

            with filter1:

                selected_regions = st.multiselect(
                    "Select Region",
                    regions,
                    default=regions
                )

            df = df[
                df["region"].astype(str).isin(selected_regions)
            ]

        if "category" in df.columns:

            categories = sorted(
                df["category"].dropna().astype(str).unique()
            )

            with filter2:

                selected_categories = st.multiselect(
                    "Select Category",
                    categories,
                    default=categories
                )

            df = df[
                df["category"].astype(str).isin(selected_categories)
            ]

        if "order_date" in df.columns:

            valid_dates = df["order_date"].dropna()

            if not valid_dates.empty:

                date_range = st.date_input(
                    "Select Order Date Range",
                    value=(
                        valid_dates.min().date(),
                        valid_dates.max().date()
                    )
                )

                if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

                    start_date, end_date = date_range

                    df = df[
                        (df["order_date"].dt.date >= start_date)
                        & (df["order_date"].dt.date <= end_date)
                    ]

        # --------------------------------
        # KPI CARDS
        # --------------------------------

        st.divider()

        st.markdown(
            '<div class="section-title">📊 Executive Overview</div>',
            unsafe_allow_html=True
        )

        total_revenue = df["revenue"].sum()
        total_profit = df["profit"].sum()
        total_cost = df["total_cost"].sum()

        total_orders = (
            df["order_id"].nunique()
            if "order_id" in df.columns else 0
        )

        units_sold = df["quantity"].sum()

        profit_margin = (
            total_profit / total_revenue * 100
            if total_revenue else 0
        )

        average_order_value = (
            total_revenue / total_orders
            if total_orders else 0
        )

        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Total Revenue",
            money(total_revenue)
        )

        k2.metric(
            "Total Profit",
            money(total_profit)
        )

        k3.metric(
            "Profit Margin",
            f"{profit_margin:.2f}%"
        )

        k4.metric(
            "Total Orders",
            f"{total_orders:,}"
        )

        k5, k6, k7 = st.columns(3)

        k5.metric(
            "Total Cost",
            money(total_cost)
        )

        k6.metric(
            "Units Sold",
            f"{units_sold:,.0f}"
        )

        k7.metric(
            "Average Order Value",
            money(average_order_value)
        )


        # --------------------------------
        # CHARTS
        # --------------------------------

        st.divider()

        st.markdown(
            '<div class="section-title">📈 Business Performance Analytics</div>',
            unsafe_allow_html=True
        )

        chart1, chart2 = st.columns(2)

        with chart1:

            if "product" in df.columns:

                product_revenue = (
                    df.groupby("product", as_index=False)["revenue"]
                    .sum()
                    .sort_values("revenue", ascending=True)
                    .tail(10)
                )

                fig = px.bar(
                    product_revenue,
                    x="revenue",
                    y="product",
                    orientation="h",
                    title="Top 10 Products by Revenue",
                    text_auto=".2s",
                    color="revenue",
                    color_continuous_scale="Blues"
                )

                fig.update_layout(
                    coloraxis_showscale=False,
                    xaxis_title="Revenue (₹)",
                    yaxis_title=""
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True,
                    key="product_revenue_chart"
                )

        with chart2:

            if "region" in df.columns:

                region_revenue = (
                    df.groupby("region", as_index=False)["revenue"]
                    .sum()
                    .sort_values("revenue", ascending=False)
                )

                fig = px.pie(
                    region_revenue,
                    names="region",
                    values="revenue",
                    title="Revenue Distribution by Region",
                    hole=0.55,
                    color_discrete_sequence=CHART_COLORS
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent+label"
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True,
                    key="region_revenue_chart"
                )

        chart3, chart4 = st.columns(2)

        with chart3:

            if "order_date" in df.columns:

                monthly_revenue = df.dropna(
                    subset=["order_date"]
                ).copy()

                monthly_revenue["month"] = (
                    monthly_revenue["order_date"]
                    .dt.to_period("M")
                    .astype(str)
                )

                monthly_revenue = (
                    monthly_revenue.groupby(
                        "month", as_index=False
                    )["revenue"].sum()
                )

                fig = px.line(
                    monthly_revenue,
                    x="month",
                    y="revenue",
                    title="Monthly Revenue Trend",
                    markers=True
                )

                fig.update_traces(
                    line=dict(color="#38BDF8", width=3),
                    marker=dict(size=8)
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True,
                    key="monthly_revenue_chart"
                )

        with chart4:

            if "product" in df.columns:

                product_profit = (
                    df.groupby("product", as_index=False)["profit"]
                    .sum()
                    .sort_values("profit", ascending=True)
                    .tail(10)
                )

                fig = px.bar(
                    product_profit,
                    x="profit",
                    y="product",
                    orientation="h",
                    title="Top 10 Products by Profit",
                    text_auto=".2s",
                    color="profit",
                    color_continuous_scale="Teal"
                )

                fig.update_layout(
                    coloraxis_showscale=False,
                    xaxis_title="Profit (₹)",
                    yaxis_title=""
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True,
                    key="product_profit_chart"
                )


        # --------------------------------
        # AGENT ACTIVITY
        # --------------------------------

        st.divider()

        st.markdown(
            '<div class="section-title">🤖 Multi-Agent Execution Monitor</div>',
            unsafe_allow_html=True
        )

        completed_agents = result.get(
            "completed_agents", []
        )

        agent_names = [
            "Supervisor Agent",
            "Data Analyst Agent",
            "SQL Agent",
            "BI Agent",
            "Visualization Agent",
            "Report Writer Agent"
        ]

        agent_columns = st.columns(3)

        for index, agent in enumerate(agent_names):

            with agent_columns[index % 3]:

                if agent in completed_agents:

                    st.success(f"✅ {agent}")

                else:

                    st.warning(f"⏳ {agent}")


        # --------------------------------
        # AI REPORT AND SQL
        # --------------------------------

        st.divider()

        report_tab, sql_tab, plan_tab = st.tabs(
            ["📝 AI Business Report", "🗄️ SQL Results", "🧠 Execution Plan"]
        )

        with report_tab:

            report = result.get("final_report", {})

            report_text = report.get("report", "")

            if report_text:

                st.markdown(report_text)

                st.download_button(
                    "⬇️ Download Business Report",
                    data=report_text,
                    file_name="business_report.md",
                    mime="text/markdown"
                )

            else:

                st.warning("No report was generated.")

        with sql_tab:

            sql_result = result.get("sql_result", {})

            st.markdown("#### Generated SQL Query")

            st.code(
                sql_result.get("sql_query", ""),
                language="sql"
            )

            st.markdown("#### Query Results")

            sql_data = sql_result.get("result", [])

            if sql_data:

                st.dataframe(
                    pd.DataFrame(sql_data),
                    use_container_width=True
                )

            else:

                st.info("No SQL records returned.")

        with plan_tab:

            st.markdown("#### Supervisor Execution Plan")

            st.write(
                result.get(
                    "execution_plan",
                    "Execution plan not available."
                )
            )

except Exception as error:

    st.error(f"Unable to process dataset: {error}")
