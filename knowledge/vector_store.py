"""knowledge/vector_store.py — Base de connaissances vectorielle."""
import json, hashlib
from pathlib import Path
from datetime import datetime

class VectorStore:
    def __init__(self, db_path="data/embeddings/phd_lab_index"):
        self.db_path   = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.json_path = Path("data/embeddings/knowledge_base.json")
        self._db       = self._load()
        self._chroma   = False
        self._try_chroma()

    def _try_chroma(self):
        try:
            import chromadb
            client = chromadb.PersistentClient(path=str(self.db_path))
            self._col = client.get_or_create_collection("phd_lab", metadata={"hnsw:space":"cosine"})
            self._chroma = True
        except Exception:
            self._chroma = False

    def _load(self) -> dict:
        if self.json_path.exists():
            try: return json.loads(self.json_path.read_text(encoding="utf-8"))
            except: pass
        return {"documents": []}

    def _save(self):
        self.json_path.parent.mkdir(exist_ok=True)
        self.json_path.write_text(json.dumps(self._db, ensure_ascii=False, indent=2), encoding="utf-8")

    def add(self, text: str, meta: dict = None) -> str:
        doc_id = hashlib.md5(text.encode()).hexdigest()[:16]
        m = {**(meta or {}), "added_at": datetime.now().isoformat()}
        if self._chroma:
            try: self._col.add(documents=[text], metadatas=[m], ids=[doc_id])
            except: pass
        ids = [d.get("id") for d in self._db["documents"]]
        if doc_id not in ids:
            self._db["documents"].append({"id":doc_id,"text":text,"meta":m})
            self._save()
        return doc_id

    def search(self, query: str, n: int = 5) -> list:
        if self._chroma:
            try:
                r = self._col.query(query_texts=[query], n_results=min(n, max(1, self._col.count())))
                return [{"text":d,"meta":m} for d,m in zip(r["documents"][0], r["metadatas"][0])]
            except: pass
        kws = query.lower().split()
        scored = []
        for doc in self._db["documents"]:
            s = sum(1 for k in kws if k in doc["text"].lower())
            if s > 0: scored.append({**doc, "score":s})
        scored.sort(key=lambda x: -x["score"])
        return scored[:n]

    def count(self) -> int: return len(self._db["documents"])
    def __len__(self): return self.count()
    def __repr__(self): return f"<VectorStore mode={'ChromaDB' if self._chroma else 'JSON'} docs={self.count()}>"
