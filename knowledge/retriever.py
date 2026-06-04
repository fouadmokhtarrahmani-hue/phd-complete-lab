"""knowledge/retriever.py — Retrieval augmenté (RAG)."""
from knowledge.vector_store import VectorStore

class Retriever:
    def __init__(self, vector_store: VectorStore = None):
        self.vs = vector_store or VectorStore()

    def retrieve(self, query: str, n: int = 5) -> list:
        return self.vs.search(query, n)

    def retrieve_and_format(self, query: str, n: int = 5) -> str:
        docs = self.retrieve(query, n)
        if not docs:
            return "Aucun document pertinent trouvé."
        return "\n\n---\n\n".join([f"[{i+1}] {d['text'][:400]}..." for i,d in enumerate(docs)])
