"""Page 3: Knowledge Base — browse and search automotive industry reports."""

import streamlit as st
import json
from pathlib import Path
from src.vectorstore import get_or_build_vectorstore

st.set_page_config(page_title="AutoInsight Knowledge", page_icon="📚", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    .main .block-container { padding-top: 1.5rem; max-width: 1000px; }
    div[data-testid="stSidebar"] { background: #1a1a2e; }
    div[data-testid="stSidebar"] .stMarkdown { color: #e5e7eb; }
    .kb-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
        border: 1px solid #e5e7eb;
    }
    .category-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 📚 Knowledge Base")
    st.divider()
    st.caption("Built by Yashwin Vasanth | Day 7 of 84")

st.markdown("## 📚 Automotive Industry Knowledge Base")
st.markdown("Search curated industry reports or browse by category.")
st.divider()

# Load knowledge base
kb_path = "data/knowledge_base.json"
if not Path(kb_path).exists():
    st.error("Knowledge base not found.")
    st.stop()

with open(kb_path) as f:
    entries = json.load(f)

# Build vectorstore
if "kb_vs" not in st.session_state:
    with st.spinner("Loading knowledge base..."):
        st.session_state.kb_vs = get_or_build_vectorstore()

# ── Search ──
search_query = st.text_input("Search the knowledge base", placeholder="e.g., EV battery technology trends")
search_btn = st.button("Search", type="primary", use_container_width=True)

if search_btn and search_query:
    results = st.session_state.kb_vs.similarity_search_with_score(search_query, k=5)
    st.divider()
    st.subheader(f"Results for: '{search_query}'")

    for doc, score in results:
        relevance = "HIGH" if score < 0.5 else "MEDIUM" if score < 1.0 else "LOW"
        color = "#2ecc71" if relevance == "HIGH" else "#f39c12" if relevance == "MEDIUM" else "#e74c3c"

        with st.container():
            st.markdown(f"""
            <div class="kb-card">
                <span class="category-badge" style="background:{color}20;color:{color};">{doc.metadata.get('category', 'General')}</span>
                <span style="float:right;color:#999;font-size:0.8rem;">Relevance: {relevance} ({score:.3f})</span>
                <h4 style="margin:0.5rem 0">{doc.metadata.get('topic', 'Unknown')}</h4>
                <p style="color:#4b5563;font-size:0.9rem;line-height:1.6">{doc.page_content[:500]}...</p>
                <span style="color:#999;font-size:0.75rem">ID: {doc.metadata.get('id', 'N/A')}</span>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

# ── Browse by Category ──
st.subheader("Browse by Category")

categories = {}
for entry in entries:
    cat = entry["category"]
    if cat not in categories:
        categories[cat] = []
    categories[cat].append(entry)

cat_colors = {
    "Market Trends": "#667eea",
    "Technology": "#2ecc71",
    "Company Analysis": "#e74c3c",
    "Infrastructure": "#f39c12",
    "Mobility Services": "#9b59b6",
    "Regulation": "#1abc9c",
    "Supply Chain": "#e67e22",
}

tabs = st.tabs(list(categories.keys()))
for tab, (cat, items) in zip(tabs, categories.items()):
    with tab:
        for item in items:
            color = cat_colors.get(cat, "#667eea")
            with st.expander(f"{item['topic']}"):
                st.markdown(f"**ID:** {item['id']}")
                st.markdown(item["content"])

# Stats
st.divider()
st.caption(f"Knowledge base: {len(entries)} entries across {len(categories)} categories")
