"""
agents/crack_prediction_agent.py
==================================
Agent ML de Prédiction — Fissuration dans Composites & Métaux
Hérite de BaseAgent. Encapsule les modèles ML entraînés.
"""
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
import sys

from agents.base_agent import BaseAgent
from config import CLASS_NAMES, FEATURES_ML, PARIS_PARAMS, MODELS_DIR


class CrackPredictionAgent(BaseAgent):
    """
    Agent de prédiction ML pour l'endommagement par fissuration.
    
    Supporte :
    • Matériaux MÉTALLIQUES : acier, aluminium, titane
    • Matériaux COMPOSITES  : CFRP, GFRP, hybrides, tissus
    
    Tâches :
    • Classification du chemin de fissuration (3 classes)
    • Détection de l'amorçage (binaire)
    • Interprétation physique (Hashin, Paris Law, K_I/K_IC)
    """

    SEVERITY = {0: "low", 1: "medium", 2: "high"}
    ACTION   = {
        0: "Surveillance périodique recommandée",
        1: "Inspection renforcée requise",
        2: "⚠️  INTERVENTION IMMÉDIATE",
    }

    def __init__(self, llm_client=None, model_path=None):
        super().__init__("CrackPredictionAgent", llm_client)
        self.model    = None
        self.scaler   = None
        self.encoders = {}
        self.features = []
        self.prediction_history = []

        path = model_path or MODELS_DIR/"best_crack_model.joblib"
        if Path(str(path)).exists():
            self._load(path)

    def _load(self, path):
        bundle = joblib.load(path)
        self.model    = bundle.get("model")
        self.scaler   = bundle.get("scaler")
        self.encoders = bundle.get("encoders", {})
        self.features = bundle.get("features", [])
        self.success(f"Modèle chargé : {path}")

    def set_model(self, model, scaler, encoders, features):
        self.model=model; self.scaler=scaler
        self.encoders=encoders; self.features=features

    # ── Calculs mécaniques ──────────────────────────────────────
    def _derive_features(self, p: dict) -> dict:
        """Calcule K_I, delta_K, Hashin, Tsai-Wu à partir des paramètres bruts."""
        from config import COMPOSITE_MATERIALS, METALLIC_MATERIALS
        a_W = p.get("a0_W_ratio", 0.3)
        W   = p.get("W_mm", 100.0)
        B   = max(p.get("B_mm", 25.0), 0.1)
        F   = p.get("F_N", 30000.0)
        R   = p.get("R_ratio", 0.1)
        mat = p.get("material", "acier_S355")
        is_comp = mat in COMPOSITE_MATERIALS

        if is_comp:
            m   = COMPOSITE_MATERIALS[mat]
            E   = m["E1"]
            KIC = m["K_IC_I"]
        else:
            m   = METALLIC_MATERIALS.get(mat, list(METALLIC_MATERIALS.values())[0])
            E   = m["E"]
            KIC = m["K_IC"]

        a     = np.clip(a_W, 0.1, 0.94)
        f_sh  = ((2+a)/(1-a)**1.5)*(0.886+4.64*a-13.32*a**2+14.72*a**3-5.6*a**4)
        KI    = (F/(B*np.sqrt(W)))*f_sh
        dK    = KI*(1-R) if R<1 else KI
        G_val = KI**2/E if E>0 else 0
        pz    = (1/(2*np.pi))*(KI/max(p.get("Fy_MPa",355),1))**2
        stress= F/(B*W)

        # Hashin / Tsai-Wu pour composites
        hi=twi=delam=0.0
        if is_comp:
            th  = np.radians(p.get("theta_deg",0))
            s11 = stress*np.cos(th)**2
            s22 = stress*np.sin(th)**2
            t12 = stress*np.sin(th)*np.cos(th)
            Xt=m.get("Xt",1000); Xc=m.get("Xc",800)
            Yt=m.get("Yt",50);   Yc=m.get("Yc",200); S12=m.get("S12",70)
            ff_t=(s11/Xt)**2+(t12/S12)**2 if s11>=0 else 0
            ff_c=(s11/Xc)**2 if s11<0 else 0
            fm_t=(s22/Yt)**2+(t12/S12)**2 if s22>=0 else 0
            fm_c=(s22/(2*S12))**2+((Yc/(2*S12))**2-1)*(s22/Yc)+(t12/S12)**2 if s22<0 else 0
            hi  = float(np.clip(max(ff_t,ff_c,fm_t,fm_c),0,5))
            F1=1/Xt-1/Xc; F2=1/Yt-1/Yc
            F11=1/(Xt*Xc); F22=1/(Yt*Yc); F66=1/S12**2
            F12=-0.5*np.sqrt(F11*F22)
            twi = float(F1*s11+F2*s22+F11*s11**2+F22*s22**2+F66*t12**2+2*F12*s11*s22)
            KII = KI*abs(np.tan(th)) if th!=0 else 0
            delam = float(np.clip(KII/m.get("K_IC_II",1.2),0,2))

        p.update({"K_I_MPa_sqrt_m":KI,"delta_K":dK,"G_energy_release":G_val,
                  "plastic_zone_mm":pz,"stress_MPa":stress,
                  "hashin_index":hi,"tsai_wu_index":twi,"delamination_risk":delam,
                  "K_IC_mode_I": KIC, "K_IC_mode_II": m.get("K_IC_II", KIC*1.5) if is_comp else KIC*1.5,
                  "K_IC_MPa_sqrt_m": KIC})
        return p

    def predict(self, params: dict) -> dict:
        """
        Prédit le comportement de fissuration.
        params : dict avec les paramètres mécaniques de la structure.
        """
        if self.model is None:
            raise RuntimeError("Modèle non chargé. Lancer ml/pipeline.py d'abord.")

        p = self._derive_features(params.copy())

        # Encodages
        from config import COMPOSITE_MATERIALS
        p["material_type_enc"] = 0 if p.get("material","") not in COMPOSITE_MATERIALS else 1
        for col, le in self.encoders.items():
            val = p.get(col, "")
            try:
                p[col+"_enc"] = int(le.transform([str(val)])[0])
            except:
                p[col+"_enc"] = 0

        x = np.array([[p.get(f,0.0) for f in self.features]])
        if self.scaler:
            x = self.scaler.transform(x)

        pred_cls = int(self.model.predict(x)[0])
        prob     = self.model.predict_proba(x)[0].tolist()
        KIC      = p.get("K_IC_MPa_sqrt_m", 50)
        Kr       = p["K_I_MPa_sqrt_m"] / KIC if KIC>0 else 0

        # Loi de Paris
        mat_type = "metal" if p.get("material","") not in COMPOSITE_MATERIALS else \
                   COMPOSITE_MATERIALS[p["material"]]["type"]
        pr = PARIS_PARAMS.get(mat_type, PARIS_PARAMS["metal"])
        da_dN = pr["C"]*max(p["delta_K"],0)**pr["m"]

        result = {
            "agent": self.name,
            "prediction": {
                "class": pred_cls,
                "label": CLASS_NAMES[pred_cls],
                "severity": self.SEVERITY[pred_cls],
                "action": self.ACTION[pred_cls],
                "probabilities": {CLASS_NAMES[i]:round(v,4) for i,v in enumerate(prob)},
                "confidence": round(max(prob),4),
            },
            "mechanics": {
                "K_I_MPa_sqrt_m":  round(p["K_I_MPa_sqrt_m"],3),
                "K_ratio_KIC":     round(Kr,3),
                "delta_K":         round(p["delta_K"],3),
                "da_dN_est":       f"{da_dN:.3e}",
                "plastic_zone_mm": round(p["plastic_zone_mm"],5),
                "hashin_index":    round(p["hashin_index"],4),
                "tsai_wu_index":   round(p["tsai_wu_index"],4),
                "delamination_risk": round(p["delamination_risk"],4),
                "criticality": ("🔴 CRITIQUE" if Kr>0.8 else "🟡 ATTENTION" if Kr>0.5 else "🟢 SÛR"),
            },
            "input_params": p,
        }
        self.prediction_history.append(result)
        self.log(f"Prédiction → {CLASS_NAMES[pred_cls]} (conf={max(prob):.1%})")
        return result

    def physics_explanation(self, result: dict) -> str:
        """Explication physique de la prédiction (compatible LLM)."""
        m  = result["mechanics"]
        pr = result["prediction"]
        is_composite = result["input_params"].get("hashin_index", 0) > 0

        lines = [
            f"Classe : {pr['label']}",
            f"K_I = {m['K_I_MPa_sqrt_m']} MPa√m  →  {m['K_ratio_KIC']*100:.1f}% de K_IC",
            f"da/dN estimée : {m['da_dN_est']} mm/cycle (loi de Paris)",
            f"Criticité : {m['criticality']}",
        ]
        if is_composite:
            lines += [
                f"Indice de Hashin : {m['hashin_index']:.3f}" +
                (" ⚠️ RUPTURE IMMINENTE" if m["hashin_index"]>0.9 else ""),
                f"Tsai-Wu : {m['tsai_wu_index']:.3f}",
                f"Risque délaminage : {m['delamination_risk']:.3f}" +
                (" 🔴 CRITIQUE" if m["delamination_risk"]>0.8 else ""),
            ]
        lines.append(f"Action : {pr['action']}")
        return "\n".join(lines)
