"""
AutoInsight — AI Automotive Intelligence Platform
Week 1 Capstone | Day 7 of 84

Multi-page Streamlit app:
  app.py          → Dashboard (home page)
  pages/1_Chat.py → AI analyst chat
  pages/2_Analysis.py → Data analysis + charts
  pages/3_Knowledge.py → Knowledge base browser
"""

import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="AutoInsight",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .main .block-container { padding-top: 2rem; max-width: 1200px; }

    .hero-title {
        font-family: 'Inter', sans-serif;
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .hero-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.2rem;
        color: #6b7280;
        margin-top: 0;
    }
    .stat-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        border: 1px solid #e5e7eb;
    }
    .stat-number {
        font-family: 'Inter', sans-serif;
        font-size: 2.2rem;
        font-weight: 700;
        color: #1f2937;
    }
    .stat-label {
        font-family: 'Inter', sans-serif;
        font-size: 0.85rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .feature-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #e5e7eb;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    div[data-testid="stSidebar"] { background: #1a1a2e; }
    div[data-testid="stSidebar"] .stMarkdown { color: #e5e7eb; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown("### 🚗 AutoInsight")
    st.caption("AI Automotive Intelligence Platform")
    st.divider()
    st.markdown("**Navigation**")
    st.page_link("app.py", label="Dashboard", icon="📊")
    st.page_link("pages/1_Chat.py", label="AI Analyst Chat", icon="💬")
    st.page_link("pages/2_Analysis.py", label="Data Analysis", icon="📈")
    st.page_link("pages/3_Knowledge.py", label="Knowledge Base", icon="📚")
    st.divider()
    st.caption("Built by Yashwin Vasanth")
    st.caption("Day 7 of 84 | Week 1 Capstone")

# ── Hero Section ──
st.markdown('<p class="hero-title">AutoInsight</p>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">AI-Powered Automotive Industry Intelligence — 6 agent patterns in one platform</p>', unsafe_allow_html=True)
st.divider()

# ── Stats Row ──
try:
    df = pd.read_csv("data/auto_market_data.csv")
    total_units = df["units_sold"].sum()
    manufacturers = df["manufacturer"].nunique()
    models = df["model"].nunique()
    bev_share = df[df["powertrain"] == "BEV"]["units_sold"].sum() / total_units * 100
except Exception:
    total_units, manufacturers, models, bev_share = 0, 0, 0, 0

cols = st.columns(4)
stats = [
    (f"{total_units:,.0f}", "Total Units in Dataset"),
    (f"{manufacturers}", "Manufacturers Tracked"),
    (f"{models}", "Vehicle Models"),
    (f"{bev_share:.1f}%", "BEV Market Share"),
]
for col, (number, label) in zip(cols, stats):
    with col:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{number}</div>
            <div class="stat-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("")

# ── Feature Cards ──
st.subheader("Platform Capabilities")

feat_cols = st.columns(3)

features = [
    ("💬 AI Analyst Chat", "Ask any question about the automotive industry. The agent picks from 6 tools autonomously — knowledge search, data analysis, charts, web research, stock data, and sentiment analysis.", "pages/1_Chat.py"),
    ("📈 Data Analysis", "Upload your own market data or explore the built-in dataset. Interactive charts, manufacturer comparisons, and trend analysis.", "pages/2_Analysis.py"),
    ("📚 Knowledge Base", "Search curated automotive industry reports on EV trends, battery technology, company strategies, and regulations.", "pages/3_Knowledge.py"),
]

for col, (title, desc, page) in zip(feat_cols, features):
    with col:
        st.markdown(f"""
        <div class="feature-card">
            <h3 style="margin-top:0">{title}</h3>
            <p style="color:#6b7280;font-size:0.9rem">{desc}</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link(page, label="Open →", use_container_width=True)

st.markdown("")

# ── Architecture Section ──
with st.expander("🏗️ Architecture — How 6 agent patterns combine"):
    st.markdown("""
    | Day | Pattern | How it's used in AutoInsight |
    |-----|---------|----------------------------|
    | Day 1 | Tool-calling | Agent has 6 tools and picks which to use per query |
    | Day 2 | Chain/pandas | Market data analysis tool processes CSV with pandas |
    | Day 3 | ReAct | LLM autonomously orchestrates multiple tools in sequence |
    | Day 4-5 | RAG | Knowledge base search with semantic retrieval |
    | Day 6 | Memory | Remembers research context across the conversation |
    | Day 7 | Charts + PDF | Generates visualizations and exports research reports |
    """)

# ── Recent Charts ──
chart_dir = Path("exports")
charts = sorted(chart_dir.glob("chart_*.png")) if chart_dir.exists() else []
if charts:
    st.subheader("Recent Charts")
    chart_cols = st.columns(min(len(charts[-3:]), 3))
    for col, chart in zip(chart_cols, charts[-3:]):
        with col:
            st.image(str(chart), use_container_width=True)
