"""Conversation memory — same architecture as Day 6, tuned for automotive research context."""

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


@dataclass
class ResearchProfile:
    """Tracks user's research interests and context."""
    companies_researched: list[str] = field(default_factory=list)
    topics_explored: list[str] = field(default_factory=list)
    comparisons_made: list[str] = field(default_factory=list)
    key_findings: list[str] = field(default_factory=list)

    def to_context(self):
        parts = []
        if self.companies_researched:
            parts.append(f"Companies researched: {', '.join(self.companies_researched)}")
        if self.topics_explored:
            parts.append(f"Topics explored: {', '.join(self.topics_explored[-5:])}")
        if self.comparisons_made:
            parts.append(f"Comparisons made: {', '.join(self.comparisons_made[-3:])}")
        if self.key_findings:
            parts.append(f"Key findings: {'; '.join(self.key_findings[-3:])}")
        return "\n".join(parts) if parts else "No research context yet."

    def save(self, path="data/research_profile.json"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def load(cls, path="data/research_profile.json"):
        if Path(path).exists():
            with open(path) as f:
                return cls(**json.load(f))
        return cls()


class ConversationMemory:
    def __init__(self, max_buffer=20):
        self.messages = []
        self.summary = ""
        self.profile = ResearchProfile.load()
        self.max_buffer = max_buffer
        self.turn_count = 0

    def add_user_message(self, content):
        self.messages.append({"role": "user", "content": content})
        self.turn_count += 1

    def add_ai_message(self, content):
        self.messages.append({"role": "assistant", "content": content})

    def get_chat_history(self):
        history = []
        for msg in self.messages[-self.max_buffer:]:
            if msg["role"] == "user":
                history.append(HumanMessage(content=msg["content"]))
            else:
                history.append(AIMessage(content=msg["content"]))
        return history

    def get_full_context(self):
        parts = []
        profile_str = self.profile.to_context()
        if profile_str != "No research context yet.":
            parts.append(f"## RESEARCH CONTEXT\n{profile_str}")
        if self.summary:
            parts.append(f"## CONVERSATION SUMMARY\n{self.summary}")
        return "\n\n".join(parts) if parts else "No prior research context."

    def update_profile(self, llm, user_message):
        extraction_prompt = (
            f"Extract research context from this message. Return JSON with any of these fields:\n"
            f"companies_researched (list of company names mentioned), "
            f"topics_explored (list of topics like 'EV market', 'battery tech'), "
            f"comparisons_made (list like 'Tesla vs Rivian')\n"
            f"If nothing to extract, return {{}}\n"
            f"Message: \"{user_message}\"\nJSON only:"
        )
        try:
            resp = llm.invoke([HumanMessage(content=extraction_prompt)])
            text = resp.content.strip().replace("```json", "").replace("```", "").strip()
            if text and text != "{}":
                data = json.loads(text)
                if data.get("companies_researched"):
                    self.profile.companies_researched = list(set(
                        self.profile.companies_researched + data["companies_researched"]
                    ))
                if data.get("topics_explored"):
                    self.profile.topics_explored = list(set(
                        self.profile.topics_explored + data["topics_explored"]
                    ))
                if data.get("comparisons_made"):
                    self.profile.comparisons_made.extend(data["comparisons_made"])
                self.profile.save()
        except Exception:
            pass

    def summarize_if_needed(self, llm):
        if len(self.messages) > self.max_buffer:
            old = self.messages[:-10]
            text = "\n".join(f"{'User' if m['role']=='user' else 'AI'}: {m['content'][:200]}" for m in old)
            try:
                resp = llm.invoke([HumanMessage(content=f"Summarize in 3 sentences:\n\n{text}")])
                self.summary = resp.content.strip()
                self.messages = self.messages[-10:]
            except Exception:
                pass

    def reset(self):
        self.messages = []
        self.summary = ""
        self.profile = ResearchProfile()
        self.turn_count = 0
        Path("data/research_profile.json").unlink(missing_ok=True)
