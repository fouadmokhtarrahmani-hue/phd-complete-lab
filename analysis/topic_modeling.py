"""analysis/topic_modeling.py — Modélisation de topics."""
import re
from collections import Counter

class TopicModeler:
    DOMAIN_TOPICS = {
        "XFEM & simulation": ["xfem","abaqus","finite element","crack","mesh","enrichment"],
        "Matériaux composites": ["composite","cfrp","gfrp","fiber","laminate","delamination","ply"],
        "Machine Learning": ["machine learning","neural network","random forest","gradient boosting","prediction"],
        "Mécanique rupture": ["fracture","stress intensity","paris law","fatigue","propagation","k_i"],
        "Critères rupture": ["hashin","tsai-wu","puck","failure criterion","damage"],
        "Deep Learning": ["deep learning","cnn","lstm","transformer","pinn"],
    }

    def extract_topics(self, text: str) -> dict:
        text_lower = text.lower()
        scores = {}
        for topic, keywords in self.DOMAIN_TOPICS.items():
            score = sum(text_lower.count(kw) for kw in keywords)
            if score > 0:
                scores[topic] = score
        return dict(sorted(scores.items(), key=lambda x: -x[1]))

    def dominant_topic(self, text: str) -> str:
        topics = self.extract_topics(text)
        return next(iter(topics), "Non classifié")

    def word_frequency(self, texts: list, top_n: int = 20) -> list:
        all_words = []
        stopwords = {"the","a","of","in","and","to","is","for","with","on","that","are","this","from"}
        for t in texts:
            words = re.findall(r'\b[a-z]{4,}\b', t.lower())
            all_words.extend([w for w in words if w not in stopwords])
        return Counter(all_words).most_common(top_n)
