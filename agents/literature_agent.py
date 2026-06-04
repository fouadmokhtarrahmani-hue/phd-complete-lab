"""
agents/literature_agent.py — Agent Littérature & ArXiv
=======================================================
"""
import json
from datetime import datetime
from agents.base_agent import BaseAgent

try:
    import urllib.request, urllib.parse, xml.etree.ElementTree as ET
    ARXIV_OK = True
except ImportError:
    ARXIV_OK = False


class LiteratureAgent(BaseAgent):
    """Agent de recherche ArXiv et gestion de la littérature."""

    ARXIV_BASE = "http://export.arxiv.org/api/query?"

    def __init__(self, llm=None, cache_dir="data/cache"):
        super().__init__("LiteratureAgent", llm)
        self.cache_dir  = cache_dir
        self.papers     = {}     # arxiv_id → paper_dict
        self.read_list  = []
        self.favorites  = []

    def search_arxiv(self, query: str, max_results: int = 10) -> list:
        """Recherche sur ArXiv."""
        self.log(f"ArXiv search: '{query}'")
        if not ARXIV_OK:
            return self._mock_papers(query)
        try:
            params = urllib.parse.urlencode({
                "search_query": f"all:{query}",
                "max_results": max_results,
                "sortBy": "relevance",
                "sortOrder": "descending",
            })
            url = self.ARXIV_BASE + params
            req = urllib.request.Request(url, headers={"User-Agent": "PhDLab/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                xml_data = resp.read().decode("utf-8")
            return self._parse_arxiv_xml(xml_data)
        except Exception as e:
            self.warning(f"ArXiv inaccessible: {e}")
            return self._mock_papers(query)

    def _parse_arxiv_xml(self, xml_str: str) -> list:
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        root = ET.fromstring(xml_str)
        papers = []
        for entry in root.findall("atom:entry", ns):
            arxiv_id = entry.find("atom:id", ns).text.split("/abs/")[-1]
            title    = entry.find("atom:title", ns).text.strip().replace("\n", " ")
            summary  = entry.find("atom:summary", ns).text.strip()[:500]
            authors  = [a.find("atom:name", ns).text
                        for a in entry.findall("atom:author", ns)]
            published = entry.find("atom:published", ns).text[:10]
            paper = {
                "arxiv_id": arxiv_id, "title": title, "abstract": summary,
                "authors": authors, "published": published,
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "pdf": f"https://arxiv.org/pdf/{arxiv_id}",
            }
            self.papers[arxiv_id] = paper
            papers.append(paper)
        self.log(f"→ {len(papers)} articles trouvés")
        return papers

    def _mock_papers(self, query: str) -> list:
        return [
            {"arxiv_id":"2401.00001","title":f"Machine Learning for Crack Detection in CFRP: {query}",
             "authors":["A. Smith","B. Jones"],"published":"2024-01-15",
             "abstract":"We propose a deep learning surrogate for XFEM crack path prediction...",
             "url":"https://arxiv.org/abs/2401.00001","pdf":"https://arxiv.org/pdf/2401.00001"},
            {"arxiv_id":"2312.00002","title":f"XFEM-ML Integration for Composite Damage: {query}",
             "authors":["C. Zhang","D. Liu"],"published":"2023-12-10",
             "abstract":"Physics-informed neural networks for fracture mechanics in composites...",
             "url":"https://arxiv.org/abs/2312.00002","pdf":"https://arxiv.org/pdf/2312.00002"},
        ]

    def add_to_readlist(self, arxiv_id: str):
        if arxiv_id not in self.read_list:
            self.read_list.append(arxiv_id)
            self.success(f"Ajouté à la liste de lecture: {arxiv_id}")

    def mark_favorite(self, arxiv_id: str):
        if arxiv_id not in self.favorites:
            self.favorites.append(arxiv_id)
            self.success(f"Favori: {arxiv_id}")

    def summarize_paper(self, arxiv_id: str) -> str:
        paper = self.papers.get(arxiv_id)
        if not paper:
            return f"Article {arxiv_id} non trouvé"
        if self.llm:
            return self.llm.summarize_paper(paper["title"], paper["abstract"])
        return (
            f"Titre : {paper['title']}\n"
            f"Auteurs : {', '.join(paper['authors'])}\n"
            f"Résumé : {paper['abstract']}\n"
            "(Connectez Ollama pour un résumé LLM complet)"
        )

    def trending_topics(self) -> list:
        return [
            "Physics-informed neural networks fracture mechanics",
            "XFEM machine learning composite delamination",
            "Graph neural networks finite element",
            "Transfer learning materials science",
            "Uncertainty quantification crack propagation",
        ]
