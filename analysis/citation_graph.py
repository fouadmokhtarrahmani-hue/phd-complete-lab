"""analysis/citation_graph.py — Graphe de citations."""
import json
from pathlib import Path

class CitationGraph:
    def __init__(self, save_path="data/graphs/citation_graph"):
        self.save_path = Path(save_path)
        self.save_path.parent.mkdir(parents=True, exist_ok=True)
        self.nodes = {}   # key → {title, year, authors}
        self.edges = []   # (from_key, to_key)
        self._load()

    def _load(self):
        p = Path(str(self.save_path) + ".json")
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                self.nodes = data.get("nodes", {})
                self.edges = data.get("edges", [])
            except: pass

    def save(self):
        data = {"nodes": self.nodes, "edges": self.edges}
        Path(str(self.save_path) + ".json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_paper(self, key: str, title: str, year: int, authors: str = ""):
        self.nodes[key] = {"title": title, "year": year, "authors": authors}
        self.save()

    def add_citation(self, from_key: str, to_key: str):
        edge = (from_key, to_key)
        if edge not in self.edges:
            self.edges.append(edge)
            self.save()

    def get_cited_by(self, key: str) -> list:
        return [e[0] for e in self.edges if e[1] == key]

    def get_references(self, key: str) -> list:
        return [e[1] for e in self.edges if e[0] == key]

    def most_cited(self, top_n: int = 10) -> list:
        from collections import Counter
        cited_counts = Counter(e[1] for e in self.edges)
        return [(self.nodes.get(k, {}).get("title", k), c)
                for k, c in cited_counts.most_common(top_n)]

    def stats(self) -> dict:
        return {"nodes": len(self.nodes), "edges": len(self.edges),
                "density": len(self.edges)/max(len(self.nodes)**2, 1)}
