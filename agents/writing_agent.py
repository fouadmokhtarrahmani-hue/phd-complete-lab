"""
agents/writing_agent.py — Agent de Rédaction Scientifique
==========================================================
Rédaction d'articles, sections, rapports, résumés,
critique de textes et amélioration de la rédaction.
"""
import json
from datetime import datetime
from agents.base_agent import BaseAgent


SECTION_TEMPLATES = {
    "introduction": {
        "structure": ["Contexte général", "Problématique", "Objectifs", "Plan"],
        "words": "400-600",
    },
    "methodes": {
        "structure": ["Matériaux étudiés", "Méthode numérique/expérimentale",
                      "Pipeline ML", "Métriques d'évaluation"],
        "words": "600-900",
    },
    "resultats": {
        "structure": ["Présentation des résultats", "Figures et tableaux",
                      "Comparaison des approches"],
        "words": "400-700",
    },
    "discussion": {
        "structure": ["Interprétation physique", "Comparaison littérature",
                      "Limites", "Perspectives"],
        "words": "500-800",
    },
    "abstract": {
        "structure": ["Contexte", "Objectif", "Méthode", "Résultats", "Conclusion"],
        "words": "150-250",
    },
    "conclusion": {
        "structure": ["Bilan des contributions", "Résultats clés",
                      "Limites et perspectives"],
        "words": "300-500",
    },
}


class WritingAgent(BaseAgent):
    """Agent de rédaction et amélioration de textes scientifiques."""

    def __init__(self, llm=None):
        super().__init__("WritingAgent", llm)
        self.documents = {}     # doc_id → {title, content, sections, meta}
        self.drafts    = {}     # draft_id → text

    # ── Création de documents ─────────────────────────────────────────
    def create_document(self, title: str, doc_type: str = "article") -> str:
        doc_id = f"doc_{len(self.documents)+1:03d}"
        self.documents[doc_id] = {
            "id": doc_id, "title": title, "type": doc_type,
            "sections": {}, "created": datetime.now().isoformat(),
            "modified": datetime.now().isoformat(),
        }
        self.success(f"Document créé : [{doc_id}] {title}")
        return doc_id

    def write_section(self, doc_id: str, section: str, topic: str,
                       context: str = "") -> str:
        """Rédige une section via LLM ou template."""
        self.log(f"Rédaction section '{section}' pour [{doc_id}]")

        if self.llm:
            from llm.prompts import prompt_write_section
            content = self.llm.generate(prompt_write_section(section, topic, context))
        else:
            tmpl = SECTION_TEMPLATES.get(section.lower(), {})
            structure = tmpl.get("structure", ["Contenu à rédiger"])
            content = (
                f"## {section.title()}\n\n"
                f"[Connectez Ollama pour générer cette section automatiquement]\n\n"
                f"Structure suggérée ({tmpl.get('words','300-500')} mots) :\n"
            )
            for i, s in enumerate(structure, 1):
                content += f"{i}. {s}\n"

        if doc_id in self.documents:
            self.documents[doc_id]["sections"][section] = content
            self.documents[doc_id]["modified"] = datetime.now().isoformat()

        self.success(f"Section '{section}' rédigée ({len(content)} chars)")
        return content

    def write_abstract(self, topic: str, methods: str,
                        results: str, keywords: list = None) -> str:
        """Génère un résumé structuré."""
        if self.llm:
            prompt = (
                f"Rédige un résumé scientifique de 200 mots pour :\n"
                f"Sujet : {topic}\nMéthodes : {methods}\nRésultats : {results}\n"
                f"Mots-clés : {', '.join(keywords or [])}"
            )
            return self.llm.generate(prompt)
        return (
            f"Résumé — {topic}\n\n"
            f"Ce travail présente une approche de Machine Learning pour {topic}. "
            f"Les méthodes utilisées incluent {methods}. "
            f"Les résultats montrent {results}. "
            f"\n\nMots-clés : {', '.join(keywords or ['XFEM', 'composites', 'ML'])}\n"
            "(Connectez Ollama pour un résumé généré automatiquement)"
        )

    def critique_text(self, text: str) -> str:
        """Critique et améliore un texte scientifique."""
        if self.llm:
            from llm.prompts import prompt_critique_text
            return self.llm.generate(prompt_critique_text(text))
        return (
            "Critique du texte :\n\n"
            "1. Clarté : Vérifiez la précision des termes techniques.\n"
            "2. Références : Ajoutez des citations pour chaque affirmation clé.\n"
            "3. Structure : Assurez-vous que chaque paragraphe a une idée principale.\n"
            "4. Cohérence : Vérifiez la continuité entre les sections.\n"
            "(Connectez Ollama pour une critique LLM détaillée)"
        )

    def improve_text(self, text: str, instruction: str = "améliore le style") -> str:
        """Améliore un texte selon une instruction."""
        if self.llm:
            prompt = f"Améliore ce texte scientifique ({instruction}):\n\n{text}"
            return self.llm.generate(prompt, system="Tu es un expert en rédaction scientifique en français.")
        return text + "\n\n[Améliorations LLM disponibles avec Ollama]"

    def translate_to_english(self, text: str) -> str:
        """Traduit un texte en anglais académique."""
        if self.llm:
            prompt = f"Traduis ce texte en anglais académique scientifique:\n\n{text}"
            return self.llm.generate(prompt)
        return "[Traduction disponible avec Ollama connecté]"

    # ── Export ────────────────────────────────────────────────────────
    def export_document(self, doc_id: str, fmt: str = "markdown") -> str:
        if doc_id not in self.documents:
            return f"Document [{doc_id}] introuvable"
        doc = self.documents[doc_id]
        if fmt == "markdown":
            md = f"# {doc['title']}\n\n"
            for name, content in doc["sections"].items():
                md += f"## {name.title()}\n\n{content}\n\n"
            return md
        elif fmt == "latex":
            tex = f"\\section{{{doc['title']}}}\n\n"
            for name, content in doc["sections"].items():
                tex += f"\\subsection{{{name.title()}}}\n{content}\n\n"
            return tex
        return json.dumps(doc, ensure_ascii=False, indent=2)

    def list_documents(self) -> list:
        return [{"id": d["id"], "title": d["title"],
                 "type": d["type"], "sections": list(d["sections"].keys()),
                 "modified": d["modified"]}
                for d in self.documents.values()]

    def get_section_templates(self) -> dict:
        return SECTION_TEMPLATES

    def full_article_outline(self, topic: str) -> dict:
        """Génère un plan complet d'article."""
        return {
            "title": f"Prédiction ML de l'endommagement par fissuration — {topic}",
            "sections": list(SECTION_TEMPLATES.keys()),
            "estimated_words": "4000-6000",
            "target_journals": [
                "Composite Structures (IF 6.3)",
                "Engineering Fracture Mechanics (IF 4.7)",
                "Composites Part B (IF 9.1)",
                "Computers & Structures (IF 4.4)",
            ],
        }
