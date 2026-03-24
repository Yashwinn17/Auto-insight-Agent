"""
AutoInsight Agent — Week 1 Capstone.

Combines ALL 6 patterns from Days 1-6:
- Tool-calling (Day 1, 3) — agent picks from 6 tools
- Chain/pandas (Day 2) — market data analysis tool
- ReAct (Day 3) — autonomous multi-tool orchestration
- RAG (Day 4, 5) — knowledge base search
- Memory (Day 6) — research context persistence
- Charts (Day 7) — visualization generation

Architecture: ReAct agent + conversational memory + RAG + data tools
"""

import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from src.llm_provider import get_llm
from src.memory import ConversationMemory
from src.tools import ALL_TOOLS
from src.prompts import AUTOINSIGHT_PROMPT

load_dotenv()


class AutoInsightAgent:
    """
    The capstone agent. 6 tools, memory, RAG, charts, web research.
    
    It DECIDES which tools to use per query:
    - "What's Tesla's market share?" → analyze_market_data + generate_chart
    - "Latest Rivian news" → web_research + analyze_sentiment
    - "Compare EV battery technologies" → search_knowledge_base
    - "Show me TSLA stock" → get_stock_data
    - "Based on everything we discussed..." → uses MEMORY
    """

    def __init__(self, provider=None, model=None):
        self.provider = provider or os.getenv("LLM_PROVIDER", "gemini")
        self.llm = get_llm(provider=self.provider, model=model, temperature=0.2)
        self.tools = ALL_TOOLS
        self.memory = ConversationMemory()

        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools,
        )

    def chat(self, user_message: str) -> dict:
        """Process a message with full agent capabilities + memory."""

        # Update research profile from user message
        self.memory.update_profile(self.llm, user_message)
        self.memory.add_user_message(user_message)

        # Build prompt with memory context
        research_context = self.memory.get_full_context()
        system_prompt = AUTOINSIGHT_PROMPT.format(research_context=research_context)

        # Build message list
        messages = [SystemMessage(content=system_prompt)]
        messages.extend(self.memory.get_chat_history())

        # Run ReAct agent
        try:
            result = self.agent.invoke({"messages": messages})

            agent_messages = result["messages"]
            final = agent_messages[-1].content if agent_messages else "No response."

            # Track tools used
            tools_used = []
            for msg in agent_messages:
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    for tc in msg.tool_calls:
                        tools_used.append(tc.get("name", "unknown"))

            # Store AI response
            self.memory.add_ai_message(final if isinstance(final, str) else str(final))
            self.memory.summarize_if_needed(self.llm)

            # Check for generated charts
            charts = []
            for msg in agent_messages:
                content = getattr(msg, "content", "")
                if isinstance(content, str) and "chart_" in content and ".png" in content:
                    # Extract chart path
                    for word in content.split():
                        if "chart_" in word and ".png" in word:
                            charts.append(word.strip(".,"))

            return {
                "response": final,
                "tools_used": tools_used,
                "tool_count": len(tools_used),
                "charts": charts,
                "turn": self.memory.turn_count,
                "research_context": research_context,
                "provider": self.provider,
            }

        except Exception as e:
            return {"error": str(e), "provider": self.provider}

    def get_research_context(self):
        return self.memory.profile.to_context()

    def reset(self):
        self.memory.reset()


def create_agent(provider=None, model=None):
    return AutoInsightAgent(provider=provider, model=model)


if __name__ == "__main__":
    agent = create_agent()
    print("AutoInsight — Automotive AI Analyst")
    print("Type 'quit' to exit, 'context' to see research profile\n")

    while True:
        q = input("You: ").strip()
        if q.lower() == "quit":
            break
        if q.lower() == "context":
            print(f"\n{agent.get_research_context()}\n")
            continue

        result = agent.chat(q)
        if "error" in result:
            print(f"Error: {result['error']}")
        else:
            print(f"\nAutoInsight: {result['response']}")
            print(f"  [Tools: {result['tools_used']} | Turn {result['turn']}]\n")
