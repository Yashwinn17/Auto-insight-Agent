"""Page 2: Data Analysis — interactive charts and market data exploration."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="AutoInsight Analysis", page_icon="📈", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    .main .block-container { padding-top: 1.5rem; max-width: 1200px; }
    div[data-testid="stSidebar"] { background: #1a1a2e; }
    div[data-testid="stSidebar"] .stMarkdown { color: #e5e7eb; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 📈 Analysis")
    st.divider()
    uploaded = st.file_uploader("Upload your CSV", type=["csv"])
    st.divider()
    st.caption("Built by Yashwin Vasanth | Day 7 of 84")

st.markdown("## 📈 Automotive Market Analysis")
st.divider()

# Load data
if uploaded:
    df = pd.read_csv(uploaded)
    st.success(f"Loaded: {uploaded.name}")
else:
    csv_path = "data/auto_market_data.csv"
    if not Path(csv_path).exists():
        st.error("Market data not found.")
        st.stop()
    df = pd.read_csv(csv_path)

# ── Filters ──
col1, col2, col3 = st.columns(3)
with col1:
    manufacturers = st.multiselect("Manufacturers", df["manufacturer"].unique(), default=df["manufacturer"].unique())
with col2:
    powertrains = st.multiselect("Powertrain", df["powertrain"].unique(), default=df["powertrain"].unique())
with col3:
    segments = st.multiselect("Segment", df["segment"].unique(), default=df["segment"].unique())

filtered = df[
    (df["manufacturer"].isin(manufacturers)) &
    (df["powertrain"].isin(powertrains)) &
    (df["segment"].isin(segments))
]

st.divider()

# ── Key Metrics ──
met_cols = st.columns(4)
with met_cols[0]:
    st.metric("Total Units", f"{filtered['units_sold'].sum():,.0f}")
with met_cols[1]:
    st.metric("Avg Price", f"${filtered['avg_price'].mean():,.0f}")
with met_cols[2]:
    bev = filtered[filtered["powertrain"] == "BEV"]["units_sold"].sum()
    total = filtered["units_sold"].sum()
    st.metric("BEV Share", f"{bev/total*100:.1f}%" if total > 0 else "0%")
with met_cols[3]:
    st.metric("Models", filtered["model"].nunique())

st.divider()

# ── Charts ──
tab1, tab2, tab3, tab4 = st.tabs(["Market Share", "Quarterly Trends", "Powertrain Mix", "Price Analysis"])

with tab1:
    shares = filtered.groupby("manufacturer")["units_sold"].sum().sort_values(ascending=False)
    fig = px.pie(
        values=shares.values, names=shares.index,
        title="Market Share by Manufacturer",
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.4,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(font_family="Inter", height=500)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    quarterly = filtered.groupby(["quarter", "manufacturer"])["units_sold"].sum().reset_index()
    fig = px.line(
        quarterly, x="quarter", y="units_sold", color="manufacturer",
        title="Quarterly Sales Trends",
        markers=True,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(font_family="Inter", height=500, xaxis_title="Quarter", yaxis_title="Units Sold")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    pt_data = filtered.groupby("powertrain")["units_sold"].sum().reset_index()
    colors = {"BEV": "#2ecc71", "Hybrid": "#3498db", "ICE": "#e74c3c"}
    fig = px.bar(
        pt_data, x="powertrain", y="units_sold",
        title="Sales by Powertrain Type",
        color="powertrain",
        color_discrete_map=colors,
    )
    fig.update_layout(font_family="Inter", height=500, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    avg_prices = filtered.groupby("manufacturer")["avg_price"].mean().sort_values(ascending=True).reset_index()
    fig = px.bar(
        avg_prices, x="avg_price", y="manufacturer", orientation="h",
        title="Average Vehicle Price by Manufacturer",
        color="avg_price",
        color_continuous_scale="viridis",
    )
    fig.update_layout(font_family="Inter", height=500, yaxis_title="", xaxis_title="Average Price ($)")
    st.plotly_chart(fig, use_container_width=True)

# ── Comparison Mode ──
st.divider()
st.subheader("Head-to-Head Comparison")

comp_cols = st.columns(2)
with comp_cols[0]:
    company_a = st.selectbox("Company A", df["manufacturer"].unique(), index=0)
with comp_cols[1]:
    others = [m for m in df["manufacturer"].unique() if m != company_a]
    company_b = st.selectbox("Company B", others, index=0)

if st.button("Compare", type="primary", use_container_width=True):
    a_data = df[df["manufacturer"] == company_a]
    b_data = df[df["manufacturer"] == company_b]

    comp_metrics = st.columns(4)
    with comp_metrics[0]:
        st.metric(f"{company_a} Units", f"{a_data['units_sold'].sum():,.0f}")
        st.metric(f"{company_b} Units", f"{b_data['units_sold'].sum():,.0f}")
    with comp_metrics[1]:
        st.metric(f"{company_a} Avg Price", f"${a_data['avg_price'].mean():,.0f}")
        st.metric(f"{company_b} Avg Price", f"${b_data['avg_price'].mean():,.0f}")
    with comp_metrics[2]:
        st.metric(f"{company_a} Avg Share", f"{a_data['market_share_pct'].mean():.1f}%")
        st.metric(f"{company_b} Avg Share", f"{b_data['market_share_pct'].mean():.1f}%")
    with comp_metrics[3]:
        st.metric(f"{company_a} Models", a_data["model"].nunique())
        st.metric(f"{company_b} Models", b_data["model"].nunique())

    # Comparison chart
    comp_df = df[df["manufacturer"].isin([company_a, company_b])]
    quarterly_comp = comp_df.groupby(["quarter", "manufacturer"])["units_sold"].sum().reset_index()
    fig = px.bar(
        quarterly_comp, x="quarter", y="units_sold", color="manufacturer",
        barmode="group", title=f"{company_a} vs {company_b} — Quarterly Sales",
        color_discrete_sequence=["#667eea", "#764ba2"],
    )
    fig.update_layout(font_family="Inter", height=400)
    st.plotly_chart(fig, use_container_width=True)

# ── Raw Data ──
with st.expander("View raw data"):
    st.dataframe(filtered, use_container_width=True)
