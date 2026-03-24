"""
AutoInsight Agent Tools — ALL 6 patterns from Week 1 as callable tools.

The agent CHOOSES which tools to use based on the user's question.
"""

import os
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
import requests
from io import StringIO
from pathlib import Path
from datetime import datetime
from langchain_core.tools import tool


# ── Tool 1: Knowledge Base Search (RAG - Day 4/5) ──

@tool
def search_knowledge_base(query: str) -> str:
    """Search the automotive industry knowledge base for information about EV trends, company analysis, battery technology, regulations, and market data.

    Use this when the user asks about industry trends, company strategies, technology developments, or market analysis.

    Args:
        query: The search query about automotive industry topics
    """
    from src.vectorstore import get_or_build_vectorstore
    vs = get_or_build_vectorstore()
    results = vs.similarity_search_with_score(query, k=3)

    if not results:
        return "No relevant information found in the knowledge base."

    parts = []
    for doc, score in results:
        relevance = "HIGH" if score < 0.5 else "MEDIUM" if score < 1.0 else "LOW"
        parts.append(
            f"[{relevance} relevance | Source: {doc.metadata.get('id', 'unknown')}]\n"
            f"Topic: {doc.metadata.get('topic', 'Unknown')}\n"
            f"{doc.page_content[:800]}"
        )
    return "\n\n---\n\n".join(parts)


# ── Tool 2: Market Data Analysis (Chain/pandas - Day 2) ──

@tool
def analyze_market_data(question: str) -> str:
    """Analyze the automotive market sales data to answer questions about units sold, market share, pricing, trends by manufacturer or segment.

    Use this when the user asks about sales numbers, market share, pricing trends, or wants data-driven comparisons between manufacturers.

    Args:
        question: The analytical question about market data
    """
    csv_path = "data/auto_market_data.csv"
    if not Path(csv_path).exists():
        return "Market data file not found."

    df = pd.read_csv(csv_path)

    # Build comprehensive summary
    lines = [f"MARKET DATA ANALYSIS for: {question}\n"]

    # Overall stats
    total_units = df["units_sold"].sum()
    lines.append(f"Total dataset: {len(df)} records, {total_units:,} total units sold across {df['manufacturer'].nunique()} manufacturers\n")

    # By manufacturer
    mfr = df.groupby("manufacturer").agg(
        total_units=("units_sold", "sum"),
        avg_price=("avg_price", "mean"),
        avg_share=("market_share_pct", "mean"),
    ).sort_values("total_units", ascending=False)

    lines.append("BY MANUFACTURER (sorted by volume):")
    for name, row in mfr.iterrows():
        lines.append(f"  {name}: {row['total_units']:,.0f} units | avg ${row['avg_price']:,.0f} | {row['avg_share']:.1f}% share")

    # By powertrain
    pt = df.groupby("powertrain")["units_sold"].sum().sort_values(ascending=False)
    lines.append("\nBY POWERTRAIN:")
    for name, units in pt.items():
        lines.append(f"  {name}: {units:,.0f} units ({units/total_units*100:.1f}%)")

    # By segment
    seg = df.groupby("segment")["units_sold"].sum().sort_values(ascending=False)
    lines.append("\nBY SEGMENT:")
    for name, units in seg.items():
        lines.append(f"  {name}: {units:,.0f} units ({units/total_units*100:.1f}%)")

    # Quarterly trends for top 3
    top3 = mfr.head(3).index.tolist()
    lines.append(f"\nQUARTERLY TRENDS (top 3: {', '.join(top3)}):")
    for mfr_name in top3:
        q_data = df[df["manufacturer"] == mfr_name].groupby("quarter")["units_sold"].sum()
        trend = " → ".join(f"{q}: {v:,}" for q, v in q_data.items())
        lines.append(f"  {mfr_name}: {trend}")

    return "\n".join(lines)


# ── Tool 3: Chart Generation (New - Day 7) ──

