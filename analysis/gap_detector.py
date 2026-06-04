"""analysis/gap_detector.py — Détection automatique des gaps."""
from agents.base_agent import BaseAgent

class GapDetector(BaseAgent):
    def __init__(self, llm=None):
        super().__init__("GapDetector", llm)
        self.detected_gaps = []

    def detect(self, topic: str, refs: list = None) -> dict:
        self.log(f"Détection gaps : '{topic}'")
        gaps = {
            "topic": topic,
            "structural_gaps": self._structural_gaps(topic),
            "methodological_gaps": self._method_gaps(topic),
            "data_gaps": ["Manque de datasets XFEM publics pour composites hybrides",
                          "Peu de données expérimentales validées DCB/ENF couplées ML"],
        }
        if self.llm and refs:
            from llm.prompts import prompt_gap_analysis
            gaps["llm_analysis"] = self.llm.generate(
                prompt_gap_analysis(topic, [f"{r.get('authors','')} ({r.get('year','')})" for r in (refs or [])]))
        self.detected_gaps.append(gaps)
        return gaps

    def _structural_gaps(self, topic: str) -> list:
        if "composite" in topic.lower():
            return ["Couplage fatigue-impact non modélisé en ML",
                    "Effets de stratification 3D (CLT) absents des surrogates",
                    "Vieillissement hygrothermal des CFRP non intégré"]
        return ["Données multi-matériaux rares", "Effets d'échelle non étudiés"]

    def _method_gaps(self, topic: str) -> list:
        return ["Incertitudes des prédictions ML non quantifiées (pas de bayésien)",
                "Interprétabilité physique insuffisante (SHAP non couplé à la mécanique)",
                "Transfer learning inter-matériaux non exploité"]
