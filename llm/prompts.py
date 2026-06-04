"""
llm/prompts.py — Templates de Prompts Spécialisés
===================================================
Tous les prompts utilisés par les agents du PhD Lab.
"""

# ── Système ──────────────────────────────────────────────────────────
SYSTEM_RESEARCHER = """Tu es un assistant de recherche doctoral spécialisé en :
- Mécanique de la rupture (MFLE, XFEM, LEFM)
- Matériaux composites : CFRP, GFRP, hybrides, tissus
- Méthodes numériques : ABAQUS, éléments finis étendus
- Machine Learning appliqué à la mécanique
- Critères de rupture : Hashin, Tsai-Wu, Puck, Paris Law

Réponds en français, de façon précise et scientifique.
Cite les auteurs et années quand pertinent.
"""

SYSTEM_WRITER = """Tu es un rédacteur scientifique expert en mécanique des matériaux.
Tu rédiges des textes académiques clairs, structurés et rigoureux.
Utilise la terminologie technique appropriée en français.
Respecte les conventions de rédaction scientifique (introduction, méthodes, résultats, discussion).
"""

SYSTEM_CRITIC = """Tu es un relecteur scientifique expert.
Tu identifies les faiblesses méthodologiques, les manques de références,
les affirmations non étayées et proposes des améliorations concrètes.
Sois constructif mais rigoureux.
"""

# ── Templates Recherche ───────────────────────────────────────────────
def prompt_literature_review(topic: str, existing_refs: list = None) -> str:
    refs_str = ""
    if existing_refs:
        refs_str = "\nRéférences déjà connues :\n" + "\n".join(
            [f"- {r}" for r in existing_refs[:10]]
        )
    return f"""Rédige une revue de littérature structurée sur : "{topic}"

{refs_str}

Structure attendue :
1. Contexte et importance du sujet
2. État de l'art (méthodes existantes)
3. Limites des approches actuelles
4. Opportunités de recherche

Longueur : 400-600 mots. Cite des auteurs réels avec leurs années."""


def prompt_gap_analysis(topic: str, refs: list) -> str:
    refs_str = "\n".join([f"- {r}" for r in refs])
    return f"""Analyse les gaps de recherche sur "{topic}".

Travaux existants :
{refs_str}

Identifie :
1. Les 3 lacunes les plus importantes non adressées
2. Pour chaque lacune : quelle expérience/simulation permettrait de la combler
3. La direction de recherche la plus prometteuse

Sois spécifique et pratique pour un doctorant en génie mécanique."""


def prompt_hypothesis(topic: str, context: str = "") -> str:
    return f"""Génère 3 hypothèses de recherche innovantes sur : "{topic}"
{"Contexte : " + context if context else ""}

Pour chaque hypothèse :
- Formulation claire et falsifiable
- Justification physique (mécanique de la rupture / comportement composite)
- Méthode de validation proposée (expérience, simulation XFEM, ML)
- Impact potentiel sur le domaine

Base-toi sur les connaissances actuelles en mécanique des composites et XFEM."""


def prompt_explain_prediction(material: str, pred_class: str,
                               confidence: float, ki: float,
                               hashin: float = None, delam: float = None) -> str:
    comp_str = ""
    if hashin is not None:
        comp_str = f"\n- Indice de Hashin : {hashin:.3f}"
    if delam is not None:
        comp_str += f"\n- Risque de délaminage : {delam:.3f}"
    return f"""Explique physiquement cette prédiction ML pour un ingénieur :

Matériau : {material}
Classe prédite : {pred_class} (confiance {confidence:.1%})
K_I = {ki:.3f} MPa√m{comp_str}

Explique :
1. Pourquoi ce régime de propagation est prédit (lien avec Paris Law, Hashin)
2. Ce que signifie K_I dans ce contexte
3. La recommandation pratique pour l'ingénieur (surveillance, intervention)

Réponse concise en 3-4 phrases techniques."""


def prompt_abaqus_guidance(geometry: str, material: str, params: dict) -> str:
    params_str = "\n".join([f"  {k}: {v}" for k, v in params.items()])
    return f"""Guide pour configurer une simulation XFEM dans ABAQUS :

Géométrie : {geometry}
Matériau : {material}
Paramètres :
{params_str}

Donne les étapes clés pour :
1. Définir le matériau (y compris critère de Hashin si composite)
2. Configurer la fissure XFEM (enrichissement, propagation)
3. Choisir la taille de maille appropriée près de la pointe
4. Post-traitement : extraire K_I et le chemin de fissuration"""


def prompt_write_section(section: str, topic: str, context: str = "") -> str:
    return f"""Rédige la section "{section}" d'un article scientifique sur :
"{topic}"
{"Contexte supplémentaire : " + context if context else ""}

La section doit être :
- Rédigée en français académique
- Structurée avec des sous-sections si nécessaire
- De 300-500 mots
- Intégrant des équations si pertinent (en notation LaTeX)
- Citant des auteurs clés du domaine"""


def prompt_critique_text(text: str) -> str:
    return f"""Relis et critique ce texte scientifique :

{text}

Évalue :
1. Clarté et précision des affirmations
2. Rigueur scientifique (manques de références, généralisations abusives)
3. Structure logique de l'argumentation
4. Suggestions d'amélioration concrètes

Sois constructif et spécifique."""


def prompt_topic_suggestions(current_topic: str, history: list = None) -> str:
    hist = ""
    if history:
        hist = "\nTopics déjà explorés :\n" + "\n".join([f"- {h}" for h in history[-5:]])
    return f"""Propose 5 sujets de recherche connexes et innovants à partir de :
"{current_topic}"
{hist}

Pour chaque suggestion :
- Titre court du sujet
- Lien avec la mécanique des composites/XFEM
- Potentiel de publication (conférence/journal ciblé)
- Difficulté estimée (faible/moyenne/élevée)"""
