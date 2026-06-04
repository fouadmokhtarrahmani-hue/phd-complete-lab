"""
agents/discovery_agent.py — Agent de Découverte Scientifique
=============================================================
Génération d'hypothèses, suggestions de topics,
détection de tendances et opportunités de recherche.
"""
from datetime import datetime
from agents.base_agent import BaseAgent


class DiscoveryAgent(BaseAgent):
    """Agent de découverte et génération d'idées de recherche."""

    def __init__(self, llm=None):
        super().__init__("DiscoveryAgent", llm)
        self.generated_hypotheses = []
        self.explored_topics      = []
        self.research_map         = {}

    def generate_hypotheses(self, topic: str, context: str = "") -> list:
        self.log(f"Génération d'hypothèses : '{topic}'")
        if self.llm:
            text = self.llm.generate_hypothesis(topic, context)
            result = [{"topic": topic, "text": text,
                       "generated": datetime.now().isoformat(), "source": "LLM"}]
        else:
            result = [
                {"topic": topic, "source": "template", "generated": datetime.now().isoformat(),
                 "text": (
                    f"H1 : L'intégration du critère de Puck dans un surrogate PINN améliore "
                    f"de >8% la précision vs Hashin seul pour le délaminage CFRP.\n\n"
                    f"H2 : Un LSTM entraîné sur séquences XFEM prédit la rupture finale "
                    f"avec 15 cycles d'avance sur T300/époxyde (acc>92%).\n\n"
                    f"H3 : Transfer learning acier→CFRP réduit de 60% les simulations "
                    f"ABAQUS requises pour atteindre 90% d'accuracy."
                )},
            ]
        self.generated_hypotheses.extend(result)
        if topic not in self.explored_topics:
            self.explored_topics.append(topic)
        self.success(f"{len(result)} hypothèse(s) générée(s)")
        return result

    def suggest_topics(self, base_topic: str) -> list:
        self.log(f"Suggestion de topics à partir de : '{base_topic}'")
        if self.llm:
            text = self.llm.generate(
                f"Propose 6 sujets de recherche connexes et innovants à '{base_topic}' "
                f"en mécanique des composites/XFEM. Format: liste numérotée avec titre + justification."
            )
            return [{"topic": base_topic, "suggestions_text": text, "source": "LLM"}]
        return [
            {"rank": 1, "topic": "Délaminage mode mixte I+II CFRP par PINN"},
            {"rank": 2, "topic": "Surrogate XFEM 3D pour optimisation topologique"},
            {"rank": 3, "topic": "GNN sur maillage éléments finis"},
            {"rank": 4, "topic": "Transfer learning inter-matériaux composites"},
            {"rank": 5, "topic": "Active learning pour réduire simulations ABAQUS"},
            {"rank": 6, "topic": "Uncertainty quantification propagation fissure"},
        ]

    def map_research_landscape(self, domain: str) -> dict:
        self.log(f"Cartographie du domaine : '{domain}'")
        landscape = {
            "domain": domain,
            "mature_areas": [
                "XFEM mécanique de la rupture classique",
                "Critères de rupture composites (Hashin, Tsai-Wu)",
                "Paris Law et mécanique de la fatigue",
            ],
            "emerging_areas": [
                "ML/DL surrogate pour simulation mécanique",
                "PINN pour endommagement composites",
                "GNN appliqués aux éléments finis",
            ],
            "unexplored_gaps": [
                "Couplage fatigue-impact-température en ML",
                "Délaminage 3D multi-plis par deep learning",
                "Interprétabilité physique des surrogates (SHAP mécanique)",
            ],
            "recommended_focus": "ML surrogate XFEM composites avec interprétabilité",
            "generated": datetime.now().isoformat(),
        }
        self.research_map[domain] = landscape
        if self.llm:
            landscape["llm_analysis"] = self.llm.generate(
                f"Analyse le paysage de recherche en '{domain}' : tendances, gaps et opportunités."
            )
        return landscape

    def get_history(self) -> dict:
        return {
            "hypotheses_count": len(self.generated_hypotheses),
            "topics_explored": self.explored_topics,
            "domains_mapped": list(self.research_map.keys()),
        }