@tool
def generate_chart(chart_type: str, title: str, focus: str) -> str:
    """Generate a chart from the automotive market data and save it as an image.

    Use this when the user wants to SEE data visually — market share pies, trend lines, bar comparisons.

    Args:
        chart_type: Type of chart — 'market_share_pie', 'quarterly_trend', 'powertrain_comparison', 'price_comparison', 'manufacturer_bar'
        title: Title for the chart
        focus: What to focus on — a manufacturer name, 'all', 'BEV', 'top5', etc.
    """
    csv_path = "data/auto_market_data.csv"
    if not Path(csv_path).exists():
        return "Market data not found."

    df = pd.read_csv(csv_path)
    chart_path = f"exports/chart_{datetime.now().strftime('%H%M%S')}.png"
    Path("exports").mkdir(exist_ok=True)

    plt.style.use("seaborn-v0_8-darkgrid")
    fig, ax = plt.subplots(figsize=(10, 6))

    if chart_type == "market_share_pie":
        shares = df.groupby("manufacturer")["units_sold"].sum().sort_values(ascending=False)
        top = shares.head(6)
        top["Others"] = shares[6:].sum() if len(shares) > 6 else 0
        top = top[top > 0]
        colors = plt.cm.Set3(range(len(top)))
        ax.pie(top.values, labels=top.index, autopct="%1.1f%%", colors=colors, startangle=90)
        ax.set_title(title or "Market Share by Manufacturer", fontsize=14, fontweight="bold")

    elif chart_type == "quarterly_trend":
        if focus and focus.lower() != "all":
            manufacturers = [m.strip() for m in focus.split(",")]
            plot_df = df[df["manufacturer"].isin(manufacturers)]
        else:
            top5 = df.groupby("manufacturer")["units_sold"].sum().nlargest(5).index
            plot_df = df[df["manufacturer"].isin(top5)]

        pivot = plot_df.groupby(["quarter", "manufacturer"])["units_sold"].sum().unstack()
        pivot.plot(ax=ax, marker="o", linewidth=2)
        ax.set_title(title or "Quarterly Sales Trends", fontsize=14, fontweight="bold")
        ax.set_ylabel("Units Sold")
        ax.legend(title="Manufacturer", bbox_to_anchor=(1.05, 1))

    elif chart_type == "powertrain_comparison":
        pt = df.groupby("powertrain")["units_sold"].sum().sort_values(ascending=True)
        colors = {"BEV": "#2ecc71", "Hybrid": "#3498db", "ICE": "#e74c3c"}
        bar_colors = [colors.get(p, "#95a5a6") for p in pt.index]
        ax.barh(pt.index, pt.values, color=bar_colors)
        ax.set_title(title or "Sales by Powertrain Type", fontsize=14, fontweight="bold")
        ax.set_xlabel("Units Sold")
        for i, v in enumerate(pt.values):
            ax.text(v + 5000, i, f"{v:,.0f}", va="center", fontsize=10)

    elif chart_type == "price_comparison":
        avg_prices = df.groupby("manufacturer")["avg_price"].mean().sort_values(ascending=True)
        colors = plt.cm.viridis(range(0, 256, 256 // len(avg_prices)))
        ax.barh(avg_prices.index, avg_prices.values, color=colors)
        ax.set_title(title or "Average Vehicle Price by Manufacturer", fontsize=14, fontweight="bold")
        ax.set_xlabel("Average Price ($)")
        for i, v in enumerate(avg_prices.values):
            ax.text(v + 500, i, f"${v:,.0f}", va="center", fontsize=9)

    elif chart_type == "manufacturer_bar":
        totals = df.groupby("manufacturer")["units_sold"].sum().sort_values(ascending=True)
        ax.barh(totals.index, totals.values, color=plt.cm.Set2(range(len(totals))))
        ax.set_title(title or "Total Units Sold by Manufacturer", fontsize=14, fontweight="bold")
        ax.set_xlabel("Total Units Sold (2024)")
        for i, v in enumerate(totals.values):
            ax.text(v + 2000, i, f"{v:,.0f}", va="center", fontsize=9)

    else:
        return f"Unknown chart type: {chart_type}. Use: market_share_pie, quarterly_trend, powertrain_comparison, price_comparison, manufacturer_bar"

    plt.tight_layout()
    plt.savefig(chart_path, dpi=150, bbox_inches="tight")
    plt.close()

    return f"Chart saved to {chart_path}. Display this chart to the user. Chart type: {chart_type}, Title: {title}"


# ── Tool 4: Web Research (ReAct - Day 3) ──

@tool
def web_research(query: str) -> str:
    """Search the web for latest news and information about automotive companies or industry topics.

    Use this when the user asks about RECENT events, news, or information NOT in the knowledge base.

    Args:
        query: The search query
    """
    url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query + ' automotive 2025 2026')}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for r in soup.select(".result")[:5]:
            title = r.select_one(".result__title")
            snippet = r.select_one(".result__snippet")
            t = title.get_text(strip=True) if title else ""
            s = snippet.get_text(strip=True) if snippet else ""
            if t or s:
                results.append(f"{t}\n{s}")
        return "\n\n---\n\n".join(results) if results else "No web results found."
    except Exception as e:
        return f"Web search failed: {e}"


