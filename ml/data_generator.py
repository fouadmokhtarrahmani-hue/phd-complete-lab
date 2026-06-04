"""
ml/data_generator.py — Générateur de Données XFEM Unifié
Métaux + Composites (CFRP, GFRP, Hybrides)
Formulations : ASTM E399, Paris Law, Hashin, Tsai-Wu
"""
import numpy as np
import pandas as pd
from pathlib import Path
import sys

from config import (METALLIC_MATERIALS, COMPOSITE_MATERIALS,
                    LOAD_TYPES, PARIS_PARAMS, N_SAMPLES, RANDOM_STATE)

def K_I_CT(F_kN, B_mm, W_mm, a_W):
    """K_I en MPa√m. F en kN, B et W en mm."""
    a = float(np.clip(a_W, 0.1, 0.94))
    f = ((2+a)/(1-a)**1.5)*(0.886+4.64*a-13.32*a**2+14.72*a**3-5.6*a**4)
    # (kN/mm) * mm^(-0.5) → kN/mm^1.5 = kN·mm^-1.5
    # 1 kN/mm^1.5 = 31.623 MPa√m
    KI = (F_kN / (B_mm * np.sqrt(W_mm))) * f * 31.623
    return float(KI)

def K_I_SEN(F_kN, B_mm, W_mm, a_W):
    a = float(np.clip(a_W, 0.05, 0.95))
    f = 1.12 - 0.231*a + 10.55*a**2 - 21.72*a**3 + 30.39*a**4
    KI = (F_kN * np.sqrt(np.pi*a*W_mm)) / (B_mm * W_mm) * f * 31.623
    return float(KI)

def K_I_calc(F_kN, B_mm, W_mm, a_W, geom):
    if geom == "CT_specimen": return K_I_CT(F_kN, B_mm, W_mm, a_W)
    if geom == "SEN_beam":    return K_I_SEN(F_kN, B_mm, W_mm, a_W)
    a = float(np.clip(a_W, 0.05, 0.95))
    return float((F_kN * np.sqrt(np.pi*a*W_mm)) / (B_mm*W_mm) * 1.12 * 31.623)

def effective_E(mat, theta_deg):
    E1,E2 = mat["E1"], mat["E2"]
    G12,nu12 = mat["G12"], mat["nu12"]
    th = np.radians(theta_deg)
    c,s = np.cos(th), np.sin(th)
    denom = c**4/E1 + s**4/E2 + c**2*s**2*(1/G12 - 2*nu12/E1)
    return float(1/denom) if denom > 0 else float(E1)

def hashin_idx(s11, s22, t12, Xt, Xc, Yt, Yc, S12):
    ff_t = (s11/Xt)**2+(t12/S12)**2 if s11>=0 else 0
    ff_c = (s11/Xc)**2 if s11<0 else 0
    fm_t = (s22/Yt)**2+(t12/S12)**2 if s22>=0 else 0
    S12_eff = max(S12, 1)
    Yc_eff  = max(Yc,  1)
    fm_c = (s22/(2*S12_eff))**2+((Yc_eff/(2*S12_eff))**2-1)*(s22/Yc_eff)+(t12/S12_eff)**2 if s22<0 else 0
    return float(np.clip(max(ff_t,ff_c,fm_t,fm_c), 0, 5))

def tsai_wu_idx(s11, s22, t12, Xt, Xc, Yt, Yc, S12):
    F1=1/Xt-1/Xc; F2=1/Yt-1/Yc
    F11=1/(Xt*Xc); F22=1/(Yt*Yc); F66=1/max(S12,1)**2
    F12=-0.5*np.sqrt(F11*F22)
    return float(F1*s11+F2*s22+F11*s11**2+F22*s22**2+F66*t12**2+2*F12*s11*s22)

