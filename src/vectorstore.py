"""Vector store for automotive industry knowledge base."""

import json
from pathlib import Path
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from src.llm_provider import get_embeddings


def load_knowledge_base(path="data/knowledge_base.json"):
    with open(path) as f:
        return json.load(f)


def create_documents(entries):
    docs = []
    for entry in entries:
        doc = Document(
            page_content=f"{entry['topic']}\n\n{entry['content']}",
            metadata={"id": entry["id"], "topic": entry["topic"], "category": entry["category"]},
        )
        docs.append(doc)
    return docs


def build_vectorstore(save_path="data/vectorstore"):
    entries = load_knowledge_base()
    docs = create_documents(entries)
    embeddings = get_embeddings()
    print(f"Embedding {len(docs)} knowledge base entries...")
    vs = FAISS.from_documents(docs, embeddings)
    Path(save_path).mkdir(parents=True, exist_ok=True)
    vs.save_local(save_path)
    print(f"Vector store saved to {save_path}")
    return vs


def load_vectorstore(save_path="data/vectorstore"):
    return FAISS.load_local(save_path, get_embeddings(), allow_dangerous_deserialization=True)


def get_or_build_vectorstore(save_path="data/vectorstore"):
    if (Path(save_path) / "index.faiss").exists():
        print("Loading existing vector store...")
        return load_vectorstore(save_path)
    return build_vectorstore(save_path)


if __name__ == "__main__":
    vs = build_vectorstore()
    results = vs.similarity_search("Tesla EV market share", k=3)
    for doc in results:
        print(f"  {doc.metadata['topic']}")
