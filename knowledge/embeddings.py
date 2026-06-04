"""knowledge/embeddings.py — Génération d'embeddings."""
class EmbeddingModel:
    def __init__(self, model="nomic-embed-text", base_url="http://localhost:11434"):
        self.model    = model
        self.base_url = base_url

    def embed(self, text: str) -> list:
        try:
            import requests
            r = requests.post(f"{self.base_url}/api/embeddings",
                              json={"model":self.model,"prompt":text}, timeout=30)
            return r.json().get("embedding", [])
        except Exception:
            return []

    def embed_batch(self, texts: list) -> list:
        return [self.embed(t) for t in texts]