def generate_unified_dataset(n_samples=N_SAMPLES, seed=RANDOM_STATE):
    rng = np.random.default_rng(seed)
    records = []
    n_metal = int(n_samples*0.40)
    n_comp  = n_samples - n_metal

    # ── MÉTAUX ─────────────────────────────────────────────────────────
    for _ in range(n_metal):
        mn  = rng.choice(list(METALLIC_MATERIALS.keys()))
        mat = METALLIC_MATERIALS[mn]
        E   = float(max(mat["E"]  + rng.normal(0, mat["E"]*0.02),  10e3))
        nu  = float(np.clip(mat["nu"] + rng.normal(0, 0.01), 0.05, 0.49))
        Fy  = float(max(mat["Fy"] + rng.normal(0, mat["Fy"]*0.05),  50.0))
        KIC = float(max(mat["K_IC"]+ rng.normal(0, mat["K_IC"]*0.08), 3.0))

        geom = rng.choice(["CT_specimen","SEN_beam","cruciform"])
        lt   = rng.choice(LOAD_TYPES)
        W    = float(rng.uniform(50, 200))   # mm
        B    = float(rng.uniform(10, 50))    # mm
        a_W  = float(rng.uniform(0.15, 0.60))
        th   = float(rng.uniform(-25, 25))
        # Force en kN pour que K_I soit dans 1–60 MPa√m
        F_kN = float(rng.uniform(0.5, 60.0))
        R    = float(rng.uniform(-0.5, 0.8))

        KI    = K_I_calc(F_kN, B, W, a_W, geom)
        KI    = float(np.clip(KI, 0.1, 200.0))
        dK    = KI*(1-R) if R<1 else KI
        G_val = KI**2 / (E/1000)  # J/m² approx (E en GPa → MPa·m)
        pz    = (1/(2*np.pi))*(KI/Fy)**2 * 1000  # mm
        stress= (F_kN*1000)/(B*W)                 # MPa

        p    = PARIS_PARAMS["metal"]
        da_dN= p["C"]*max(dK,0)**p["m"]
        Kr   = KI/KIC

        if   Kr < 0.40 and abs(th) < 12: cp = 0
        elif Kr > 0.70 or abs(th) > 20 or lt in ["cyclique","fatigue_traction"]: cp = 2
        else: cp = 1
        init = int(Kr > 0.30)

        records.append(dict(
            material_type="metal", material=mn, geometry=geom, load_type=lt,
            E_GPa=E/1000, nu=nu, Fy_MPa=Fy, K_IC_MPa_sqrt_m=KIC,
            E1_GPa=E/1000, E2_GPa=E/1000, G12_GPa=E/(2*(1+nu))/1000, nu12=nu,
            Xt_MPa=Fy*1.5, Xc_MPa=Fy*1.2, Yt_MPa=Fy*0.3,
            Yc_MPa=Fy*0.5, S12_MPa=Fy*0.4,
            Vf=1.0, n_plies=1, thickness_ply_mm=B,
            K_IC_mode_I=KIC, K_IC_mode_II=KIC*1.5,
            W_mm=W, B_mm=B, a0_mm=a_W*W, a0_W_ratio=a_W, theta_deg=th,
            F_kN=F_kN, R_ratio=R, stress_MPa=stress,
            K_I_MPa_sqrt_m=KI, delta_K=dK, G_energy_release=G_val, plastic_zone_mm=pz,
            hashin_index=0.0, tsai_wu_index=0.0, delamination_risk=0.0,
            da_dN=da_dN, crack_path_class=cp, initiation=init,
        ))

    # ── COMPOSITES ─────────────────────────────────────────────────────
    for _ in range(n_comp):
        mn   = rng.choice(list(COMPOSITE_MATERIALS.keys()))
        mat  = COMPOSITE_MATERIALS[mn]
        mtype= mat["type"]

        E1   = float(max(mat["E1"]  + rng.normal(0,mat["E1"]*0.03),  1e3))
        E2   = float(max(mat["E2"]  + rng.normal(0,mat["E2"]*0.04),  500.0))
        G12  = float(max(mat["G12"] + rng.normal(0,mat["G12"]*0.04), 200.0))
        nu12 = float(np.clip(mat["nu12"]+rng.normal(0,0.01), 0.01, 0.49))
        Xt   = float(max(mat["Xt"]  + rng.normal(0,mat["Xt"]*0.05),  50.0))
        Xc   = float(max(mat["Xc"]  + rng.normal(0,mat["Xc"]*0.05),  50.0))
        Yt   = float(max(mat["Yt"]  + rng.normal(0,mat["Yt"]*0.08),  5.0))
        Yc   = float(max(mat["Yc"]  + rng.normal(0,mat["Yc"]*0.06),  10.0))
        S12  = float(max(mat["S12"] + rng.normal(0,mat["S12"]*0.06), 5.0))
        Vf   = float(np.clip(mat["Vf"]+rng.normal(0,0.02), 0.3, 0.75))
        KIC_I = float(max(mat["K_IC_I"] +rng.normal(0,mat["K_IC_I"]*0.10),  0.05))
        KIC_II= float(max(mat["K_IC_II"]+rng.normal(0,mat["K_IC_II"]*0.10), 0.10))

        n_plies= int(rng.choice([4,8,12,16,24]))
        t_ply  = float(rng.uniform(0.125, 0.250))
        th     = float(rng.choice([0.0,15.0,30.0,45.0,60.0,90.0,-45.0]))
        geom   = rng.choice(["CT_specimen","DCB_specimen","SEN_beam","ENF_specimen"])
        lt     = rng.choice(LOAD_TYPES)
        W      = float(rng.uniform(25, 150))
        B      = float(n_plies * t_ply)
        a_W    = float(rng.uniform(0.20, 0.60))
        # Force calibrée pour K_I dans 0.05–2.5 MPa√m (échelle composite)
        F_kN   = float(rng.uniform(0.05, 15.0))
        R      = float(rng.uniform(-0.3, 0.7))

        E_eff  = effective_E({"E1":E1,"E2":E2,"G12":G12,"nu12":nu12}, th)
        stress = (F_kN*1000) / max(B*W, 1.0)  # MPa

        # K_I composite (correction orthotrope)
        KI = K_I_calc(F_kN, B, W, a_W, geom) * np.sqrt(E_eff/E1) * 0.01
        KI = float(np.clip(KI, 0.01, 5.0))
        dK = KI*(1-R) if R<1 else KI
        G_val = KI**2 / (E_eff/1000) if E_eff>0 else 0

        th_r = np.radians(th)
        s11  = stress*np.cos(th_r)**2
        s22  = stress*np.sin(th_r)**2
        t12  = stress*np.sin(th_r)*np.cos(th_r)
        hi   = hashin_idx(s11,s22,t12,Xt,Xc,Yt,Yc,S12)
        twi  = tsai_wu_idx(s11,s22,t12,Xt,Xc,Yt,Yc,S12)
        KII  = KI*abs(np.tan(th_r)) if th != 0 else 0.0
        delam= float(np.clip(KII/KIC_II, 0, 2.0)) if KIC_II>0 else 0.0

        p     = PARIS_PARAMS.get(mtype, PARIS_PARAMS["CFRP"])
        da_dN = p["C"]*max(dK,0)**p["m"]
        Kr    = KI/KIC_I if KIC_I>0 else 0

        if   Kr<0.35 and hi<0.60 and delam<0.70: cp = 0
        elif Kr>0.70 or hi>0.75 or delam>0.85 or lt in ["fatigue_traction","fatigue_cisaillement"]: cp = 2
        else: cp = 1
        init = int(Kr>0.25 or hi>0.50)

        records.append(dict(
            material_type=mtype, material=mn, geometry=geom, load_type=lt,
            E_GPa=E_eff/1000, nu=nu12, Fy_MPa=Xt*0.7, K_IC_MPa_sqrt_m=KIC_I,
            E1_GPa=E1/1000, E2_GPa=E2/1000, G12_GPa=G12/1000, nu12=nu12,
            Xt_MPa=Xt, Xc_MPa=Xc, Yt_MPa=Yt, Yc_MPa=Yc, S12_MPa=S12,
            Vf=Vf, n_plies=n_plies, thickness_ply_mm=t_ply,
            K_IC_mode_I=KIC_I, K_IC_mode_II=KIC_II,
            W_mm=W, B_mm=B, a0_mm=a_W*W, a0_W_ratio=a_W, theta_deg=th,
            F_kN=F_kN, R_ratio=R, stress_MPa=stress,
            K_I_MPa_sqrt_m=KI, delta_K=dK, G_energy_release=G_val, plastic_zone_mm=0.0,
            hashin_index=hi, tsai_wu_index=twi, delamination_risk=delam,
            da_dN=da_dN, crack_path_class=cp, initiation=init,
        ))

    df = pd.DataFrame(records)
    df["da_dN"] = df["da_dN"].clip(0, 1e-3)
    return df


