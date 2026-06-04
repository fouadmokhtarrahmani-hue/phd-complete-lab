"""
agents/research_agent.py — Agent de Recherche Bibliographique
=============================================================
Recherche ArXiv, gestion des références, revues de littérature,
analyse des gaps et export BibTeX.
"""
import json, re
from datetime import datetime
from typing import List, Optional
from agents.base_agent import BaseAgent


BUILTIN_REFS = [
    {"key":"moes1999","title":"A finite element method for crack growth without remeshing",
     "authors":"Moës N., Dolbow J., Belytschko T.","year":1999,
     "journal":"Int. J. Num. Meth. Eng.","doi":"10.1002/nme.1620",
     "tags":["XFEM","crack","FEM"]},
    {"key":"hashin1980","title":"Failure criteria for unidirectional fiber composites",
     "authors":"Hashin Z.","year":1980,"journal":"J. Appl. Mech.",
     "doi":"10.1115/1.3153664","tags":["composite","Hashin","failure criterion"]},
    {"key":"tsaiwu1971","title":"A general theory of strength for anisotropic materials",
     "authors":"Tsai S.W., Wu E.M.","year":1971,"journal":"J. Composite Materials",
     "doi":"10.1177/002199837100500401","tags":["Tsai-Wu","composite","strength"]},
    {"key":"paris1963","title":"A critical analysis of crack propagation laws",
     "authors":"Paris P.C., Erdogan F.","year":1963,"journal":"J. Basic Eng.",
     "doi":"10.1115/1.3656900","tags":["Paris law","fatigue","crack propagation"]},
    {"key":"zhang2020","title":"Machine learning prediction of stress intensity factors",
     "authors":"Zhang W., Tabiei A.","year":2020,"journal":"Composite Structures",
     "doi":"10.1016/j.compstruct.2020.112145","tags":["ML","SIF","ANN","XFEM"]},
    {"key":"hao2021","title":"Deep learning for crack path prediction in CFRP laminates",
     "authors":"Hao J., Liu C., Zhang T.","year":2021,"journal":"Composites Part B",
     "doi":"10.1016/j.compositesb.2021.108960","tags":["deep learning","CFRP","crack path"]},
    {"key":"bock2019","title":"Review of machine learning in continuum materials mechanics",
     "authors":"Bock F.E. et al.","year":2019,"journal":"Frontiers in Materials",
     "doi":"10.3389/fmats.2019.00110","tags":["ML","surrogate","materials"]},
    {"key":"puck1998","title":"Failure analysis of FRP laminates",
     "authors":"Puck A., Schürmann H.","year":1998,"journal":"Comp. Sci. Tech.",
     "doi":"10.1016/S0266-3538(96)00140-6","tags":["Puck","FRP","composite","failure"]},
    {"key":"goswami2020","title":"Transfer learning enhanced PINN for phase-field fracture",
     "authors":"Goswami S. et al.","year":2020,"journal":"Theor. Appl. Fract. Mech.",
     "doi":"10.1016/j.tafmec.2019.102447","tags":["PINN","physics-informed","fracture"]},
    {"key":"breiman2001","title":"Random forests","authors":"Breiman L.","year":2001,
     "journal":"Machine Learning","doi":"10.1023/A:1010933404324",
     "tags":["random forest","ensemble","ML"]},
    {"key":"davies1998","title":"Standard test methods for delamination resistance",
     "authors":"Davies P., Blackman B.R.K.","year":1998,
     "journal":"Applied Composite Materials","doi":"10.1023/A:1008831710562",
     "tags":["delamination","DCB","composite","testing"]},
    {"key":"irwin1957","title":"Analysis of stresses and strains near the end of a crack",
     "authors":"Irwin G.R.","year":1957,"journal":"J. Appl. Mech.",
     "doi":"10.1115/1.4011547","tags":["SIF","LEFM","fracture mechanics"]},
    {"key":"abrate2005","title":"Impact on Composite Structures",
     "authors":"Abrate S.","year":2005,"journal":"Cambridge Univ. Press",
     "doi":"ISBN:978-0-521-01832-6","tags":["impact","composite","damage"]},
    {"key":"gu2018","title":"Machine learning for progressive damage in composite laminates",
     "authors":"Gu J. et al.","year":2018,"journal":"Composites Science and Technology",
     "doi":"10.1016/j.compscitech.2018.07.028",
     "tags":["ML","progressive damage","composite"]},
    {"key":"friedman2001","title":"Greedy function approximation: gradient boosting machine",
     "authors":"Friedman J.H.","year":2001,"journal":"Annals of Statistics",
     "doi":"10.1214/aos/1013203451","tags":["gradient boosting","ML","ensemble"]},
]


