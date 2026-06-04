"""analysis/trend_analyzer.py — Analyse des tendances de recherche."""
from datetime import datetime

class TrendAnalyzer:
    TRENDS_2024_2025 = [
        {"topic": "Physics-Informed Neural Networks (PINN) fracture", "growth": "très élevé", "score": 9.2},
        {"topic": "Graph Neural Networks for FEM", "growth": "élevé", "score": 8.5},
        {"topic": "Foundation models for materials", "growth": "élevé", "score": 8.3},
        {"topic": "Digital twin composite structures", "growth": "élevé", "score": 8.0},
        {"topic": "Active learning XFEM simulation", "growth": "modéré-élevé", "score": 7.8},
        {"topic": "Uncertainty quantification ML mechanics", "growth": "modéré", "score": 7.2},
        {"topic": "Transfer learning composites", "growth": "modéré", "score": 6.9},
        {"topic": "Explainable AI fracture (SHAP)", "growth": "modéré", "score": 6.5},
    ]

    def get_trends(self, domain: str = "ML fracture composites") -> list:
        return self.TRENDS_2024_2025

    def rank_topics(self, topics: list) -> list:
        scored = []
        for t in topics:
            base_score = 5.0
            for tr in self.TRENDS_2024_2025:
                if any(kw in t.lower() for kw in tr["topic"].lower().split()):
                    base_score = max(base_score, tr["score"])
            scored.append({"topic": t, "relevance_score": round(base_score, 1)})
        return sorted(scored, key=lambda x: -x["relevance_score"])

    def publication_forecast(self, topic: str) -> dict:
        return {
            "topic": topic,
            "estimated_impact": "élevé" if "composite" in topic.lower() or "PINN" in topic else "moyen",
            "target_journals": ["Composite Structures (IF 6.3)",
                                 "Engineering Fracture Mechanics (IF 4.7)",
                                 "Composites Part B (IF 9.1)"],
            "suggested_conferences": ["ICCM", "ECF", "ECCM"],
        }
