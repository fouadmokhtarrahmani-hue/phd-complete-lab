"""
app.py — PhD Complete Lab — Interface Streamlit Complète
=========================================================
Version 3.0 — Tous les agents, toutes les fonctionnalités,
matériaux libres, simulations entièrement configurables.

Lancement : streamlit run app.py
"""
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import warnings, sys, json, os
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))

st.set_page_config(
    page_title="PhD Complete Lab",
    page_icon="🔬", layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════════════
# CSS — CONTRASTE ÉLEVÉ, TEXTE TOUJOURS VISIBLE
# ══════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Variables couleurs ── */
:root {
  --navy:   #0F2444;
  --blue:   #1E5BA8;
  --blueV:  #2563EB;
  --green:  #16A34A;
  --yellow: #B45309;
  --red:    #B91C1C;
  --white:  #FFFFFF;
  --offW:   #F8FAFC;
  --text:   #0F172A;
  --textL:  #1E293B;
  --gray:   #475569;
  --grayL:  #94A3B8;
  --ice:    #DBEAFE;
  --border: #CBD5E1;
}

/* ── Base ── */
html, body, [class*="css"] {
  font-family: 'Segoe UI', system-ui, sans-serif;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: #0F2444 !important;
}
[data-testid="stSidebar"] * {
  color: #E2E8F0 !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] p {
  color: #E2E8F0 !important;
}

/* ── Header band ── */
.lab-header {
  background: linear-gradient(135deg, #0F2444 0%, #1E5BA8 100%);
  color: #FFFFFF !important;
  padding: 1.2rem 1.5rem;
  border-radius: 10px;
  margin-bottom: 1rem;
}
.lab-header h1 { color: #FFFFFF !important; margin: 0; font-size: 1.7rem; }
.lab-header p  { color: #BFDBFE !important; margin: 0.2rem 0 0 0; font-size: 0.95rem; }

/* ── Cartes KPI ── */
.kpi-card {
  background: #1E5BA8;
  color: #FFFFFF !important;
  border-radius: 10px;
  padding: 1rem;
  text-align: center;
  border: 1px solid #2563EB;
}
.kpi-card .val { font-size: 2rem; font-weight: 800; color: #FFFFFF !important; }
.kpi-card .lbl { font-size: 0.85rem; color: #BFDBFE !important; margin-top: 4px; }

/* ── Cartes résultat ── */
.card-ok {
  background: #F0FDF4;
  border: 2px solid #16A34A;
  border-radius: 10px;
  padding: 1rem;
  color: #14532D !important;
}
.card-ok h3, .card-ok p, .card-ok strong { color: #14532D !important; }

.card-warn {
  background: #FFFBEB;
  border: 2px solid #D97706;
  border-radius: 10px;
  padding: 1rem;
  color: #78350F !important;
}
.card-warn h3, .card-warn p, .card-warn strong { color: #78350F !important; }

.card-danger {
  background: #FEF2F2;
  border: 2px solid #DC2626;
  border-radius: 10px;
  padding: 1rem;
  color: #7F1D1D !important;
}
.card-danger h3, .card-danger p, .card-danger strong { color: #7F1D1D !important; }

.card-info {
  background: #EFF6FF;
  border: 2px solid #2563EB;
  border-radius: 10px;
  padding: 1rem;
  color: #1E3A5F !important;
}
.card-info h3, .card-info p, .card-info strong, .card-info li { color: #1E3A5F !important; }

.card-dark {
  background: #0F2444;
  border-radius: 10px;
  padding: 1rem;
  color: #FFFFFF !important;
}
.card-dark h3, .card-dark p, .card-dark strong { color: #FFFFFF !important; }
.card-dark li  { color: #BFDBFE !important; }

/* ── Section header ── */
.sec-header {
  background: #0F2444;
  color: #FFFFFF !important;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  margin: 0.8rem 0 0.5rem 0;
  font-weight: 700;
  font-size: 1rem;
}

/* ── Tabs ── */
[data-testid="stTabs"] [data-baseweb="tab"] {
  font-weight: 600;
  font-size: 0.9rem;
}

/* ── Tables ── */
.stDataFrame { font-size: 0.88rem; }

/* ── Texte standard toujours visible ── */
.stMarkdown p, .stMarkdown li, .stMarkdown h1,
.stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
  color: #0F172A;
}

/* ── Code ── */
code { background: #F1F5F9; color: #0F172A; padding: 0.1rem 0.3rem; border-radius: 4px; }

/* ── Input labels ── */
.stTextInput label, .stSelectbox label, .stSlider label,
.stNumberInput label, .stTextArea label, .stRadio label,
.stCheckbox label, .stMultiSelect label {
  color: #0F172A !important;
  font-weight: 600;
}

/* ── Expander ── */
[data-testid="stExpander"] summary { color: #0F172A !important; font-weight: 600; }

/* ── Metric ── */
[data-testid="stMetricValue"] { color: #0F172A !important; }
[data-testid="stMetricLabel"] { color: #475569 !important; }
[data-testid="stMetricDelta"] { font-size: 0.85rem; }

/* ── Success / Warning boxes ── */
.stSuccess { background: #F0FDF4 !important; color: #14532D !important; }
.stWarning { background: #FFFBEB !important; color: #78350F !important; }
.stError   { background: #FEF2F2 !important; color: #7F1D1D !important; }
.stInfo    { background: #EFF6FF !important; color: #1E3A5F !important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════
# IMPORTS DU LAB
# ══════════════════════════════════════════════════════════════════════
from config import (ALL_MATERIALS, METALLIC_MATERIALS, COMPOSITE_MATERIALS,
                    CLASS_NAMES, PARIS_PARAMS, FEATURES_ML, GEOMETRIES, LOAD_TYPES,
                    RF_PARAMS, GB_PARAMS, SVM_PARAMS, RANDOM_STATE, TEST_SIZE, N_SAMPLES)
from llm.ollama_client import OllamaClient
from agents.research_agent import ResearchAgent
from agents.writing_agent import WritingAgent
from agents.literature_agent import LiteratureAgent
from agents.discovery_agent import DiscoveryAgent
from agents.project_agent import ProjectAgent
from agents.simulation_agent import SimulationAgent
from agents.crack_prediction_agent import CrackPredictionAgent
from knowledge.vector_store import VectorStore
from analysis.gap_detector import GapDetector
from analysis.trend_analyzer import TrendAnalyzer

# ══════════════════════════════════════════════════════════════════════
# SESSION STATE — instanciation unique des agents
# ══════════════════════════════════════════════════════════════════════
@st.cache_resource
def init_lab():
    # Auto-détecter le modèle disponible
    selected_model = st.session_state.get(
    "selected_ollama_model",
    "llama3"
    )

    llm = OllamaClient(model=selected_model)
    if llm.server_is_up():
        installed = llm.list_models()
        preferred = ["llama3","llama3.1","llama3.2","llama2","mistral",
                     "phi3","gemma","qwen2","deepseek-r1"]
        for pref in preferred:
            if any(pref in m.lower() for m in installed):
                llm.model = next(m for m in installed if pref in m.lower())
                break
    vs   = VectorStore()
    agents = {
        "llm":        llm,
        "research":   ResearchAgent(llm=llm, vector_store=vs),
        "writing":    WritingAgent(llm=llm),
        "literature": LiteratureAgent(llm=llm),
        "discovery":  DiscoveryAgent(llm=llm),
        "project":    ProjectAgent(llm=llm),
        "simulation": SimulationAgent(llm=llm),
        "prediction": CrackPredictionAgent(),
        "vs":         vs,
        "gap":        GapDetector(llm=llm),
        "trend":      TrendAnalyzer(),
    }
    return agents

@st.cache_data(show_spinner="📊 Génération des données XFEM...")
def get_data():
    from ml.data_generator import generate_unified_dataset, generate_timeseries_dataset
    return generate_unified_dataset(), generate_timeseries_dataset()

@st.cache_resource(show_spinner="🤖 Entraînement des modèles ML...")
def get_models(_n):
    from ml.pipeline import _preprocess, _plot_eda, _plot_evaluation
    from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.svm import SVC
    from sklearn.metrics import accuracy_score
    df = get_data()[0]
    df_p, enc, scaler, feats = _preprocess(df.copy())
    X = df_p[feats].values; y = df_p["crack_path_class"].values
    Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=TEST_SIZE,random_state=RANDOM_STATE,stratify=y)
    skf = StratifiedKFold(n_splits=5,shuffle=True,random_state=RANDOM_STATE)
    models = {"Random Forest":RandomForestClassifier(**RF_PARAMS),
               "Gradient Boosting":GradientBoostingClassifier(**GB_PARAMS),
               "SVM (RBF)":SVC(**SVM_PARAMS)}
    trained = {}
    for nm,mdl in models.items():
        cv = cross_val_score(mdl,Xtr,ytr,cv=skf,scoring="accuracy",n_jobs=-1)
        mdl.fit(Xtr,ytr); yp=mdl.predict(Xte)
        trained[nm] = {"model":mdl,"cv_mean":cv.mean(),"cv_std":cv.std(),
                        "accuracy":accuracy_score(yte,yp),"y_pred":yp,"y_test":yte}
    _plot_eda(df); _plot_evaluation(trained, yte, feats)
    return trained, scaler, enc, feats, Xte, yte

lab     = init_lab()
df_main, df_ts = get_data()
trained, scaler, encoders, feat_cols, X_te, y_te = get_models(len(df_main))
best_name = max(trained, key=lambda k: trained[k]["accuracy"])

# LLM status — global vars used throughout all pages
_llm_status = lab["llm"].status()
llm_ok      = _llm_status["model_available"]
llm_server  = _llm_status["server_up"]

# ══════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🔬 PhD Complete Lab")
    st.markdown("**v3.0 — PADOC 2025–2026**")
    st.markdown("---")
    llm_status = lab["llm"].status()
	# ===========================
# Ollama Model Selector
# ===========================
if llm_status["server_up"]:

    models = lab["llm"].list_models()

    if models:

        current_model = lab["llm"].model

        if current_model not in models:
            current_model = models[0]

        selected_model = st.selectbox(
            "🤖 Modèle Ollama",
            models,
            index=models.index(current_model)
        )

        if selected_model != lab["llm"].model:

            lab["llm"].model = selected_model

            st.session_state["selected_ollama_model"] = selected_model

            st.success(f"Modèle actif : {selected_model}")
		
    if st.button("🔄 Reload LLM"):
       st.cache_resource.clear()
       st.rerun()	
			
    llm_ok     = llm_status["model_available"]
    llm_server = llm_status["server_up"]

    if llm_ok:
        st.markdown(f"**LLM :** 🟢 `{llm_status['model']}`")
    elif llm_server:
        st.markdown(f"**LLM :** 🟡 Serveur UP — modèle absent")
        with st.expander("⚠️ Modèle non installé"):
            st.markdown(lab["llm"].get_install_instructions())
    else:
        st.markdown("**LLM :** 🔴 Hors-ligne")
        with st.expander("💡 Activer Ollama"):
            st.code("ollama serve\nollama pull llama3", language="bash")

    st.markdown(f"**Meilleur modèle :** {best_name}")
    st.markdown(f"**Accuracy :** {trained[best_name]['accuracy']:.1%}")
    st.markdown(f"**Dataset :** {len(df_main):,} éch.")
    st.markdown(f"**KB :** {len(lab['vs'])} docs")
    st.markdown("---")
    st.markdown("**Navigation rapide :**")
    nav = st.radio("", ["🏠 Accueil","📊 EDA","🧱 Composites",
                        "🤖 Modèles ML","🔮 Prédiction",
                        "🔩 Simulation XFEM","📚 Bibliographie",
                        "✍️ Rédaction","🔍 Découverte",
                        "📁 Projets","🧠 Base de Connaissances",
                        "📋 Pipeline PADOC"], label_visibility="collapsed")

# ══════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="lab-header">
  <h1>🔬 PhD Complete Lab — Fissuration XFEM · Composites & Métaux · LLM</h1>
  <p>Prédiction de l'endommagement par propagation de fissure · Mécanique de la rupture · Machine Learning · Agents LLM</p>
</div>
""", unsafe_allow_html=True)

# KPIs
c1,c2,c3,c4,c5,c6,c7 = st.columns(7)
kpis = [
    (str(len(df_main)),"Échantillons"),
    (str((df_main.material_type!="metal").sum()),"Composites"),
    (str((df_main.material_type=="metal").sum()),"Métaux"),
    (str(len(feat_cols)),"Features ML"),
    (f"{trained[best_name]['accuracy']:.0%}","Accuracy"),
    (str(len(ALL_MATERIALS)),"Matériaux"),
    ("🟢 ON" if llm_ok else ("🟡 SRV" if llm_server else "🔴 OFF"),"LLM"),
]
for col,(val,lbl) in zip([c1,c2,c3,c4,c5,c6,c7],kpis):
    with col:
        st.markdown(f'<div class="kpi-card"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>',
                    unsafe_allow_html=True)

st.markdown("")

# ══════════════════════════════════════════════════════════════════════
# ROUTING PAR NAV
# ══════════════════════════════════════════════════════════════════════
page = nav

# ─────────────────────────────────────────────────────────────────────
if page == "🏠 Accueil":
# ─────────────────────────────────────────────────────────────────────
    cl, cr = st.columns(2)
    with cl:
        st.markdown('<div class="sec-header">🎯 Objectif du Laboratoire</div>', unsafe_allow_html=True)
        st.markdown("""
Ce laboratoire unifie :
- **Pipeline ML** (10 étapes PADOC) — surrogate XFEM/ABAQUS
- **6 matériaux composites** (CFRP, GFRP, hybrides, tissus)
- **4 matériaux métalliques** (acier, inox, aluminium, titane)
- **Agents intelligents** — Recherche, Rédaction, Simulation, Découverte
- **LLM Ollama** (llama3) pour génération et analyse
- **Base de connaissances** vectorielle (ChromaDB/JSON)
- **Simulation ABAQUS** — scripts CT, DCB, ENF, plaques

**Gain :** XFEM ~8h → ML **< 1ms** (×10⁷)
        """)
    with cr:
        st.markdown('<div class="sec-header">📐 Équations Fondamentales</div>', unsafe_allow_html=True)
        st.latex(r"K_I = \frac{F}{B\sqrt{W}} \cdot f\!\left(\frac{a}{W}\right)")
        st.latex(r"\frac{da}{dN} = C \cdot \Delta K^m")
        st.latex(r"F_f^t = \left(\frac{\sigma_{11}}{X_t}\right)^2+\left(\frac{\tau_{12}}{S_{12}}\right)^2 \quad\text{(Hashin)}")
        st.latex(r"F_1\sigma_1+F_2\sigma_2+F_{11}\sigma_1^2+F_{22}\sigma_2^2+F_{66}\tau_{12}^2\leq 1 \quad\text{(Tsai-Wu)}")

    st.markdown('<div class="sec-header">🗂️ Architecture</div>', unsafe_allow_html=True)
    st.code("""
phd_complete_lab/
├── app.py                    ← Interface Streamlit (ce fichier)
├── config.py                 ← Configuration & matériaux
├── run_pipeline.py           ← Lancement CLI
├── agents/                   ← 8 agents intelligents
│   ├── base_agent.py         ← Classe de base (logging, mémoire, LLM)
│   ├── crack_prediction_agent.py  ← ML prédiction fissuration ★
│   ├── research_agent.py     ← Bibliographie & littérature
│   ├── writing_agent.py      ← Rédaction scientifique
│   ├── literature_agent.py   ← ArXiv & gestion articles
│   ├── discovery_agent.py    ← Hypothèses & découverte
│   ├── project_agent.py      ← Gestion projets de recherche
│   └── simulation_agent.py   ← Scripts ABAQUS (CT/DCB/ENF/Plaque)
├── llm/                      ← Client Ollama + prompts spécialisés
├── knowledge/                ← Base vectorielle (ChromaDB + JSON)
├── ingestion/                ← PDF parser + ArXiv downloader
├── analysis/                 ← Gaps, tendances, topics, citations
├── ml/                       ← Pipeline ML 10 étapes PADOC
└── data/                     ← Datasets, PDFs, embeddings, projets
    """, language="")

# ─────────────────────────────────────────────────────────────────────
elif page == "📊 EDA":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("📊 Analyse Exploratoire des Données")
    c1,c2 = st.columns(2)
    with c1:
        st.markdown("**Statistiques descriptives**")
        st.dataframe(df_main[["E_GPa","K_IC_MPa_sqrt_m","a0_W_ratio",
                               "stress_MPa","K_I_MPa_sqrt_m","hashin_index"]].describe().round(3))
    with c2:
        st.markdown("**Distribution des classes**")
        for cls,name in enumerate(CLASS_NAMES):
            n = int((df_main.crack_path_class==cls).sum())
            st.progress(n/len(df_main), text=f"{['🟢','🟡','🔴'][cls]} {name}: {n} ({n/len(df_main):.1%})")
        st.markdown(f"**Taux amorçage :** {df_main['initiation'].mean():.1%}")
        mt = df_main["material_type"].value_counts()
        for mtype,cnt in mt.items():
            st.progress(cnt/len(df_main), text=f"  {mtype}: {cnt} ({cnt/len(df_main):.1%})")

    figs = Path("results/figures")
    for fname, cap in [("01_distributions.png","Distributions"),
                        ("02_correlation_heatmap.png","Corrélations"),
                        ("03_class_distribution.png","Classes"),
                        ("04_composite_analysis.png","Composites K_I vs Hashin")]:
        fp = figs/fname
        if fp.exists():
            st.markdown(f"**{cap}**")
            st.image(str(fp), use_container_width=True)

# ─────────────────────────────────────────────────────────────────────
elif page == "🧱 Composites":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🧱 Matériaux Composites")
    comp_df = pd.DataFrame([
        {"Matériau":k,"Type":v["type"],"E₁(GPa)":v["E1"]/1000,
         "E₂(GPa)":v["E2"]/1000,"Xt(MPa)":v["Xt"],"Xc(MPa)":v["Xc"],
         "Yt(MPa)":v["Yt"],"S₁₂(MPa)":v["S12"],
         "K_IC_I":v["K_IC_I"],"K_IC_II":v["K_IC_II"],"Vf":v["Vf"],
         "Note":v.get("description",""),
        } for k,v in COMPOSITE_MATERIALS.items()])
    st.dataframe(comp_df, use_container_width=True)

    c1,c2 = st.columns(2)
    with c1:
        st.markdown("**Comparaison E₁ — Rigidité longitudinale**")
        names = list(COMPOSITE_MATERIALS.keys())
        E1s   = [COMPOSITE_MATERIALS[n]["E1"]/1000 for n in names]
        fig,ax = plt.subplots(figsize=(6,3.5))
        colors = ["#2563EB"]*2+["#16A34A"]*2+["#D97706","#6D28D9"]
        ax.barh(names, E1s, color=colors, edgecolor="white")
        ax.set_xlabel("E₁ (GPa)"); ax.set_title("Module Longitudinal")
        for i,v in enumerate(E1s): ax.text(v+1, i, f"{v:.0f}", va="center", fontsize=9)
        plt.tight_layout(); st.pyplot(fig); plt.close()
    with c2:
        st.markdown("**Ténacité K_IC Mode I vs Mode II**")
        ki  = [COMPOSITE_MATERIALS[n]["K_IC_I"]  for n in names]
        kii = [COMPOSITE_MATERIALS[n]["K_IC_II"] for n in names]
        x = np.arange(len(names)); w=0.35
        fig,ax = plt.subplots(figsize=(6,3.5))
        ax.bar(x-w/2,ki,w,label="Mode I",color="#2563EB",alpha=0.85)
        ax.bar(x+w/2,kii,w,label="Mode II",color="#DC2626",alpha=0.85)
        ax.set_xticks(x); ax.set_xticklabels(names,rotation=35,ha="right",fontsize=8)
        ax.set_ylabel("MPa√m"); ax.legend(); ax.set_title("Ténacité à la Rupture")
        plt.tight_layout(); st.pyplot(fig); plt.close()

    st.markdown("**Critères de Rupture — Formules**")
    t1,t2 = st.tabs(["Hashin (1980)","Tsai-Wu (1971)"])
    with t1:
        st.latex(r"F_f^t = \left(\frac{\sigma_{11}}{X_t}\right)^2+\left(\frac{\tau_{12}}{S_{12}}\right)^2 \geq 1 \quad\text{(fibre traction)}")
        st.latex(r"F_m^t = \left(\frac{\sigma_{22}}{Y_t}\right)^2+\left(\frac{\tau_{12}}{S_{12}}\right)^2 \geq 1 \quad\text{(matrice traction)}")
    with t2:
        st.latex(r"F_1\sigma_1+F_2\sigma_2+F_{11}\sigma_1^2+F_{22}\sigma_2^2+F_{66}\tau_{12}^2+2F_{12}\sigma_1\sigma_2 \leq 1")

# ─────────────────────────────────────────────────────────────────────
elif page == "🤖 Modèles ML":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🤖 Comparaison des Modèles ML")
    c1,c2,c3 = st.columns(3)
    for col,(nm,res) in zip([c1,c2,c3],trained.items()):
        icon = "🏆" if nm==best_name else "📊"
        col.metric(f"{icon} {nm}", f"{res['accuracy']:.4f}", f"CV:{res['cv_mean']:.4f}±{res['cv_std']:.3f}")
    sel = st.selectbox("Analyser :", list(trained.keys()))
    res = trained[sel]
    ca,cb = st.columns(2)
    with ca:
        from sklearn.metrics import classification_report
        rpt = classification_report(res["y_test"],res["y_pred"],target_names=CLASS_NAMES,output_dict=True)
        st.dataframe(pd.DataFrame(rpt).T.round(3))
    with cb:
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(res["y_test"],res["y_pred"])
        fig,ax = plt.subplots(figsize=(5,4))
        sns.heatmap(cm,annot=True,fmt="d",cmap="Blues",ax=ax,
                    xticklabels=["Stable","Inter.","Instable"],
                    yticklabels=["Stable","Inter.","Instable"],
                    annot_kws={"color":"black","fontsize":11})
        ax.set_xlabel("Prédit",color="#0F172A"); ax.set_ylabel("Réel",color="#0F172A")
        ax.set_title(f"Matrice — {sel}",color="#0F172A")
        plt.tight_layout(); st.pyplot(fig); plt.close()
    for fn in ["06_feature_importance.png","07_model_comparison.png"]:
        fp = Path("results/figures")/fn
        if fp.exists(): st.image(str(fp), use_container_width=True)

# ─────────────────────────────────────────────────────────────────────
elif page == "🔮 Prédiction":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🔮 Prédiction Temps Réel — Nouvelle Structure")

    mat_type_sel = st.radio("Type de matériau :",
                             ["Métallique","Composite","Matériau Personnalisé"],
                             horizontal=True)

    if mat_type_sel == "Matériau Personnalisé":
        st.markdown('<div class="card-info">Entrez les propriétés de votre matériau :</div>',
                    unsafe_allow_html=True)
        c1,c2,c3 = st.columns(3)
        with c1:
            E_v   = st.number_input("E (GPa)",  10.0, 500.0, 210.0)
            nu_v  = st.number_input("ν",         0.01,  0.49, 0.30)
            Fy_v  = st.number_input("Fy (MPa)",  10.0, 2000.0, 355.0)
            KIC_v = st.number_input("K_IC (MPa√m)", 0.1, 200.0, 50.0)
        with c2:
            E1_v  = st.number_input("E₁ (GPa)", 1.0, 500.0, 140.0)
            E2_v  = st.number_input("E₂ (GPa)", 1.0, 100.0, 10.0)
            G12_v = st.number_input("G₁₂ (GPa)",0.5, 50.0, 5.0)
            nu12_v= st.number_input("ν₁₂",       0.01,0.49, 0.30)
        with c3:
            Xt_v  = st.number_input("Xt (MPa)",  10.0, 3000.0, 1500.0)
            Xc_v  = st.number_input("Xc (MPa)",  10.0, 2000.0, 1200.0)
            Yt_v  = st.number_input("Yt (MPa)",   5.0,  500.0,  50.0)
            S12_v = st.number_input("S₁₂ (MPa)", 5.0,  300.0,  70.0)
            KIC1_v= st.number_input("K_IC Mode I", 0.05, 10.0, 0.5)
            KIC2_v= st.number_input("K_IC Mode II",0.05, 10.0, 1.2)
        mat_sel = "custom"
    elif mat_type_sel == "Métallique":
        mat_sel = st.selectbox("Matériau", list(METALLIC_MATERIALS.keys()))
        mat_def = METALLIC_MATERIALS[mat_sel]
        c1,c2,c3 = st.columns(3)
        with c1:
            E_v  = st.slider("E (GPa)",   50.0,250.0, float(mat_def["E"]/1000))
            nu_v = st.slider("ν",          0.1, 0.49, float(mat_def["nu"]))
            Fy_v = st.slider("Fy (MPa)", 100.0,1200.0,float(mat_def["Fy"]))
            KIC_v= st.slider("K_IC",      5.0, 150.0, float(mat_def["K_IC"]))
        with c2:
            W_v  = st.slider("W (mm)",   20.0,300.0,100.0)
            B_v  = st.slider("B (mm)",    3.0, 80.0, 25.0)
            aW_v = st.slider("a₀/W",      0.1,  0.8,  0.35)
            th_v = st.slider("θ (°)",    -45.0,45.0,  0.0)
        with c3:
            F_v  = st.slider("F (kN)",    0.1, 200.0, 30.0)
            R_v  = st.slider("R",         -1.0,  0.9,  0.1)
            geom_v=st.selectbox("Géométrie", GEOMETRIES)
            lt_v  =st.selectbox("Chargement", LOAD_TYPES)
        E1_v=E_v; E2_v=E_v; G12_v=E_v/(2*(1+nu_v)); nu12_v=nu_v
        Xt_v=Fy_v*1.5; Xc_v=Fy_v*1.2; Yt_v=Fy_v*0.3; S12_v=Fy_v*0.4
        KIC1_v=KIC_v; KIC2_v=KIC_v*1.5
        W_v2=W_v; B_v2=B_v; aW_v2=aW_v; th_v2=th_v; F_v2=F_v; R_v2=R_v
    else:  # Composite
        mat_sel = st.selectbox("Composite", list(COMPOSITE_MATERIALS.keys()))
        mat_def = COMPOSITE_MATERIALS[mat_sel]
        st.info(f"ℹ️ {mat_def.get('description','')} — Modifiez les valeurs ci-dessous")
        c1,c2,c3 = st.columns(3)
        with c1:
            E1_v  = st.slider("E₁ (GPa)",  20.0,250.0, float(mat_def["E1"]/1000))
            E2_v  = st.slider("E₂ (GPa)",   2.0, 80.0, float(mat_def["E2"]/1000))
            G12_v = st.slider("G₁₂ (GPa)", 1.0, 20.0, float(mat_def["G12"]/1000))
            nu12_v= st.slider("ν₁₂",        0.01,0.49, float(mat_def["nu12"]))
            Vf_v  = st.slider("Vf",          0.3, 0.8,  float(mat_def["Vf"]))
        with c2:
            Xt_v  = st.slider("Xt (MPa)",  100.0,2500.0, float(mat_def["Xt"]))
            Xc_v  = st.slider("Xc (MPa)",  100.0,2000.0, float(mat_def["Xc"]))
            Yt_v  = st.slider("Yt (MPa)",    5.0, 300.0, float(mat_def["Yt"]))
            Yc_v  = st.slider("Yc (MPa)",   20.0, 600.0, float(mat_def["Yc"]))
            S12_v = st.slider("S₁₂ (MPa)",  5.0, 200.0, float(mat_def["S12"]))
            n_pl_v= st.select_slider("Nb plis",[1,2,4,6,8,10,12,16,20,24,32],value=8)
        with c3:
            KIC1_v= st.slider("K_IC Mode I",  0.05, 3.0, float(mat_def["K_IC_I"]))
            KIC2_v= st.slider("K_IC Mode II", 0.05, 5.0, float(mat_def["K_IC_II"]))
            W_v2  = st.slider("W (mm)", 10.0,200.0,80.0)
            B_v2  = float(n_pl_v)*0.15
            st.markdown(f"**B = {B_v2:.2f} mm** ({n_pl_v} plis × 0.15mm)")
            aW_v2 = st.slider("a₀/W", 0.1,0.8,0.35)
            th_v2 = st.select_slider("θ pli (°)",[-90,-60,-45,-30,0,30,45,60,90],value=0)
            F_v2  = st.slider("F (kN)", 0.05,50.0,5.0)
            R_v2  = st.slider("R",      -0.5, 0.9,0.1)
            geom_v= st.selectbox("Géométrie", GEOMETRIES)
            lt_v  = st.selectbox("Chargement", LOAD_TYPES)
        E_v=E1_v; nu_v=nu12_v; Fy_v=Xt_v*0.7; KIC_v=KIC1_v

    if mat_type_sel == "Métallique":
        W_v2=W_v; B_v2=B_v; aW_v2=aW_v; th_v2=th_v; F_v2=F_v; R_v2=R_v
        geom_v_= geom_v; lt_v_=lt_v
    elif mat_type_sel == "Composite":
        geom_v_=geom_v; lt_v_=lt_v
    else:
        c1,c2 = st.columns(2)
        with c1:
            W_v2  = st.slider("W (mm)",20.0,300.0,100.0)
            B_v2  = st.slider("B (mm)", 3.0, 80.0, 25.0)
            aW_v2 = st.slider("a₀/W",  0.1,  0.8,  0.35)
        with c2:
            th_v2 = st.slider("θ (°)", -90.0,90.0,0.0)
            F_v2  = st.slider("F (kN)",0.05,200.0,10.0)
            R_v2  = st.slider("R",    -1.0,  0.9, 0.1)
            geom_v_= st.selectbox("Géométrie", GEOMETRIES)
            lt_v_  = st.selectbox("Chargement", LOAD_TYPES)
        Vf_v=1.0; n_pl_v=1
        geom_v=geom_v_; lt_v=lt_v_

    if st.button("🚀 Prédire", type="primary", use_container_width=True):
        from ml.data_generator import K_I_calc
        from config import COMPOSITE_MATERIALS as CM
        is_c = mat_sel in CM
        B_use = float(B_v2) if not (mat_type_sel=="Métallique") else float(B_v)
        W_use = float(W_v2)
        F_use = float(F_v2)
        aW_use= float(aW_v2)
        th_use= float(th_v2)
        R_use = float(R_v2)

        KI  = K_I_calc(F_use, max(B_use,0.1), W_use, aW_use, geom_v) * (0.01 if is_c else 1.0)
        KI  = float(np.clip(KI, 0.001, 1000))
        dK  = KI*(1-R_use) if R_use<1 else KI
        G_v = KI**2/(E1_v*1000 if E1_v else 1)
        stress_v = (F_use*1000)/max(B_use*W_use, 1)

        th_r = np.radians(th_use)
        s11  = stress_v*np.cos(th_r)**2
        s22  = stress_v*np.sin(th_r)**2
        t12  = stress_v*np.sin(th_r)*np.cos(th_r)
        Xt_use=float(Xt_v); Xc_use=float(Xc_v); Yt_use=float(Yt_v)
        Yc_use=float(Yc_v) if hasattr(Yc_v,'__float__') else Xt_v*0.5
        S12_use=float(S12_v)
        from ml.data_generator import hashin_idx, tsai_wu_idx
        hi   = hashin_idx(s11,s22,t12,Xt_use,Xc_use,Yt_use,Yc_use,S12_use) if is_c else 0.0
        twi  = tsai_wu_idx(s11,s22,t12,Xt_use,Xc_use,Yt_use,Yc_use,S12_use) if is_c else 0.0
        KII  = KI*abs(np.tan(th_r)) if th_use!=0 else 0.0
        delam= float(np.clip(KII/KIC2_v, 0, 2)) if KIC2_v>0 else 0.0

        mat_type_str = (CM[mat_sel]["type"] if mat_sel in CM else
                        "metal" if mat_type_sel=="Métallique" else "CFRP")
        p_enc = PARIS_PARAMS.get(mat_type_str, PARIS_PARAMS["metal"])
        da_dN = p_enc["C"]*max(dK,0)**p_enc["m"]
        Kr    = KI/KIC1_v if KIC1_v>0 else 0

        le_mt  = encoders.get("material_type")
        le_m   = encoders.get("material")
        le_g   = encoders.get("geometry")
        le_lt  = encoders.get("load_type")

        def safe_enc(le, val, default=0):
            try: return int(le.transform([str(val)])[0])
            except: return default

        mt_enc = safe_enc(le_mt, mat_type_str if mat_sel!="custom" else "metal")
        m_enc  = safe_enc(le_m,  mat_sel if mat_sel in ALL_MATERIALS else list(METALLIC_MATERIALS.keys())[0])
        g_enc  = safe_enc(le_g,  geom_v)
        lt_enc = safe_enc(le_lt, lt_v)

        x_input = np.array([[
            float(E_v), float(nu_v), float(Fy_v), float(KIC1_v),
            float(E1_v), float(E2_v), float(G12_v), float(nu12_v),
            float(Xt_v), float(Xc_v), float(Yt_v),
            float(Yc_v) if mat_type_sel!="Métallique" else float(Fy_v)*0.5,
            float(S12_v),
            float(getattr(st.session_state, "Vf_v", 1.0)) if hasattr(st.session_state, "Vf_v") else (float(Vf_v) if 'Vf_v' in dir() else 1.0),
            float(n_pl_v) if 'n_pl_v' in dir() else 1.0,
            0.125,
            float(KIC1_v), float(KIC2_v),
            float(W_use), float(B_use), float(aW_use), float(th_use),
            float(stress_v), float(R_use),
            float(KI), float(dK), float(G_v), 0.0,
            float(hi), float(twi), float(delam),
            mt_enc, m_enc, g_enc, lt_enc,
        ]])
        x_scaled = scaler.transform(x_input)
        best_mdl = trained[best_name]["model"]
        pred_cls = int(best_mdl.predict(x_scaled)[0])
        prob     = best_mdl.predict_proba(x_scaled)[0].tolist()

        css_map  = ["card-ok","card-warn","card-danger"]
        icon_map = ["✅","⚠️","🚨"]
        act_map  = ["Surveillance périodique","Inspection renforcée requise","⚠️ INTERVENTION IMMÉDIATE"]
        css_c    = css_map[pred_cls]
        st.markdown(f"""<div class="{css_c}">
        <h3>{icon_map[pred_cls]} {CLASS_NAMES[pred_cls]}</h3>
        <p><strong>Action :</strong> {act_map[pred_cls]}</p>
        <p><strong>Confiance :</strong> {max(prob):.1%} | <strong>Modèle :</strong> {best_name}</p>
        </div>""", unsafe_allow_html=True)

        ca,cb,cc,cd = st.columns(4)
        ca.metric("K_I (MPa√m)",  f"{KI:.3f}")
        cb.metric("K_I/K_IC",     f"{Kr:.1%}")
        cc.metric("da/dN",        f"{da_dN:.2e}")
        cd.metric("Criticité",    "🔴 CRITIQUE" if Kr>0.8 else "🟡 ATTN" if Kr>0.5 else "🟢 OK")
        if is_c:
            ce,cf,cg = st.columns(3)
            ce.metric("Hashin",     f"{hi:.3f}")
            cf.metric("Tsai-Wu",    f"{twi:.3f}")
            cg.metric("Délaminage", f"{delam:.3f}")

        fig,ax = plt.subplots(figsize=(7,3))
        colors_p=["#16A34A","#D97706","#DC2626"]
        bars=ax.bar(CLASS_NAMES,prob,color=colors_p,edgecolor="white",width=0.55)
        for b,p_v in zip(bars,prob):
            ax.text(b.get_x()+b.get_width()/2,b.get_height()+0.01,
                    f"{p_v:.1%}",ha="center",fontsize=10,fontweight="bold",color="#0F172A")
        ax.set_ylim(0,1.15); ax.set_ylabel("Probabilité")
        ax.tick_params(colors="#0F172A"); ax.set_facecolor("white")
        ax.set_title(f"Probabilités — {best_name}",color="#0F172A",fontweight="bold")
        plt.tight_layout(); st.pyplot(fig); plt.close()

        if llm_ok:
            with st.expander("🧠 Explication LLM"):
                expl = lab["llm"].explain_crack(
                    mat_sel, {"label":CLASS_NAMES[pred_cls],"confidence":max(prob),
                               "K_I":round(KI,3),"hashin":round(hi,3)})
                st.markdown(expl)

# ─────────────────────────────────────────────────────────────────────
elif page == "🔩 Simulation XFEM":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🔩 Générateur de Scripts ABAQUS/XFEM")
    sim_agent = lab["simulation"]

    sim_type = st.radio("Type de simulation :",
                         ["CT Specimen (XFEM)","DCB — Mode I (Délaminage)",
                          "ENF — Mode II (Délaminage)","Plaque Composite"],
                         horizontal=True)

    # ── Matériau libre ────────────────────────────────────────────────
    st.markdown('<div class="sec-header">🔩 Matériau</div>', unsafe_allow_html=True)
    mat_mode = st.radio("Sélection matériau :",
                         ["Bibliothèque","Personnalisé"], horizontal=True)
    c1,c2 = st.columns(2)
    with c1:
        if mat_mode == "Bibliothèque":
            mat_sel_sim = st.selectbox("Matériau", list(ALL_MATERIALS.keys()))
        else:
            mat_sel_sim = st.text_input("Nom du matériau", "Mon_Materiau")
    params_sim = {"material_name": mat_sel_sim}

    if sim_type == "CT Specimen (XFEM)":
        all_p = sim_agent.get_all_params_CT()
        tabs_names = list(all_p.keys())
        tabs_sim = st.tabs(tabs_names)

        for tab, (cat, fields) in zip(tabs_sim, all_p.items()):
            with tab:
                cols = st.columns(2)
                for idx, (key, desc) in enumerate(fields.items()):
                    col = cols[idx % 2]
                    defaults_ct = sim_agent._defaults_CT()
                    default_val = defaults_ct.get(key, "")
                    with col:
                        if isinstance(default_val, bool):
                            params_sim[key] = st.checkbox(desc, value=default_val, key=f"ct_{key}")
                        elif isinstance(default_val, int):
                            params_sim[key] = st.number_input(desc, value=default_val, step=1, key=f"ct_{key}")
                        elif isinstance(default_val, float):
                            params_sim[key] = st.number_input(desc, value=float(default_val), format="%.4f", key=f"ct_{key}")
                        elif isinstance(default_val, str):
                            params_sim[key] = st.text_input(desc, value=default_val, key=f"ct_{key}")
                        else:
                            params_sim[key] = st.text_input(desc, value=str(default_val), key=f"ct_{key}")

        if mat_mode == "Personnalisé":
            with st.expander("⚙️ Propriétés matériau personnalisé"):
                c1,c2,c3 = st.columns(3)
                is_comp_sim = st.checkbox("Matériau composite ?", value=False)
                if is_comp_sim:
                    with c1:
                        params_sim["E1_GPa"] = st.number_input("E₁ (GPa)", 1.0, 500.0, 140.0, key="pe1")
                        params_sim["E2_GPa"] = st.number_input("E₂ (GPa)", 1.0, 100.0, 10.0,  key="pe2")
                        params_sim["G12_GPa"]= st.number_input("G₁₂(GPa)", 0.5, 50.0,  5.0,   key="pg12")
                        params_sim["nu12"]   = st.number_input("ν₁₂",       0.01,0.49,  0.30,  key="pnu12")
                    with c2:
                        params_sim["Xt_MPa"] = st.number_input("Xt (MPa)", 50.0,3000.0,1500.0,key="pxt")
                        params_sim["Xc_MPa"] = st.number_input("Xc (MPa)", 50.0,2000.0,1200.0,key="pxc")
                        params_sim["Yt_MPa"] = st.number_input("Yt (MPa)",  5.0, 500.0,  50.0, key="pyt")
                        params_sim["Yc_MPa"] = st.number_input("Yc (MPa)", 20.0, 600.0, 200.0, key="pyc")
                        params_sim["S12_MPa"]= st.number_input("S₁₂(MPa)",  5.0, 200.0,  70.0, key="ps12")
                    with c3:
                        params_sim["GIc_kJ_m2"] = st.number_input("G_Ic (kJ/m²)", 0.01,5.0,0.25,key="pgic")
                        params_sim["GIIc_kJ_m2"]= st.number_input("G_IIc(kJ/m²)",0.01,8.0,0.60,key="pgiic")
                else:
                    with c1:
                        params_sim["E_GPa"]  = st.number_input("E (GPa)",   10.0,500.0,210.0,key="pe")
                        params_sim["nu"]     = st.number_input("ν",          0.01,0.49, 0.30, key="pnu")
                        params_sim["Fy_MPa"] = st.number_input("Fy (MPa)", 50.0,2000.0,355.0,key="pfy")
                    with c2:
                        params_sim["Fu_MPa"]     = st.number_input("Fu (MPa)",  100.0,2500.0,450.0,key="pfu")
                        params_sim["GIc_kJ_m2"]  = st.number_input("G_Ic (kJ/m²)",0.1,50.0,12.0,key="pgicm")

        if st.button("📄 Générer Script CT XFEM", type="primary"):
            script = sim_agent.generate_CT_script(params_sim)
            st.code(script, language="python")
            st.download_button("⬇️ Télécharger .py", script,
                               f"CT_{mat_sel_sim}_XFEM.py","text/plain")

    elif sim_type == "DCB — Mode I (Délaminage)":
        defaults_dcb = sim_agent._defaults_DCB()
        st.markdown('<div class="sec-header">📐 Paramètres DCB</div>', unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        with c1:
            params_sim["a0_mm"]   = st.number_input("a₀ (mm) — fissure initiale", 10.0,200.0,float(defaults_dcb["a0_mm"]))
            params_sim["L_mm"]    = st.number_input("L (mm) — longueur totale",    50.0,500.0,float(defaults_dcb["L_mm"]))
            params_sim["B_mm"]    = st.number_input("B (mm) — largeur",             5.0,100.0,float(defaults_dcb["B_mm"]))
            params_sim["h_mm"]    = st.number_input("h (mm) — épaisseur bras",      1.0, 20.0,float(defaults_dcb["h_mm"]))
        with c2:
            params_sim["GIc_kJ_m2"]  = st.number_input("G_Ic (kJ/m²)",  0.01, 5.0, float(defaults_dcb["GIc_kJ_m2"]),  format="%.4f")
            params_sim["GIIc_kJ_m2"] = st.number_input("G_IIc (kJ/m²)", 0.01, 8.0, float(defaults_dcb["GIIc_kJ_m2"]), format="%.4f")
            params_sim["sigma_max_MPa"] = st.number_input("σ_max (MPa)", 1.0,500.0,float(defaults_dcb["sigma_max_MPa"]))
            params_sim["tau_max_MPa"]   = st.number_input("τ_max (MPa)", 1.0,500.0,float(defaults_dcb["tau_max_MPa"]))
        with c3:
            params_sim["K_nn"]       = st.number_input("K_nn (N/mm³)", 1e3,1e8,float(defaults_dcb["K_nn"]), format="%.1e")
            params_sim["K_ss"]       = st.number_input("K_ss (N/mm³)", 1e3,1e8,float(defaults_dcb["K_ss"]), format="%.1e")
            params_sim["BK_eta"]     = st.number_input("Exposant B-K (η)", 0.5,5.0,float(defaults_dcb["BK_eta"]))
            params_sim["delta_max_mm"]= st.number_input("δ_max (mm)",   1.0,100.0,float(defaults_dcb["delta_max_mm"]))
        with c4:
            params_sim["n_plies"]    = st.number_input("Nb plis",       2,64,int(defaults_dcb["n_plies"]), step=2)
            params_sim["n_steps"]    = st.number_input("Incréments",   50,1000,int(defaults_dcb["n_steps"]))
            params_sim["mesh_arm_mm"]     = st.number_input("Maillage bras (mm)",       0.1,10.0,float(defaults_dcb["mesh_arm_mm"]),     format="%.3f")
            params_sim["mesh_crack_mm"]   = st.number_input("Maillage zone fissure(mm)",0.01,5.0,float(defaults_dcb["mesh_crack_mm"]),   format="%.4f")
            params_sim["cohesive_thickness"]=st.number_input("Épaisseur cohésive (mm)",0.001,1.0,float(defaults_dcb["cohesive_thickness"]),format="%.4f")

        if mat_mode == "Personnalisé":
            with st.expander("⚙️ Propriétés composite personnalisé"):
                c1,c2 = st.columns(2)
                with c1:
                    params_sim["E1_GPa"] = st.number_input("E₁ (GPa)",1.0,500.0,140.0,key="de1")
                    params_sim["E2_GPa"] = st.number_input("E₂ (GPa)",1.0,100.0,10.0, key="de2")
                    params_sim["G12_GPa"]= st.number_input("G₁₂(GPa)",0.5,50.0, 5.0,  key="dg12")
                with c2:
                    params_sim["nu12"]   = st.number_input("ν₁₂",0.01,0.49,0.30,key="dn12")

        if st.button("📄 Générer Script DCB Mode I", type="primary"):
            script = sim_agent.generate_DCB_script(params_sim)
            st.code(script, language="python")
            st.download_button("⬇️ Télécharger .py", script,
                               f"DCB_{mat_sel_sim}_ModeI.py","text/plain")

    elif sim_type == "ENF — Mode II (Délaminage)":
        defaults_enf = sim_agent._defaults_ENF()
        c1,c2,c3 = st.columns(3)
        with c1:
            params_sim["a0_mm"] = st.number_input("a₀ (mm)",  5.0,200.0,float(defaults_enf["a0_mm"]))
            params_sim["L_mm"]  = st.number_input("L (mm)",   20.0,300.0,float(defaults_enf["L_mm"]))
        with c2:
            params_sim["B_mm"]  = st.number_input("B (mm)",   5.0,100.0,float(defaults_enf["B_mm"]))
            params_sim["h_mm"]  = st.number_input("h (mm)",   1.0, 20.0,float(defaults_enf["h_mm"]))
        with c3:
            params_sim["F_max_N"]    = st.number_input("F_max (N)",   10.0,50000.0,float(defaults_enf["F_max_N"]))
            params_sim["GIIc_kJ_m2"] = st.number_input("G_IIc (kJ/m²)",0.01,8.0,  float(defaults_enf["GIIc_kJ_m2"]),format="%.4f")

        if st.button("📄 Générer Script ENF Mode II", type="primary"):
            script = sim_agent.generate_ENF_script(params_sim)
            st.code(script, language="python")
            st.download_button("⬇️ Télécharger .py", script,
                               f"ENF_{mat_sel_sim}_ModeII.py","text/plain")

    else:  # Plaque
        defaults_pl = sim_agent._defaults_plate()
        c1,c2,c3 = st.columns(3)
        with c1:
            params_sim["Lx_mm"]  = st.number_input("Lx (mm)", 50.0,1000.0,float(defaults_pl["Lx_mm"]))
            params_sim["Ly_mm"]  = st.number_input("Ly (mm)", 50.0,1000.0,float(defaults_pl["Ly_mm"]))
        with c2:
            params_sim["n_plies"]= st.number_input("Nb plis",  1,64,int(defaults_pl["n_plies"]),step=2)
            params_sim["t_ply_mm"]= st.number_input("t pli (mm)",0.05,2.0,float(defaults_pl["t_ply_mm"]),format="%.3f")
            params_sim["layup"]  = st.text_input("Empilement", defaults_pl["layup"])
        with c3:
            params_sim["load_type"]  = st.selectbox("Type chargement",["uniform_pressure","concentrated_force","thermal","impact"])
            params_sim["load_value"] = st.number_input("Valeur chargement (MPa ou N)", 0.01,10000.0,1.0)
            params_sim["boundary_conditions"] = st.selectbox("CL",["SSSS","CCCC","SCSC","CFFF","CCSS"])

        if st.button("📄 Générer Script Plaque", type="primary"):
            script = sim_agent.generate_plate_script(params_sim)
            st.code(script, language="python")
            st.download_button("⬇️ Télécharger .py", script,
                               f"Plate_{mat_sel_sim}.py","text/plain")

# ─────────────────────────────────────────────────────────────────────
elif page == "📚 Bibliographie":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("📚 Agent de Recherche Bibliographique")
    ra = lab["research"]
    la = lab["literature"]

    t1,t2,t3,t4 = st.tabs(["🔍 Recherche","📰 ArXiv","📖 Revue","📊 Statistiques"])
    with t1:
        q = st.text_input("Rechercher :", "CFRP crack XFEM machine learning")
        if st.button("🔍 Rechercher dans la base"):
            results_b = ra.search(q, max_results=10)
            for i,r in enumerate(results_b,1):
                with st.expander(f"[{i}] {r['title']} — {r['authors']} ({r['year']})"):
                    st.markdown(f"**Journal :** {r['journal']}")
                    st.markdown(f"**DOI :** `{r.get('doi','N/A')}`")
                    st.markdown(f"**Tags :** {', '.join(r.get('tags',[]))}")
        if st.button("📋 BibTeX"):
            bib = ra.export_bibtex()
            st.download_button("⬇️ references.bib", bib, "references.bib","text/plain")
            st.code(bib[:2000], language="text")
    with t2:
        q2 = st.text_input("Recherche ArXiv :", "XFEM deep learning composite delamination")
        n_res = st.slider("Nb résultats", 3,20,8)
        if st.button("🔍 Rechercher ArXiv"):
            papers = la.search_arxiv(q2, n_res)
            for p in papers:
                with st.expander(f"{p['title']} ({p['published'][:4]})"):
                    st.markdown(f"**Auteurs :** {', '.join(p.get('authors',[]))}")
                    st.markdown(f"**Résumé :** {p.get('abstract','N/A')[:400]}...")
                    if p.get("url","") != "N/A":
                        st.markdown(f"[🔗 ArXiv]({p['url']}) | [📄 PDF]({p.get('pdf','')})")
    with t3:
        topic_rev = st.text_input("Topic pour la revue :", "fracture mechanics CFRP ML")
        if st.button("📖 Générer Revue de Littérature"):
            review = ra.literature_review(topic_rev)
            st.markdown(review)
            st.download_button("⬇️ Télécharger", review, "literature_review.md","text/plain")
        if st.button("🔍 Analyser les Gaps"):
            gaps = ra.analyze_gap(topic_rev)
            st.markdown("**Lacunes identifiées :**")
            for g in gaps.get("gaps",[]): st.markdown(f"- ❌ {g}")
            st.markdown("**Directions proposées :**")
            for d in gaps.get("directions",[]): st.markdown(f"- ✅ {d}")
            if gaps.get("llm_analysis"):
                with st.expander("🧠 Analyse LLM"):
                    st.markdown(gaps["llm_analysis"])
    with t4:
        stats = ra.stats()
        st.markdown(f"**Total références :** {stats['total']}")
        st.dataframe(pd.DataFrame(list(stats.get("top_tags",{}).items()),
                                   columns=["Tag","Occurrences"]).sort_values("Occurrences",ascending=False))

# ─────────────────────────────────────────────────────────────────────
elif page == "✍️ Rédaction":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("✍️ Agent de Rédaction Scientifique")
    wa = lab["writing"]

    t1,t2,t3,t4 = st.tabs(["📝 Sections","📄 Résumé","🔍 Critique","📚 Mes Documents"])
    with t1:
        topic_w = st.text_input("Sujet de l'article :", "Prédiction ML de la fissuration CFRP par XFEM")
        sec_sel = st.selectbox("Section à rédiger :", list(wa.get_section_templates().keys()))
        ctx_w   = st.text_area("Contexte supplémentaire :", height=80)
        if st.button("✍️ Rédiger la Section", type="primary"):
            if "current_doc" not in st.session_state:
                st.session_state.current_doc = wa.create_document(topic_w)
            content = wa.write_section(st.session_state.current_doc, sec_sel, topic_w, ctx_w)
            st.markdown(content)
            st.download_button("⬇️ Télécharger", content, f"{sec_sel}.md","text/plain")
    with t2:
        st.markdown("**Générer un résumé structuré**")
        abs_topic   = st.text_input("Sujet :", "Surrogate ML pour XFEM composites")
        abs_methods = st.text_area("Méthodes :", "Random Forest, Gradient Boosting, SVM, données XFEM synthétiques", height=60)
        abs_results = st.text_area("Résultats :", "95% accuracy, features Hashin et K_I dominantes", height=60)
        abs_kws     = st.text_input("Mots-clés :", "XFEM, CFRP, machine learning, fracture, Hashin").split(",")
        if st.button("📝 Générer Résumé"):
            abstract = wa.write_abstract(abs_topic, abs_methods, abs_results, abs_kws)
            st.markdown(abstract)
            st.download_button("⬇️ Télécharger", abstract,"abstract.md","text/plain")
    with t3:
        text_to_critique = st.text_area("Texte à critiquer :", height=200)
        if st.button("🔍 Critiquer le Texte") and text_to_critique:
            critique = wa.critique_text(text_to_critique)
            st.markdown(critique)
    with t4:
        docs = wa.list_documents()
        if not docs:
            st.info("Aucun document créé. Rédigez des sections dans l'onglet précédent.")
        for doc in docs:
            with st.expander(f"📄 {doc['title']} [{doc['id']}]"):
                st.markdown(f"Sections : {', '.join(doc['sections']) or 'aucune'}")
                if st.button(f"Exporter Markdown", key=f"exp_{doc['id']}"):
                    st.markdown(wa.export_document(doc["id"]))
        outline_topic = st.text_input("Topic pour plan d'article :")
        if st.button("📋 Générer Plan Complet") and outline_topic:
            outline = wa.full_article_outline(outline_topic)
            st.json(outline)

# ─────────────────────────────────────────────────────────────────────
elif page == "🔍 Découverte":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🔍 Agent de Découverte Scientifique")
    da = lab["discovery"]
    tr = lab["trend"]

    t1,t2,t3 = st.tabs(["💡 Hypothèses","🗺️ Paysage","📈 Tendances"])
    with t1:
        topic_h = st.text_input("Sujet pour hypothèses :", "délaminage CFRP fatigue ML")
        ctx_h   = st.text_area("Contexte :", height=80)
        if st.button("💡 Générer Hypothèses", type="primary"):
            hyps = da.generate_hypotheses(topic_h, ctx_h)
            for h in hyps:
                st.markdown('<div class="card-info">' + h["text"].replace("\n","<br>") + '</div>',
                            unsafe_allow_html=True)
        if st.button("🔗 Suggérer Topics Connexes"):
            sugg = da.suggest_topics(topic_h)
            for s in sugg:
                if isinstance(s, dict) and "suggestions_text" in s:
                    st.markdown(s["suggestions_text"])
                elif isinstance(s, dict):
                    st.markdown(f"**{s.get('rank','•')}.** {s.get('topic','')}")
    with t2:
        domain_m = st.text_input("Domaine :", "ML fracture mechanics composites XFEM")
        if st.button("🗺️ Cartographier le Domaine"):
            landscape = da.map_research_landscape(domain_m)
            c1,c2,c3 = st.columns(3)
            with c1:
                st.markdown("**✅ Domaines matures**")
                for a in landscape["mature_areas"]: st.markdown(f"- {a}")
            with c2:
                st.markdown("**🚀 Domaines émergents**")
                for a in landscape["emerging_areas"]: st.markdown(f"- {a}")
            with c3:
                st.markdown("**❌ Gaps non explorés**")
                for a in landscape["unexplored_gaps"]: st.markdown(f"- {a}")
            if landscape.get("llm_analysis"):
                with st.expander("🧠 Analyse LLM"):
                    st.markdown(landscape["llm_analysis"])
    with t3:
        st.markdown("**Tendances 2024–2025 en ML / Mécanique des matériaux**")
        trends = tr.get_trends()
        for t_item in trends:
            score = t_item["score"]
            color = "#16A34A" if score>=8.0 else "#D97706" if score>=7.0 else "#2563EB"
            st.markdown(f"""<div style="display:flex;align-items:center;margin:4px 0;">
            <span style="background:{color};color:white;padding:2px 8px;border-radius:12px;
            font-size:0.85rem;margin-right:8px;font-weight:700;">{score}</span>
            <span style="color:#0F172A;">{t_item['topic']} <em style="color:#64748B;">({t_item['growth']})</em></span>
            </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────
elif page == "📁 Projets":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("📁 Gestion des Projets de Recherche")
    pa = lab["project"]

    t1,t2 = st.tabs(["📋 Mes Projets","➕ Nouveau Projet"])
    with t1:
        projs = pa.list_projects()
        if not projs:
            st.info("Aucun projet. Créez-en un dans l'onglet 'Nouveau Projet'.")
        for proj in projs:
            done = sum(1 for t in proj["tasks"] if t.get("done"))
            total= len(proj["tasks"])
            pct  = done/max(total,1)
            status_color = {"active":"🟢","paused":"🟡","completed":"✅","planned":"🔵","archived":"⚫"}.get(proj["status"],"⚪")
            with st.expander(f"{status_color} {proj['title']} [{proj['id'][-8:]}] — {done}/{total} tâches"):
                st.progress(pct, text=f"Progression : {pct:.0%}")
                c1,c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Statut :** {proj['status']}")
                    st.markdown(f"**Créé :** {proj['created'][:10]}")
                    new_status = st.selectbox("Changer statut :", pa.STATUS, key=f"st_{proj['id']}")
                    if st.button("Mettre à jour", key=f"upd_{proj['id']}"):
                        pa.set_status(proj["id"], new_status)
                        st.rerun()
                with c2:
                    new_task = st.text_input("Nouvelle tâche :", key=f"nt_{proj['id']}")
                    prio = st.selectbox("Priorité :", ["haute","normale","basse"], key=f"pr_{proj['id']}")
                    if st.button("➕ Ajouter", key=f"add_{proj['id']}") and new_task:
                        pa.add_task(proj["id"], new_task, prio)
                        st.rerun()
                if proj["tasks"]:
                    for idx, task in enumerate(proj["tasks"]):
                        icon = "✅" if task["done"] else "⬜"
                        col_t, col_b = st.columns([4,1])
                        col_t.markdown(f"{icon} [{task.get('priority','normal')}] {task['text']}")
                        if not task["done"] and col_b.button("✓", key=f"done_{proj['id']}_{idx}"):
                            pa.complete_task(proj["id"], idx)
                            st.rerun()
                note = st.text_input("Note rapide :", key=f"note_{proj['id']}")
                if st.button("📝 Ajouter Note", key=f"anote_{proj['id']}") and note:
                    pa.add_note(proj["id"], note)
                    st.rerun()
                if proj["notes"]:
                    with st.expander(f"Notes ({len(proj['notes'])})"):
                        for n in proj["notes"][-5:]:
                            st.markdown(f"• {n['text']} *({n['created'][:10]})*")
    with t2:
        st.markdown("**Créer un nouveau projet**")
        new_title = st.text_input("Titre du projet :")
        new_desc  = st.text_area("Description :", height=100)
        new_tags  = st.text_input("Tags (séparés par virgule) :").split(",")
        if st.button("➕ Créer le Projet", type="primary") and new_title:
            pid = pa.create_project(new_title, new_desc, [t.strip() for t in new_tags])
            st.success(f"Projet créé : [{pid}] {new_title}")
            st.rerun()

# ─────────────────────────────────────────────────────────────────────
elif page == "🧠 Base de Connaissances":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("🧠 Base de Connaissances Vectorielle")
    vs = lab["vs"]
    c1,c2 = st.columns(2)
    with c1:
        st.metric("Documents indexés", len(vs))
        st.markdown(f"**Mode :** {'ChromaDB' if vs._chroma else 'JSON (fallback)'}")
    with c2:
        q_kb = st.text_input("Rechercher dans la KB :", "Hashin composite fracture")
        if st.button("🔍 Rechercher"):
            results_kb = vs.search(q_kb, n=5)
            for r in results_kb:
                with st.expander(r.get("text","")[:80]+"..."):
                    st.markdown(r.get("text",""))
                    st.json(r.get("meta",{}))
    st.markdown("---")
    new_doc = st.text_area("Ajouter un document :", height=100)
    doc_title = st.text_input("Titre/source :", "Titre article")
    if st.button("➕ Indexer") and new_doc:
        doc_id = vs.add(new_doc, {"title": doc_title, "source": "manual"})
        st.success(f"Document indexé : {doc_id}")

# ─────────────────────────────────────────────────────────────────────
elif page == "📋 Pipeline PADOC":
# ─────────────────────────────────────────────────────────────────────
    st.subheader("📋 Pipeline PADOC — 10 Étapes")
    steps = [
        ("1","Problématique","Prédiction fissuration composites/métaux — ML surrogate XFEM"),
        ("2","Bibliographie","Moës 1999 (XFEM), Hashin 1980, Paris 1963, Zhang 2020, Hao 2021"),
        ("3","Dataset",f"{len(df_main):,} éch. | {len(feat_cols)} features | {len(ALL_MATERIALS)} matériaux"),
        ("4","EDA","Distributions, corrélations, K_I vs Hashin"),
        ("5","Prétraitement","LabelEncoder, StandardScaler, fillna médiane"),
        ("6","Séparation",f"80/20 stratifié — {len(X_te)} éch. test"),
        ("7","Modèles","Random Forest (n=300), Gradient Boosting (n=200), SVM (RBF)"),
        ("8","Entraînement","5-fold StratifiedKFold cross-validation"),
        ("9","Évaluation",f"Meilleur: {best_name} (Acc={trained[best_name]['accuracy']:.4f})"),
        ("10","Discussion","Features mécaniques dominantes, limites, améliorations futures"),
    ]
    for num,title,desc in steps:
        expanded = num in ["1","9"]
        with st.expander(f"**Étape {num} — {title}**", expanded=expanded):
            st.markdown(desc)
            if num=="9":
                for nm,res in trained.items():
                    st.metric(nm, f"{res['accuracy']:.4f}", f"CV={res['cv_mean']:.4f}")
    st.markdown("---")
    st.markdown("**🎁 Bonus PADOC :**")
    bonuses = ["✅ 3 modèles comparés","✅ Feature importance physique",
               "✅ Déploiement Web Streamlit","✅ Composites (Hashin/Tsai-Wu)",
               "✅ Pipeline ABAQUS intégré","✅ Agents LLM multi-fonctions",
               "✅ Gestion de projets","✅ Base de connaissances vectorielle"]
    c1,c2 = st.columns(2)
    for i,b in enumerate(bonuses):
        (c1 if i%2==0 else c2).markdown(b)

    if st.button("🚀 Lancer le Pipeline Complet (CLI)"):
        st.info("Exécutez : `python run_pipeline.py` dans un terminal.")

