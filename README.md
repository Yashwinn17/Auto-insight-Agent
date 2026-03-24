# 🚗 AutoInsight — AI Automotive Intelligence Platform

**The Week 1 capstone: 6 agent patterns combined into one production-grade platform for automotive industry analysis.**

Upload market data, chat with an AI analyst, generate charts, search a knowledge base, pull real-time stock data, analyze media sentiment — all in one conversation. The agent remembers your research context and picks the right tools autonomously.

> **Day 7 of 84** — Week 1 Capstone. [Follow the journey](https://www.linkedin.com/in/yashwin-vasanth/)

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-green)
![LangGraph](https://img.shields.io/badge/LangGraph-ReAct-orange)
![FAISS](https://img.shields.io/badge/FAISS-RAG-purple)
![Streamlit](https://img.shields.io/badge/Streamlit-Multi_Page-red)

---

## 6 Agent Patterns in One Platform

| Pattern | Day Learned | How It's Used |
|---------|------------|---------------|
| Tool-calling | Day 1 | Agent picks from 6 tools per query |
| Chain/pandas | Day 2 | Market data analysis tool |
| ReAct | Day 3 | Autonomous multi-tool orchestration |
| RAG | Day 4-5 | Knowledge base semantic search |
| Memory | Day 6 | Research context persistence |
| Charts + PDF | Day 7 | Visualization + report export |

## 6 Agent Tools

| Tool | What It Does |
|------|-------------|
| `search_knowledge_base` | RAG search over automotive industry reports |
| `analyze_market_data` | pandas analysis of sales/market CSV data |
| `generate_chart` | Creates matplotlib visualizations |
| `web_research` | Searches live web for latest news |
| `get_stock_data` | Pulls real-time stock prices via yfinance |
| `analyze_sentiment` | Media sentiment analysis on news headlines |

## 4-Page Streamlit App

| Page | What It Does |
|------|-------------|
| Dashboard | Overview stats, recent charts, navigation |
| AI Chat | Conversational agent with tool transparency |
| Analysis | Interactive Plotly charts, filters, company comparison |
| Knowledge | Search and browse the industry knowledge base |

## Quick Start

```bash
git clone https://github.com/Yashwinn17/autoinsight.git
cd autoinsight
pip install -r requirements.txt
cp .env.example .env
# Add GOOGLE_API_KEY
python -m src.vectorstore   # Build knowledge base
streamlit run app.py
```

## License
MIT

*Week 1 Capstone — 84-Day Agentic AI Engineer Roadmap.*