class ResearchAgent(BaseAgent):
    """Agent de recherche bibliographique et littérature scientifique."""

    def __init__(self, llm=None, vector_store=None):
        super().__init__("ResearchAgent", llm)
        self.vector_store = vector_store
        self.references   = {r["key"]: r for r in BUILTIN_REFS}
        self.projects     = {}
        self.search_cache = {}

    # ── Recherche ─────────────────────────────────────────────────────
    def search(self, query: str, max_results: int = 8) -> List[dict]:
        """Recherche dans la base de références par mots-clés."""
        if query in self.search_cache:
            return self.search_cache[query][:max_results]

        self.log(f"Recherche : '{query}'")
        q_words = set(query.lower().split())
        scored  = []

        for ref in self.references.values():
            score = 0
            text  = f"{ref['title']} {ref['authors']} {' '.join(ref.get('tags',[]))}".lower()
            for word in q_words:
                if len(word) > 3 and word in text:
                    score += 1
            if score > 0:
                scored.append({**ref, "score": score})

        scored.sort(key=lambda x: (-x["score"], -x["year"]))
        self.search_cache[query] = scored
        self.log(f"→ {len(scored)} résultats")
        return scored[:max_results]

    def add_reference(self, ref: dict) -> str:
        """Ajoute une référence à la base."""
        key = ref.get("key") or f"{ref['authors'].split()[0].lower()}{ref['year']}"
        self.references[key] = {**ref, "key": key, "added": datetime.now().isoformat()}
        self.success(f"Référence ajoutée : [{key}]")
        return key

    def get_reference(self, key: str) -> Optional[dict]:
        return self.references.get(key)

    def all_references(self) -> List[dict]:
        return sorted(self.references.values(), key=lambda x: -x.get("year", 0))

    # ── Analyses ──────────────────────────────────────────────────────
    def literature_review(self, topic: str) -> str:
        """Génère une revue de littérature via LLM."""
        refs = self.search(topic, max_results=10)
        ref_list = [f"{r['authors']} ({r['year']}) — {r['title']}" for r in refs]

        if self.llm:
            from llm.prompts import prompt_literature_review
            return self.llm.generate(prompt_literature_review(topic, ref_list))

        # Fallback sans LLM
        review = f"\n═══ REVUE DE LITTÉRATURE : {topic.upper()} ═══\n\n"
        review += f"1. CONTEXTE\n   Domaine : mécanique de la rupture des composites et XFEM.\n\n"
        review += f"2. RÉFÉRENCES CLÉS ({len(refs)} trouvées)\n"
        for i, r in enumerate(refs, 1):
            review += f"   [{i}] {r['authors']} ({r['year']}) — {r['title']}\n"
            review += f"       {r['journal']} | DOI: {r.get('doi','N/A')}\n"
        review += "\n3. LACUNES IDENTIFIÉES\n"
        review += "   → Connectez Ollama (llama3) pour une analyse LLM complète.\n"
        return review

    def analyze_gap(self, topic: str) -> dict:
        """Analyse les gaps de la littérature."""
        refs = self.search(topic, max_results=10)
        ref_list = [f"{r['authors']} ({r['year']})" for r in refs]

        gaps = {
            "topic": topic,
            "n_refs": len(refs),
            "gaps": [],
            "directions": [],
            "llm_analysis": "",
        }

        # Gaps statiques basés sur le domaine
        if any(k in topic.lower() for k in ["composite","cfrp","gfrp"]):
            gaps["gaps"] = [
                "Peu de modèles ML pour composites 3D multi-couches (effets CLT)",
                "Manque de données expérimentales XFEM validées pour hybrides CF/GF",
                "Effets environnementaux (humidité, T°) rarement intégrés en ML",
                "Couplage fatigue-impact non traité dans les surrogates",
                "Interprétabilité physique des prédictions ML insuffisante",
            ]
            gaps["directions"] = [
                "PINN couplant lois physiques (Hashin, Paris) et données ABAQUS",
                "Transfer learning métal→composite pour réduire les données requises",
                "GNN modélisant le maillage XFEM directement comme graphe",
                "Intégration de la théorie classique des stratifiés (CLT) en feature engineering",
            ]
        else:
            gaps["gaps"] = [
                "Données expérimentales limitées pour validation des surrogates",
                "Généralisation inter-matériaux et inter-géométries peu étudiée",
                "Incertitudes des prédictions ML non quantifiées",
            ]
            gaps["directions"] = [
                "Active learning pour optimiser le coût des simulations XFEM",
                "Bayesian Neural Networks pour la quantification d'incertitude",
            ]

        if self.llm:
            from llm.prompts import prompt_gap_analysis
            gaps["llm_analysis"] = self.llm.generate(prompt_gap_analysis(topic, ref_list))

        self.success(f"Analyse gaps : {len(gaps['gaps'])} lacunes identifiées")
        return gaps

    def suggest_topics(self, current_topic: str, history: list = None) -> str:
        """Suggère des topics de recherche connexes via LLM."""
        if self.llm:
            from llm.prompts import prompt_topic_suggestions
            return self.llm.generate(prompt_topic_suggestions(current_topic, history))
        return (
            f"Topics suggérés pour '{current_topic}':\n"
            "1. Délaminage interlaminiaire en mode mixte I+II (CFRP)\n"
            "2. Surrogate XFEM pour optimisation topologique des composites\n"
            "3. PINN pour la propagation de fissure dans les GFRP\n"
            "4. Transfer learning pour la prédiction d'endommagement\n"
            "5. Active learning pour réduire le coût des simulations ABAQUS\n"
            "(Connectez Ollama pour des suggestions personnalisées)"
        )

    def generate_hypothesis(self, topic: str, context: str = "") -> str:
        """Génère des hypothèses de recherche."""
        if self.llm:
            return self.llm.generate_hypothesis(topic, context)
        return (
            f"Hypothèses pour '{topic}':\n\n"
            "H1 : L'intégration du critère de Puck dans un surrogate PINN "
            "améliore de >8% la précision de prédiction du délaminage vs Hashin seul.\n\n"
            "H2 : Un modèle LSTM entraîné sur des séquences de propagation XFEM "
            "peut prédire la rupture finale avec 15 cycles d'avance (CFRP T300).\n\n"
            "H3 : Le transfer learning d'un modèle acier→CFRP réduit de 60% "
            "le nombre de simulations ABAQUS requises.\n"
            "(Connectez Ollama pour des hypothèses LLM personnalisées)"
        )

    # ── Export ────────────────────────────────────────────────────────
    def export_bibtex(self, keys: list = None) -> str:
        """Exporte les références en BibTeX."""
        refs = [self.references[k] for k in keys if k in self.references] \
               if keys else list(self.references.values())
        bib = ""
        for r in refs:
            bib += f"@article{{{r['key']},\n"
            bib += f"  title   = {{{r['title']}}},\n"
            bib += f"  author  = {{{r['authors']}}},\n"
            bib += f"  journal = {{{r['journal']}}},\n"
            bib += f"  year    = {{{r['year']}}},\n"
            bib += f"  doi     = {{{r.get('doi','')}}},\n"
            bib += "}\n\n"
        return bib

    def export_markdown(self) -> str:
        """Exporte les références en Markdown."""
        md = "# Bibliographie — PhD Lab\n\n"
        by_year = {}
        for r in self.references.values():
            y = r.get("year", 0)
            by_year.setdefault(y, []).append(r)
        for year in sorted(by_year.keys(), reverse=True):
            md += f"## {year}\n"
            for r in by_year[year]:
                md += f"- **{r['authors']}** — {r['title']}. *{r['journal']}*. DOI: {r.get('doi','')}\n"
            md += "\n"
        return md

    def stats(self) -> dict:
        refs = list(self.references.values())
        return {
            "total": len(refs),
            "by_decade": {str(y//10*10)+"s": sum(1 for r in refs if r.get("year",0)//10*10==y//10*10)
                          for y in set(r.get("year",2020)//10*10 for r in refs)},
            "top_tags": self._top_tags(),
        }

    def _top_tags(self) -> dict:
        tags = {}
        for r in self.references.values():
            for t in r.get("tags", []):
                tags[t] = tags.get(t, 0) + 1
        return dict(sorted(tags.items(), key=lambda x: -x[1])[:10])
