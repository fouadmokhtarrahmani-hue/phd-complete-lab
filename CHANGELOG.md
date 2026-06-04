# Changelog — PhD Complete Lab

Toutes les modifications notables sont documentées ici.

## [3.0.0] — 2026-06-04

### ✨ Ajouté
- Sélection libre du modèle Ollama depuis la sidebar (llama3, mistral, phi3…)
- Bouton Pull model pour télécharger de nouveaux modèles depuis l'interface
- 8 agents intelligents complets (Prédiction, Recherche, Rédaction, Simulation…)
- Simulation ABAQUS avec paramètres totalement libres (CT, DCB, ENF, Plaque)
- Support matériau personnalisé (saisie libre des propriétés)
- Interface Streamlit 11 pages
- Pipeline PADOC 10 étapes — Gradient Boosting 95.0% accuracy
- Base de connaissances vectorielle (ChromaDB + JSON fallback)
- Agent de découverte scientifique (hypothèses, gaps, tendances)
- Gestion de projets de recherche

### 🔧 Corrigé
- `TypeError: can't multiply sequence by non-int` — conversion de types sécurisée
- `Erreur LLM 404` — gestion correcte modèle non installé
- Auto-détection forcée sur phi3 — supprimée, choix libre
- Duplication `list_models()` dans ollama_client.py
- Indentation incorrecte dans `generate()` try/except
- Caractères accentués brisés dans les PDFs (é, è, ê, ë…)

### 📊 ML
- Dataset : 800 échantillons (40% métaux, 60% composites)
- 6 matériaux composites + 4 métaux
- 35 features mécaniques incluant critères Hashin et Tsai-Wu
- Validation 5-fold StratifiedKFold

## [2.0.0] — 2026-05-27

### ✨ Ajouté
- Fusion PhD Lab original + pipeline ML PADOC
- Matériaux composites (CFRP, GFRP, hybrides)
- Critères de rupture : Hashin, Tsai-Wu, Paris Law

### 🔧 Corrigé
- Clés inconsistantes `test_acc` / `accuracy` / `acc`

## [1.0.0] — 2026-05-20

### ✨ Initial
- PhD Lab original (LLM + agents)
- Pipeline ML basique
