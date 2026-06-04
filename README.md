<div align="center">

# 🔬 PhD Complete Lab

### Prédiction Numérique de l'Endommagement par Propagation de Fissure
#### dans les Matériaux Composites et Métalliques

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3%2B-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Ollama](https://img.shields.io/badge/LLM-Ollama-black?logo=ollama)](https://ollama.ai)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PADOC](https://img.shields.io/badge/Formation-PADOC%20IA%202025--2026-navy)](https://enp.dz)

---

**Doctorant :** Mokhtar Rahmani FOUAD  
**Établissement :** ENP — École Nationale Polytechnique d'Alger  
**Formation :** PADOC — Intelligence Artificielle 2025–2026  
**Domaine :** Génie Mécanique / Mécanique de la Rupture / XFEM

---

</div>

## 🎯 Description

Le **PhD Complete Lab** est un laboratoire de recherche doctoral unifié combinant :

- 🤖 **Machine Learning** (RF, Gradient Boosting, SVM) — surrogate XFEM/ABAQUS  
- 🧱 **6 matériaux composites** (CFRP, GFRP, hybrides, tissus) + **4 métaux**  
- 🔩 **Génération de scripts ABAQUS** (CT, DCB, ENF, Plaque) — paramètres totalement libres  
- 🧠 **LLM Ollama** avec sélection libre du modèle (llama3, mistral, phi3…)  
- 📚 **8 agents intelligents** — Prédiction, Recherche, Rédaction, Simulation…  
- 🌐 **Interface Streamlit 11 pages** — prédiction temps réel, bibliographie, projets

### ⚡ Gain computationnel

| Méthode | Temps | Gain |
|---------|-------|------|
| XFEM/ABAQUS | ~8 heures | — |
| ML Surrogate | < 1 ms | **×10⁷** |

---

## 🚀 Installation Rapide

```bash
# 1. Cloner le dépôt
git clone https://github.com/MokhtarRahmani/phd-complete-lab.git
cd phd-complete-lab

# 2. Environnement virtuel (recommandé)
python -m venv venv_phd
source venv_phd/bin/activate        # Linux/macOS
# venv_phd\Scripts\activate          # Windows

# 3. Dépendances
pip install -r requirements.txt

# 4. Pipeline ML
python run_pipeline.py

# 5. Interface web
streamlit run app.py
```

**LLM (optionnel) :**
```bash
ollama serve
ollama pull llama3   # ou mistral, phi3, gemma…
```

---

## 📁 Structure du Projet

```
phd-complete-lab/
│
├── app.py                    ← Interface Streamlit (11 pages)
├── config.py                 ← Configuration & matériaux
├── run_pipeline.py           ← Pipeline ML CLI
├── requirements.txt          ← Dépendances Python
│
├── agents/                   ← 8 agents intelligents
│   ├── base_agent.py                 # Logging, mémoire, LLM
│   ├── crack_prediction_agent.py     # ML prédiction ★
│   ├── research_agent.py             # Bibliographie
│   ├── writing_agent.py              # Rédaction scientifique
│   ├── literature_agent.py           # ArXiv & articles
│   ├── discovery_agent.py            # Hypothèses & gaps
│   ├── project_agent.py              # Gestion projets
│   └── simulation_agent.py           # Scripts ABAQUS
│
├── llm/                      ← Client LLM Ollama
│   ├── ollama_client.py              # Connexion + sélection modèle
│   ├── prompts.py                    # Templates de prompts
│   └── generator.py                  # Générateur de contenu
│
├── ml/                       ← Pipeline ML PADOC
│   ├── data_generator.py             # Données XFEM (métaux + composites)
│   └── pipeline.py                   # 10 étapes PADOC
│
├── knowledge/                ← Base de connaissances
│   ├── vector_store.py               # ChromaDB / JSON fallback
│   ├── embeddings.py                 # Embeddings vectoriels
│   └── retriever.py                  # RAG retriever
│
├── ingestion/                ← Ingestion de données
│   ├── pdf_parser.py                 # Parsing PDF
│   ├── arxiv_downloader.py           # Téléchargement ArXiv
│   └── chunker.py                    # Découpage texte
│
├── analysis/                 ← Analyses scientifiques
│   ├── gap_detector.py               # Détection gaps
│   ├── trend_analyzer.py             # Tendances 2024-25
│   ├── topic_modeling.py             # Modélisation topics
│   └── citation_graph.py             # Graphe citations
│
└── utils/                    ← Utilitaires
    ├── helpers.py
    └── logger.py
```

---

## 🧱 Matériaux Supportés

### Composites (60% du dataset)
| Matériau | E₁ (GPa) | K_IC Mode I | Description |
|---------|-----------|-------------|-------------|
| CFRP T300/Époxyde | 140 | 0.50 | Aérospatiale |
| CFRP HM/Époxyde | 180 | 0.40 | Haute rigidité |
| GFRP E-glass | 45 | 0.60 | Génie civil |
| GFRP S-glass | 55 | 0.65 | Haute résistance |
| Hybride CF/GF | 90 | 0.55 | Équilibré |
| Tissu Carbone 2D | 65 | 0.60 | Quasi-isotrope |

### Métalliques (40% du dataset)
| Matériau | E (GPa) | Fy (MPa) | K_IC (MPa√m) |
|---------|---------|----------|--------------|
| Acier S355 | 210 | 355 | 50 |
| Acier Inox 316 | 193 | 290 | 80 |
| Aluminium 6061 | 70 | 276 | 29 |
| Titane Ti-6Al-4V | 114 | 880 | 75 |

---

## 📊 Résultats ML

| Modèle | CV Accuracy | Test Accuracy | F1-macro |
|--------|------------|---------------|----------|
| **Gradient Boosting** | 0.9016 ±0.025 | **0.9500** | **0.914** |
| Random Forest | 0.8266 ±0.027 | 0.8688 | 0.738 |
| SVM (RBF) | 0.6719 ±0.044 | 0.7125 | 0.590 |

**Features les plus importantes :**
1. θ_deg (angle de pli) — 13.4%
2. K_I (MPa√m) — 7.6%
3. Risque de délaminage — 7.4%
4. G énergie de libération — 7.4%
5. Indice de Hashin — 5.0%

---

## 🔩 Simulation ABAQUS

Génération de scripts Python ABAQUS complets avec **paramètres totalement libres** :

| Script | Paramètres configurables |
|--------|------------------------|
| **CT Specimen** | Géométrie, matériau, XFEM, maillage, sorties, CPU/GPU |
| **DCB Mode I** | GIc, GIIc, σmax, τmax, Knn, exposant B-K, maillage |
| **ENF Mode II** | 3-point bending, GIIc, force centrale |
| **Plaque composite** | Empilement libre ([0/45/-45/90]s), conditions aux limites |

---

## 🧠 Sélection du Modèle LLM

Depuis la **sidebar Streamlit** :
- Voir tous les modèles Ollama installés
- Changer de modèle en un clic (llama3, mistral, phi3, gemma, qwen2…)
- Télécharger un nouveau modèle directement depuis l'interface
- Indicateur visuel 🟢/🟡/🔴 en temps réel

---

## 📋 Pipeline PADOC — 10 Étapes

```
1. Définition de la problématique
2. Recherche bibliographique (Hashin 1980, Moës 1999, Paris 1963…)
3. Présentation du dataset (800 éch., 35 features)
4. Analyse exploratoire (EDA)
5. Prétraitement (LabelEncoder, StandardScaler)
6. Séparation train/test (80/20 stratifié)
7. Construction des modèles (RF, GB, SVM)
8. Entraînement (5-fold StratifiedKFold)
9. Évaluation (95.0% accuracy — Gradient Boosting)
10. Analyse et discussion
```

---

## 📚 Références Clés

- Moës, Dolbow, Belytschko (1999) — *XFEM for crack growth without remeshing*
- Hashin Z. (1980) — *Failure criteria for unidirectional fiber composites*
- Paris, Erdogan (1963) — *A critical analysis of crack propagation laws*
- Tsai, Wu (1971) — *A general theory of strength for anisotropic materials*
- Zhang et al. (2020) — *ML prediction of stress intensity factors (R²=0.97)*
- Hao et al. (2021) — *Deep learning for crack path in CFRP (94% acc.)*

---

## 🛠️ Technologies

![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/-scikit--learn-F7931E?logo=scikit-learn&logoColor=white)
![NumPy](https://img.shields.io/badge/-NumPy-013243?logo=numpy&logoColor=white)
![Pandas](https://img.shields.io/badge/-Pandas-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/-Matplotlib-11557c)
![Ollama](https://img.shields.io/badge/-Ollama-black)
![ChromaDB](https://img.shields.io/badge/-ChromaDB-orange)

---

## 📄 Licence

Ce projet est sous licence MIT — voir le fichier [LICENSE](LICENSE).

---

<div align="center">

**ENP — École Nationale Polytechnique d'Alger**  
Formation Doctorale PADOC — Intelligence Artificielle 2025–2026  
*Mokhtar Rahmani FOUAD*

</div>
