"""
config.py — Configuration Globale — PhD Complete Lab
=====================================================
Thème de thèse :
    Prédiction numérique du comportement de l'endommagement par
    propagation de fissure dans les matériaux composites et métalliques
    sous chargement sévère (XFEM / ABAQUS)
"""
import os
from pathlib import Path

# ── Chemins ───────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"
MODELS_DIR  = BASE_DIR / "models"
FIGURES_DIR = RESULTS_DIR / "figures"
PAGES_DIR   = BASE_DIR / "pages"

for d in [DATA_DIR/"embeddings", DATA_DIR/"graphs", DATA_DIR/"pdfs",
          DATA_DIR/"projects",   DATA_DIR/"cache",   DATA_DIR/"raw",
          DATA_DIR/"processed",  DATA_DIR/"synthetic",
          RESULTS_DIR, MODELS_DIR, FIGURES_DIR, PAGES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── LLM / Ollama ──────────────────────────────────────────────────────
LLM_MODEL        = "llama3"
LLM_BASE_URL     = "http://localhost:11434"
LLM_TEMPERATURE  = 0.3
LLM_MAX_TOKENS   = 2048
LLM_CONTEXT_SIZE = 4096
EMBEDDING_MODEL  = "nomic-embed-text"

# ── Knowledge Base ────────────────────────────────────────────────────
VECTOR_DB_PATH  = str(DATA_DIR / "embeddings" / "phd_lab_index")
CHUNK_SIZE      = 512
CHUNK_OVERLAP   = 64
TOP_K_RESULTS   = 5

# ── ArXiv / Ingestion ─────────────────────────────────────────────────
ARXIV_MAX_RESULTS = 20
ARXIV_CATEGORIES  = ["cs.LG", "cond-mat.mtrl-sci", "physics.comp-ph"]
PDF_CACHE_DIR     = str(DATA_DIR / "pdfs")

# ── Domaine de recherche ──────────────────────────────────────────────
RESEARCH_DOMAIN   = "fracture mechanics composite materials XFEM damage"
RESEARCH_KEYWORDS = [
    "crack propagation", "XFEM", "composite materials", "CFRP", "GFRP",
    "delamination", "fracture toughness", "Paris law", "Hashin criterion",
    "Tsai-Wu", "damage mechanics", "fatigue", "stress intensity factor",
    "ABAQUS", "finite element", "progressive damage", "interlaminar fracture",
    "machine learning fracture", "surrogate model", "deep learning composites",
]

# ── ML / DL Pipeline (PADOC) ──────────────────────────────────────────
N_SAMPLES      = 800
RANDOM_STATE   = 42
TEST_SIZE      = 0.20
VAL_SIZE       = 0.10
N_CV_FOLDS     = 5
N_TS_SPECIMENS = 120
N_TS_STEPS     = 60

CLASS_NAMES = [
    "Propagation Stable (Mode I)",
    "Propagation Intermédiaire",
    "Propagation Instable / Mode Mixte",
]

FEATURES_ML = [
    "E_GPa", "nu", "Fy_MPa", "K_IC_MPa_sqrt_m",
    "E1_GPa", "E2_GPa", "G12_GPa", "nu12",
    "Xt_MPa", "Xc_MPa", "Yt_MPa", "Yc_MPa", "S12_MPa",
    "Vf", "n_plies", "thickness_ply_mm",
    "K_IC_mode_I", "K_IC_mode_II",
    "W_mm", "B_mm", "a0_W_ratio", "theta_deg",
    "stress_MPa", "R_ratio",
    "K_I_MPa_sqrt_m", "delta_K", "G_energy_release", "plastic_zone_mm",
    "hashin_index", "tsai_wu_index", "delamination_risk",
    "material_type_enc", "material_enc", "geometry_enc", "load_type_enc",
]

# ── Hyperparamètres ML ────────────────────────────────────────────────
RF_PARAMS = {"n_estimators": 300, "max_depth": 20, "min_samples_split": 4,
             "random_state": RANDOM_STATE, "n_jobs": -1}
GB_PARAMS = {"n_estimators": 200, "learning_rate": 0.08, "max_depth": 6,
             "random_state": RANDOM_STATE, "subsample": 0.85}
SVM_PARAMS = {"C": 10, "kernel": "rbf", "probability": True,
              "random_state": RANDOM_STATE}

# ── Matériaux MÉTALLIQUES ─────────────────────────────────────────────
METALLIC_MATERIALS = {
    "acier_S355":     {"E":210e3,"nu":0.30,"Fy":355, "K_IC":50, "type":"metal","rho":7.85},
    "acier_inox_316": {"E":193e3,"nu":0.28,"Fy":290, "K_IC":80, "type":"metal","rho":7.99},
    "aluminium_6061": {"E":70e3, "nu":0.33,"Fy":276, "K_IC":29, "type":"metal","rho":2.70},
    "titane_Ti6Al4V": {"E":114e3,"nu":0.34,"Fy":880, "K_IC":75, "type":"metal","rho":4.43},
}

# ── Matériaux COMPOSITES ──────────────────────────────────────────────
COMPOSITE_MATERIALS = {
    "CFRP_T300_epoxy": {
        "E1":140e3,"E2":10e3,"G12":5e3,"nu12":0.30,
        "Xt":1500,"Xc":1200,"Yt":50,"Yc":200,"S12":70,
        "K_IC_I":0.50,"K_IC_II":1.20,"Vf":0.60,"rho":1.60,"type":"CFRP",
        "description":"Carbone T300 / Époxyde UD",
    },
    "CFRP_HM_epoxy": {
        "E1":180e3,"E2":8e3,"G12":4.5e3,"nu12":0.28,
        "Xt":1200,"Xc":900,"Yt":40,"Yc":180,"S12":60,
        "K_IC_I":0.40,"K_IC_II":1.00,"Vf":0.62,"rho":1.58,"type":"CFRP",
        "description":"Carbone HM / Époxyde haute rigidité",
    },
    "GFRP_E_glass_epoxy": {
        "E1":45e3,"E2":12e3,"G12":5.5e3,"nu12":0.27,
        "Xt":1000,"Xc":600,"Yt":35,"Yc":120,"S12":50,
        "K_IC_I":0.60,"K_IC_II":1.50,"Vf":0.55,"rho":2.00,"type":"GFRP",
        "description":"Verre E / Époxyde UD",
    },
    "GFRP_S_glass_epoxy": {
        "E1":55e3,"E2":14e3,"G12":6.0e3,"nu12":0.26,
        "Xt":1300,"Xc":750,"Yt":45,"Yc":140,"S12":60,
        "K_IC_I":0.65,"K_IC_II":1.60,"Vf":0.58,"rho":2.05,"type":"GFRP",
        "description":"Verre S / Époxyde résistance élevée",
    },
    "Hybride_CF_GF_epoxy": {
        "E1":90e3,"E2":11e3,"G12":5.2e3,"nu12":0.29,
        "Xt":1200,"Xc":800,"Yt":42,"Yc":160,"S12":58,
        "K_IC_I":0.55,"K_IC_II":1.30,"Vf":0.58,"rho":1.78,"type":"Hybrid",
        "description":"Hybride CF/GF / Époxyde",
    },
    "CFRP_woven_epoxy": {
        "E1":65e3,"E2":65e3,"G12":5e3,"nu12":0.05,
        "Xt":700,"Xc":600,"Yt":700,"Yc":600,"S12":90,
        "K_IC_I":0.60,"K_IC_II":1.80,"Vf":0.50,"rho":1.55,"type":"CFRP_woven",
        "description":"Tissu Carbone 2D / Époxyde",
    },
}

ALL_MATERIALS = {**METALLIC_MATERIALS, **COMPOSITE_MATERIALS}

GEOMETRIES = ["CT_specimen","SEN_beam","DCB_specimen",
              "ENF_specimen","cruciform","cylindre_pression"]
LOAD_TYPES = ["monotone","cyclique","impact",
              "fatigue_traction","fatigue_cisaillement"]

PARIS_PARAMS = {
    "metal":       {"C":1e-11,  "m":3.0},
    "CFRP":        {"C":5e-12,  "m":3.5},
    "GFRP":        {"C":2e-11,  "m":3.2},
    "Hybrid":      {"C":8e-12,  "m":3.3},
    "CFRP_woven":  {"C":6e-12,  "m":3.4},
}

# ── Projets de recherche ──────────────────────────────────────────────
PROJECTS_DIR   = str(DATA_DIR / "projects")
CITATION_GRAPH = str(DATA_DIR / "graphs" / "citation_graph")

# ── App ───────────────────────────────────────────────────────────────
APP_TITLE   = "🔬 PhD Complete Lab"
APP_ICON    = "🔬"
APP_VERSION = "3.0.0"
APP_SUBTITLE = "Fissuration XFEM · Composites & Métaux · LLM · Agents"