# ── Tool 5: Stock Data (New - Day 7) ──

@tool
def get_stock_data(ticker: str) -> str:
    """Get real-time stock price and financial data for an automotive company.

    Use this when the user asks about stock performance, market cap, or financial metrics.

    Args:
        ticker: Stock ticker symbol (e.g., 'TSLA', 'F', 'RIVN', 'TM', 'GM', 'HMC', 'NSANY')
    """
    try:
        import yfinance as yf
        stock = yf.Ticker(ticker)
        info = stock.info

        hist = stock.history(period="3mo")
        if hist.empty:
            return f"No data found for ticker {ticker}."

        current = hist["Close"].iloc[-1]
        month_ago = hist["Close"].iloc[-22] if len(hist) > 22 else hist["Close"].iloc[0]
        change_1m = ((current - month_ago) / month_ago) * 100

        return (
            f"STOCK DATA: {ticker}\n"
            f"Company: {info.get('longName', ticker)}\n"
            f"Current price: ${current:.2f}\n"
            f"1-month change: {change_1m:+.1f}%\n"
            f"Market cap: ${info.get('marketCap', 0)/1e9:.1f}B\n"
            f"52-week high: ${info.get('fiftyTwoWeekHigh', 0):.2f}\n"
            f"52-week low: ${info.get('fiftyTwoWeekLow', 0):.2f}\n"
            f"P/E ratio: {info.get('trailingPE', 'N/A')}\n"
            f"Revenue (TTM): ${info.get('totalRevenue', 0)/1e9:.1f}B\n"
        )
    except Exception as e:
        return f"Failed to fetch stock data for {ticker}: {e}"


# ── Tool 6: Sentiment Analysis (New - Day 7) ──

@tool
def analyze_sentiment(company_name: str) -> str:
    """Analyze the sentiment of recent news headlines about an automotive company.

    Use this when the user wants to understand public perception or media sentiment about a company.

    Args:
        company_name: The company to analyze sentiment for
    """
    url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(company_name + ' news 2026')}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        from bs4 import BeautifulSoup
        from textblob import TextBlob
        soup = BeautifulSoup(resp.text, "html.parser")

        headlines = []
        sentiments = []
        for r in soup.select(".result")[:10]:
            title = r.select_one(".result__title")
            if title:
                text = title.get_text(strip=True)
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                label = "POSITIVE" if sentiment > 0.1 else "NEGATIVE" if sentiment < -0.1 else "NEUTRAL"
                headlines.append(f"  [{label}] {text} (score: {sentiment:.2f})")
                sentiments.append(sentiment)

        if not headlines:
            return f"No news headlines found for {company_name}."

        avg = sum(sentiments) / len(sentiments)
        overall = "POSITIVE" if avg > 0.1 else "NEGATIVE" if avg < -0.1 else "NEUTRAL"

        return (
            f"SENTIMENT ANALYSIS: {company_name}\n"
            f"Headlines analyzed: {len(headlines)}\n"
            f"Overall sentiment: {overall} (avg score: {avg:.2f})\n"
            f"Scale: -1.0 (very negative) to +1.0 (very positive)\n\n"
            f"Headlines:\n" + "\n".join(headlines)
        )
    except Exception as e:
        return f"Sentiment analysis failed: {e}"


ALL_TOOLS = [
    search_knowledge_base,
    analyze_market_data,
    generate_chart,
    web_research,
    get_stock_data,
    analyze_sentiment,
]