def generate_timeseries_dataset(n_specimens=120, n_steps=60, seed=RANDOM_STATE):
    from config import ALL_MATERIALS
    rng = np.random.default_rng(seed)
    rows = []
    keys = list(ALL_MATERIALS.keys())
    for sid in range(n_specimens):
        mn   = rng.choice(keys)
        is_c = mn in COMPOSITE_MATERIALS
        mat  = COMPOSITE_MATERIALS[mn] if is_c else METALLIC_MATERIALS[mn]
        W    = float(rng.uniform(30,150)); B=float(rng.uniform(5,40))
        a0   = float(rng.uniform(0.15,0.30))*W
        F_max= float(rng.uniform(1.0,40.0))  # kN
        KIC  = mat["K_IC_I"] if is_c else mat["K_IC"]
        scale= 0.01 if is_c else 1.0
        mtype= mat["type"]
        p    = PARIS_PARAMS.get(mtype, PARIS_PARAMS["metal"])
        a    = a0
        for step in range(n_steps):
            F  = F_max*(step/n_steps)**0.8
            KI = K_I_CT(F, B, W, min(a/W,0.94)) * scale
            dK = KI*0.9
            da = p["C"]*max(dK,0)**p["m"]*500 if KI>0.1*KIC else 0
            a  = min(a+da, 0.97*W)
            failed = int(KI >= KIC)
            rows.append(dict(specimen_id=sid,step=step,material=mn,
                material_type=mtype,is_composite=int(is_c),
                a_W=a/W,K_I=KI,K_I_normalized=min(KI/max(KIC,0.001),2.0),
                F_normalized=F/F_max,da_dN=da,failed=failed))
            if failed:
                for s in range(step+1,n_steps):
                    rows.append(dict(specimen_id=sid,step=s,material=mn,
                        material_type=mtype,is_composite=int(is_c),
                        a_W=1.0,K_I=KIC,K_I_normalized=1.0,
                        F_normalized=F/F_max,da_dN=0,failed=1))
                break
    return pd.DataFrame(rows)


def save_all(output_dir="data"):
    Path(f"{output_dir}/synthetic").mkdir(parents=True,exist_ok=True)
    print("📊 Génération dataset unifié...")
    df=generate_unified_dataset()
    df.to_csv(f"{output_dir}/synthetic/crack_unified_dataset.csv",index=False)
    print(f"   ✅ {df.shape} | classes: {dict(df.crack_path_class.value_counts().sort_index())}")
    print("📈 Génération séries temporelles...")
    dts=generate_timeseries_dataset()
    dts.to_csv(f"{output_dir}/synthetic/crack_timeseries_dataset.csv",index=False)
    print(f"   ✅ {dts.shape}")
    return df, dts

if __name__=="__main__":
    df,dts=save_all()
