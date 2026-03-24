"""Page 1: AI Analyst Chat — the core agent interaction."""

import streamlit as st
from pathlib import Path
from src.agent import create_agent
from src.pdf_export import generate_pdf

st.set_page_config(page_title="AutoInsight Chat", page_icon="💬", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    .main .block-container { padding-top: 1.5rem; max-width: 1000px; }
    div[data-testid="stSidebar"] { background: #1a1a2e; }
    div[data-testid="stSidebar"] .stMarkdown { color: #e5e7eb; }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 💬 AI Analyst")
    st.divider()

    st.header("Settings")
    provider = st.selectbox("LLM Provider", ["gemini", "ollama"], index=0)
    if provider == "gemini":
        model = st.selectbox("Model", ["gemini-3.1-flash-lite-preview", "gemini-2.5-flash-lite"])
    else:
        model = st.selectbox("Model", ["llama3.1:8b", "qwen2.5:7b"])

    st.divider()

    # Research context
    st.header("Research Context")
    if "agent" in st.session_state:
        ctx = st.session_state.agent.get_research_context()
        st.markdown(ctx)
    else:
        st.caption("Start chatting to build context.")

    st.divider()

    # Memory stats
    if "agent" in st.session_state:
        mem = st.session_state.agent.memory
        st.metric("Turns", mem.turn_count)
        st.metric("Buffer", len(mem.messages))

    st.divider()

    # Actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Export PDF", use_container_width=True):
            if "messages" in st.session_state and st.session_state.messages:
                ctx = st.session_state.agent.get_research_context() if "agent" in st.session_state else ""
                pdf_path = generate_pdf(st.session_state.messages, ctx)
                st.success(f"Saved: {pdf_path}")
            else:
                st.warning("No conversation to export.")
    with col2:
        if st.button("Reset", use_container_width=True):
            if "agent" in st.session_state:
                st.session_state.agent.reset()
            st.session_state.messages = []
            st.rerun()

    st.divider()
    st.caption("Built by Yashwin Vasanth | Day 7 of 84")

# Initialize
if "agent" not in st.session_state:
    st.session_state.agent = create_agent(provider=provider, model=model)
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header
st.markdown("## 💬 AutoInsight AI Analyst")
st.markdown("Ask anything about the automotive industry. The agent picks from 6 tools autonomously.")
st.divider()

# Display chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        # Show charts inline
        if msg.get("charts"):
            for chart_path in msg["charts"]:
                if Path(chart_path).exists():
                    st.image(chart_path, use_container_width=True)
        # Show tools used
        if msg.get("tools"):
            st.caption(f"Tools used: {', '.join(msg['tools'])}")

# Starters
if not st.session_state.messages:
    st.markdown("### Try asking:")
    cols = st.columns(2)
    starters = [
        "What's the current state of the US EV market?",
        "Compare Tesla and Rivian — sales, stock, and strategy",
        "Show me a market share chart for 2024",
        "What are Nissan's biggest challenges in the EV transition?",
    ]
    for i, starter in enumerate(starters):
        with cols[i % 2]:
            if st.button(starter, use_container_width=True, key=f"starter_{i}"):
                st.session_state.pending = starter
                st.rerun()

# Handle starter
if "pending" in st.session_state:
    user_msg = st.session_state.pop("pending")
    st.session_state.messages.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)
    with st.chat_message("assistant"):
        with st.spinner("Analyzing... (agent is selecting tools)"):
            result = st.session_state.agent.chat(user_msg)
        if "error" in result:
            st.error(result["error"])
        else:
            response = result["response"]
            if isinstance(response, list):
                response = "\n".join(item.get("text", str(item)) for item in response if isinstance(item, dict))
            st.markdown(response)
            charts = result.get("charts", [])
            for cp in charts:
                if Path(cp).exists():
                    st.image(cp, use_container_width=True)
            if result["tools_used"]:
                st.caption(f"Tools used: {', '.join(result['tools_used'])}")
            st.session_state.messages.append({
                "role": "assistant", "content": response,
                "tools": result["tools_used"], "charts": charts,
            })
    st.rerun()

# Chat input
if user_input := st.chat_input("Ask about the automotive industry..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            result = st.session_state.agent.chat(user_input)
        if "error" in result:
            st.error(result["error"])
        else:
            response = result["response"]
            if isinstance(response, list):
                response = "\n".join(item.get("text", str(item)) for item in response if isinstance(item, dict))
            st.markdown(response)
            charts = result.get("charts", [])
            for cp in charts:
                if Path(cp).exists():
                    st.image(cp, use_container_width=True)
            if result["tools_used"]:
                st.caption(f"Tools used: {', '.join(result['tools_used'])}")
            st.session_state.messages.append({
                "role": "assistant", "content": response,
                "tools": result["tools_used"], "charts": charts,
            })
    st.rerun()
