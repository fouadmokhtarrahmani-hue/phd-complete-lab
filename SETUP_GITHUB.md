# 📘 Guide : Publier sur GitHub

## Étape 1 — Créer le dépôt sur GitHub

1. Aller sur [github.com](https://github.com) → **Connectez-vous**
2. Cliquer **"+"** en haut à droite → **"New repository"**
3. Remplir :
   - **Repository name :** `phd-complete-lab`
   - **Description :** `Prédiction ML de la fissuration XFEM · Composites & Métaux · PADOC 2025-2026`
   - **Visibility :** Public ✅ (ou Private)
   - **NE PAS** cocher "Add a README" (on en a déjà un)
4. Cliquer **"Create repository"**

## Étape 2 — Publier depuis votre machine

Ouvrez un terminal dans le dossier `phd_complete_lab` :

```bash
# Initialiser git (si pas encore fait)
git init
git branch -M main

# Configurer votre identité
git config user.name "Mokhtar Rahmani FOUAD"
git config user.email "votre@email.com"

# Ajouter tous les fichiers
git add .

# Premier commit
git commit -m "🎉 Initial commit — PhD Complete Lab v3.0"

# Lier au dépôt GitHub (remplacez VOTRE-USERNAME)
git remote add origin https://github.com/VOTRE-USERNAME/phd-complete-lab.git

# Pousser
git push -u origin main
```

## Étape 3 — Vérifier sur GitHub

- ✅ README s'affiche automatiquement
- ✅ Badges de statut visibles
- ✅ Structure des dossiers claire

## Commandes Git utiles

```bash
# Voir le statut
git status

# Ajouter des modifications
git add .
git commit -m "feat: description du changement"
git push

# Créer une nouvelle branche
git checkout -b feature/nouvelle-fonctionnalite

# Voir l'historique
git log --oneline
```

## Structure du dépôt GitHub

```
phd-complete-lab/
├── .github/
│   ├── workflows/ci.yml          ← Tests automatiques
│   ├── ISSUE_TEMPLATE/           ← Templates pour issues
│   └── pull_request_template.md  ← Template PR
├── README.md                     ← Page principale (avec badges)
├── LICENSE                       ← MIT License
├── CONTRIBUTING.md               ← Guide contribution
├── CHANGELOG.md                  ← Historique versions
├── requirements.txt              ← Dépendances
├── app.py                        ← Application principale
└── ...                           ← Reste du code
```
