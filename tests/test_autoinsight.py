"""Tests for AutoInsight capstone."""

import pytest
import pandas as pd
import json
from pathlib import Path
from src.vectorstore import load_knowledge_base, create_documents
from src.memory import ConversationMemory, ResearchProfile


class TestData:
    def test_market_data_exists(self):
        df = pd.read_csv("data/auto_market_data.csv")
        assert len(df) > 50

    def test_market_data_columns(self):
        df = pd.read_csv("data/auto_market_data.csv")
        required = ["manufacturer", "model", "units_sold", "avg_price", "powertrain"]
        for col in required:
            assert col in df.columns

    def test_knowledge_base_exists(self):
        entries = load_knowledge_base()
        assert len(entries) >= 10

    def test_knowledge_base_structure(self):
        entries = load_knowledge_base()
        for entry in entries:
            assert "id" in entry
            assert "topic" in entry
            assert "content" in entry
            assert "category" in entry


class TestMemory:
    def test_research_profile(self):
        profile = ResearchProfile()
        profile.companies_researched = ["Tesla", "Rivian"]
        context = profile.to_context()
        assert "Tesla" in context

    def test_memory_turns(self):
        mem = ConversationMemory()
        mem.add_user_message("test")
        mem.add_ai_message("response")
        assert mem.turn_count == 1
        assert len(mem.messages) == 2


class TestDocuments:
    def test_create_documents(self):
        entries = load_knowledge_base()
        docs = create_documents(entries)
        assert len(docs) == len(entries)
        for doc in docs:
            assert len(doc.page_content) > 50


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
