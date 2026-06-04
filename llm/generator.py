"""
llm/generator.py — Générateur de Contenu Scientifique
======================================================
"""
from llm.ollama_client import OllamaClient
from llm.prompts import *


class ContentGenerator:
    """Génère du contenu scientifique via LLM."""

    def __init__(self, llm: OllamaClient = None):
        self.llm = llm or OllamaClient()

    def literature_review(self, topic: str, refs: list = None) -> str:
        return self.llm.generate(prompt_literature_review(topic, refs),
                                  system=SYSTEM_RESEARCHER)

    def gap_analysis(self, topic: str, refs: list) -> str:
        return self.llm.generate(prompt_gap_analysis(topic, refs),
                                  system=SYSTEM_RESEARCHER)

    def hypothesis(self, topic: str, context: str = "") -> str:
        return self.llm.generate(prompt_hypothesis(topic, context),
                                  system=SYSTEM_RESEARCHER)

    def explain_prediction(self, material: str, pred_class: str,
                            confidence: float, ki: float,
                            hashin: float = None, delam: float = None) -> str:
        return self.llm.generate(
            prompt_explain_prediction(material, pred_class, confidence, ki, hashin, delam),
            system=SYSTEM_RESEARCHER)

    def write_section(self, section: str, topic: str, context: str = "") -> str:
        return self.llm.generate(prompt_write_section(section, topic, context),
                                  system=SYSTEM_WRITER)

    def critique(self, text: str) -> str:
        return self.llm.generate(prompt_critique_text(text),
                                  system=SYSTEM_CRITIC)

    def topic_suggestions(self, topic: str, history: list = None) -> str:
        return self.llm.generate(prompt_topic_suggestions(topic, history),
                                  system=SYSTEM_RESEARCHER)
