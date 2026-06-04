# Guide de Contribution — PhD Complete Lab

Merci de votre intérêt pour contribuer au PhD Complete Lab !

## 🚀 Démarrage rapide

```bash
# Fork puis cloner
git clone https://github.com/VOTRE-USERNAME/phd-complete-lab.git
cd phd-complete-lab

# Créer une branche
git checkout -b feature/ma-fonctionnalite

# Installer les dépendances
python -m venv venv_phd
source venv_phd/bin/activate
pip install -r requirements.txt

# Vérifier que tout fonctionne
python run_pipeline.py
```

## 📋 Standards de code

- **Python 3.9+** minimum
- **Docstrings** pour toutes les fonctions publiques
- **Type hints** recommandés
- Vérifier la syntaxe : `python -m py_compile fichier.py`

## 🧱 Ajouter un nouveau matériau

Dans `config.py` :

```python
COMPOSITE_MATERIALS["Nouveau_Composite"] = {
    "E1": 120e3, "E2": 9e3, "G12": 4.5e3, "nu12": 0.32,
    "Xt": 1400, "Xc": 1100, "Yt": 45, "Yc": 180, "S12": 65,
    "K_IC_I": 0.45, "K_IC_II": 1.10,
    "Vf": 0.58, "rho": 1.62, "type": "CFRP",
    "description": "Description du matériau",
}
```

## 🤖 Ajouter un nouvel agent

```python
# agents/mon_agent.py
from agents.base_agent import BaseAgent

class MonAgent(BaseAgent):
    def __init__(self, llm=None):
        super().__init__("MonAgent", llm)

    def ma_fonction(self, param: str) -> dict:
        self.log(f"Traitement : {param}")
        # ... implémentation
        self.success("Terminé")
        return {"result": ...}
```

## 📥 Soumettre une Pull Request

1. Commits clairs : `feat: ajouter critère de Puck`
2. Tests passants (CI GitHub Actions)
3. README mis à jour si nécessaire
4. Pas de fichiers `.csv`, `.joblib` ou `.pdf` volumineux

## 📧 Contact

- **Doctorant :** Mokhtar Rahmani FOUAD
- **Issues :** [GitHub Issues](../../issues)
