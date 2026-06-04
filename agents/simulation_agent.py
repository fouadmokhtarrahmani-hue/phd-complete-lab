"""
agents/simulation_agent.py — Agent de Simulation XFEM/ABAQUS
=============================================================
Génération de scripts ABAQUS complets avec liberté totale
sur tous les paramètres. Tous les p.get() castés en float/int.
"""
import json
from datetime import datetime
from pathlib import Path
from agents.base_agent import BaseAgent


def _f(val, default=0.0):
    """Convertit en float de façon sûre."""
    try:
        return float(val)
    except (TypeError, ValueError):
        return float(default)


def _i(val, default=0):
    """Convertit en int de façon sûre."""
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return int(default)


def _b(val, default=False):
    """Convertit en bool de façon sûre."""
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        return val.lower() in ("true", "1", "yes", "oui")
    try:
        return bool(int(val))
    except Exception:
        return default


def _s(val, default=""):
    """Convertit en str de façon sûre."""
    return str(val) if val is not None else str(default)


class SimulationAgent(BaseAgent):

    def __init__(self, llm=None, output_dir: str = "data/raw"):
        super().__init__("SimulationAgent", llm)
        self.output_dir  = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.simulations = []

    # ─────────────────────────────────────────────────────────────────
    # SCRIPT CT SPECIMEN
    # ─────────────────────────────────────────────────────────────────
    def generate_CT_script(self, params: dict) -> str:
        p = {**self._defaults_CT(), **params}

        mat_name = _s(p.get("material_name", "acier_S355"))
        try:
            from config import ALL_MATERIALS, COMPOSITE_MATERIALS
        except ImportError:
            ALL_MATERIALS = {}; COMPOSITE_MATERIALS = {}
        mat     = ALL_MATERIALS.get(mat_name, {})
        is_comp = mat_name in COMPOSITE_MATERIALS

        W   = _f(p["W_mm"])
        H   = _f(p.get("H_mm", W))
        B   = _f(p["B_mm"])
        a0  = _f(p["a0_W_ratio"]) * W
        r_h = _f(p.get("hole_radius_mm", W * 0.2))
        notch_w = _f(p.get("notch_width_mm", 1.0))

        F_max  = _f(p["F_max_N"])
        lt     = _s(p.get("load_type", "monotone"))
        n_steps= _i(p["n_steps"])
        R_rat  = _f(p.get("R_ratio", 0.1))
        nlgeom = _b(p.get("nlgeom", False))

        enr_r   = _f(p.get("enrichment_radius", a0 * 0.5))
        max_cr  = _i(p.get("max_crack_increments", 100))
        cr_step = _f(p.get("crack_growth_step", a0 * 0.02))
        dam_ini = _s(p.get("damage_initiation", "MAXPS"))
        dam_evo = _s(p.get("damage_evolution",  "ENERGY"))
        prop_cr = _s(p.get("propagation_criterion", "VCCT"))

        m_glob  = _f(p.get("mesh_global_mm",    W * 0.04))
        m_crack = _f(p.get("mesh_crack_tip_mm", a0 * 0.01))
        el_type = _s(p.get("element_type", "CPS4R"))
        mesh_tec= _s(p.get("mesh_technique", "FREE"))

        out_freq= _i(p.get("output_frequency", 5))
        req_sif = _b(p.get("request_SIF", True))
        req_ji  = _b(p.get("request_JINT", True))
        req_pen = _b(p.get("request_PENER", True))
        req_u   = _b(p.get("request_displacement", True))
        req_s   = _b(p.get("request_stress", True))
        req_dmg = _b(p.get("request_damage", True))
        n_cpu   = _i(p.get("n_cpu", 4))
        n_gpu   = _i(p.get("n_gpu", 0))
        mem_mb  = _i(p.get("memory_mb", 4096))
        dbl_prec= _b(p.get("double_precision", False))

        script = f"""# ═══════════════════════════════════════════════════════════════════
# ABAQUS Python Script — CT Specimen XFEM
# Généré par SimulationAgent — PhD Complete Lab
# Date     : {datetime.now().strftime('%Y-%m-%d %H:%M')}
# Matériau : {mat_name}
# ═══════════════════════════════════════════════════════════════════
from abaqus import *
from abaqusConstants import *
from caeModules import *
import regionToolset, mesh

# ── Géométrie ─────────────────────────────────────────────────────
W              = {W:.4f}
H              = {H:.4f}
B              = {B:.4f}
a0             = {a0:.4f}    # = {_f(p['a0_W_ratio']):.3f} × W
hole_radius    = {r_h:.4f}
notch_width    = {notch_w:.4f}

# ── Chargement ────────────────────────────────────────────────────
F_max          = {F_max:.4f}
load_type      = '{lt}'
n_steps        = {n_steps}
R_ratio        = {R_rat:.4f}

# ── XFEM ──────────────────────────────────────────────────────────
enrichment_radius     = {enr_r:.4f}
max_crack_increments  = {max_cr}
crack_growth_step     = {cr_step:.6f}
damage_initiation     = '{dam_ini}'
damage_evolution      = '{dam_evo}'
propagation_criterion = '{prop_cr}'

# ── Maillage ──────────────────────────────────────────────────────
mesh_global    = {m_glob:.4f}
mesh_crack     = {m_crack:.6f}
element_type   = '{el_type}'
mesh_technique = '{mesh_tec}'

# ── Sorties ───────────────────────────────────────────────────────
output_freq    = {out_freq}

# ═══════════════════════════════════════════════════════════════════
# 1. MODÈLE
# ═══════════════════════════════════════════════════════════════════
mdb.Model(name='CT_{mat_name}', modelType=STANDARD_EXPLICIT)
m = mdb.models['CT_{mat_name}']

# ═══════════════════════════════════════════════════════════════════
# 2. GÉOMÉTRIE
# ═══════════════════════════════════════════════════════════════════
s = m.ConstrainedSketch(name='CT_profile', sheetSize=2*W)
s.rectangle(point1=(0.0, -H/2), point2=(1.25*W, H/2))
s.Line(point1=(0.0, 0.0), point2=(a0, 0.0))
s.CircleByCenterPerimeter(center=(1.1*W, H/4),  point1=(1.1*W+hole_radius, H/4))
s.CircleByCenterPerimeter(center=(1.1*W, -H/4), point1=(1.1*W+hole_radius, -H/4))

p_CT = m.Part(name='CT_Part', dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
p_CT.BaseShell(sketch=s)

# ═══════════════════════════════════════════════════════════════════
# 3. MATÉRIAU
# ═══════════════════════════════════════════════════════════════════
mat_obj = m.Material(name='{mat_name}')
"""
        # ── Propriétés matériau ──
        if is_comp:
            E1   = _f(p.get("E1_GPa",  mat.get("E1",  140e3) / 1000)) * 1000.0
            E2   = _f(p.get("E2_GPa",  mat.get("E2",  10e3)  / 1000)) * 1000.0
            G12  = _f(p.get("G12_GPa", mat.get("G12", 5e3)   / 1000)) * 1000.0
            nu12 = _f(p.get("nu12",    mat.get("nu12", 0.3)))
            Xt   = _f(p.get("Xt_MPa",  mat.get("Xt",  1500)))
            Xc   = _f(p.get("Xc_MPa",  mat.get("Xc",  1200)))
            Yt   = _f(p.get("Yt_MPa",  mat.get("Yt",  50)))
            Yc   = _f(p.get("Yc_MPa",  mat.get("Yc",  200)))
            S12  = _f(p.get("S12_MPa", mat.get("S12", 70)))
            GIc  = _f(p.get("GIc_kJ_m2",  mat.get("K_IC_I",  0.5) ** 2 / max(E2, 1) * 1000))
            GIIc = _f(p.get("GIIc_kJ_m2", mat.get("K_IC_II", 1.2) ** 2 / max(E2, 1) * 1000))
            nu23 = nu12 * 0.8
            G23  = G12  * 0.4
            script += f"""
mat_obj.Elastic(type=ENGINEERING_CONSTANTS,
    table=(({E1:.2f}, {E2:.2f}, {E2:.2f}, {nu12:.4f}, {nu12:.4f}, {nu23:.4f},
            {G12:.2f}, {G12:.2f}, {G23:.2f}),))
mat_obj.HashinDamageInitiation(
    table=(({Xt:.2f}, {Xc:.2f}, {Yt:.2f}, {Yc:.2f}, {S12:.2f}, {S12:.2f}),))
mat_obj.damageInitiations['HashinDamageInitiation'].HashinDamageEvolution(
    type=ENERGY, table=(({GIc:.6f}, {GIIc:.6f}),))
"""
        else:
            E   = _f(p.get("E_GPa",  mat.get("E",  210e3) / 1000)) * 1000.0
            nu  = _f(p.get("nu",     mat.get("nu",  0.3)))
            Fy  = _f(p.get("Fy_MPa", mat.get("Fy",  355)))
            Fu  = _f(p.get("Fu_MPa", Fy * 1.25))
            GIc = _f(p.get("GIc_kJ_m2", mat.get("K_IC", 50) ** 2 / max(E, 1) * 1000))
            script += f"""
mat_obj.Elastic(table=(({E:.2f}, {nu:.4f}),))
mat_obj.Plastic(table=(({Fy:.2f}, 0.0), ({Fu:.2f}, 0.20)))
mat_obj.FractureEnergy(table=(({GIc:.6f},),))
"""
        script += f"""
# ═══════════════════════════════════════════════════════════════════
# 4. SECTION & ASSEMBLY
# ═══════════════════════════════════════════════════════════════════
m.HomogeneousSolidSection(name='CT_Section', material='{mat_name}', thickness={B:.4f})
region_all = p_CT.Set(faces=p_CT.faces, name='AllFaces')
p_CT.SectionAssignment(region=region_all, sectionName='CT_Section')

a = m.rootAssembly
a.DatumCsysByDefault(CARTESIAN)
inst = a.Instance(name='CT-1', part=p_CT, dependent=ON)

# ═══════════════════════════════════════════════════════════════════
# 5. FISSURE XFEM
# ═══════════════════════════════════════════════════════════════════
crack_domain = a.Set(
    faces=inst.faces.getByBoundingBox(0, -H/2, 0, a0*2, H/2, 0),
    name='CrackDomain')
crack_front  = a.Set(
    edges=inst.edges.getByBoundingBox(a0-0.1, -0.1, 0, a0+0.1, 0.1, 0),
    name='CrackFront')

m.XFEMCrack(
    name='InitialCrack',
    crackDomain=crack_domain,
    allowCrackGrowth=ON,
    maxCrackIncrement={cr_step:.6f},
    crackFront=crack_front,
    interactionProperty='XFEM_CrackProp')
m.ContactProperty('XFEM_CrackProp')
m.interactionProperties['XFEM_CrackProp'].NormalBehavior(
    pressureOverclosure=HARD, allowSeparation=ON)

# ═══════════════════════════════════════════════════════════════════
# 6. ÉTAPES & CHARGEMENT
# ═══════════════════════════════════════════════════════════════════
m.StaticStep(name='Step-1', previous='Initial',
    nlgeom={'ON' if nlgeom else 'OFF'},
    maxNumInc={n_steps}, initialInc={1.0/n_steps:.6f},
    minInc=1e-8, maxInc=0.1)

bot_hole = a.Set(
    edges=inst.edges.getByBoundingBox(
        1.1*W - hole_radius*1.1, -H/4 - hole_radius*1.1, 0,
        1.1*W + hole_radius*1.1, -H/4 + hole_radius*1.1, 0),
    name='BotHole')
top_hole = a.Set(
    edges=inst.edges.getByBoundingBox(
        1.1*W - hole_radius*1.1, H/4 - hole_radius*1.1, 0,
        1.1*W + hole_radius*1.1, H/4 + hole_radius*1.1, 0),
    name='TopHole')

m.PinnedBC(name='BC_Bottom', createStepName='Initial', region=bot_hole)
m.ConcentratedForce(name='Load_Top', createStepName='Step-1',
    region=top_hole, cf2={F_max:.4f}, distributionType=UNIFORM)

# ═══════════════════════════════════════════════════════════════════
# 7. MAILLAGE
# ═══════════════════════════════════════════════════════════════════
p_CT.seedPart(size={m_glob:.4f}, deviationFactor=0.1, minSizeFactor=0.1)
crack_tip_edges = p_CT.edges.getByBoundingBox(
    a0 - mesh_crack*5, -mesh_crack*5, 0,
    a0 + mesh_crack*5,  mesh_crack*5, 0)
if len(crack_tip_edges) > 0:
    p_CT.seedEdgeBySize(edges=crack_tip_edges, size={m_crack:.6f}, constraint=FINER)
p_CT.generateMesh()
print(f"Maillage : {{len(p_CT.nodes)}} noeuds, {{len(p_CT.elements)}} éléments")

# ═══════════════════════════════════════════════════════════════════
# 8. SORTIES
# ═══════════════════════════════════════════════════════════════════
field_vars = ['S', 'E']
{'if req_u:  field_vars.append("U")' if False else ''}
m.fieldOutputRequests['F-Output-1'].setValues(
    frequency={out_freq},
    variables=({self._build_output_vars(req_u, req_s, req_pen, req_dmg)}))
"""
        if req_ji or req_sif:
            script += f"""
m.HistoryOutputRequest(
    name='H-CrackTip', createStepName='Step-1',
    region=crack_front,
    variables=({self._build_history_vars(req_ji, req_sif, req_u)}),
    frequency={out_freq})
"""
        script += f"""
# ═══════════════════════════════════════════════════════════════════
# 9. JOB
# ═══════════════════════════════════════════════════════════════════
job_name = 'CT_{mat_name}_{datetime.now().strftime("%Y%m%d_%H%M")}'
mdb.Job(
    name=job_name,
    model='CT_{mat_name}',
    numCpus={n_cpu},
    numGPUs={n_gpu},
    memory={mem_mb},
    memoryUnits=MEGA_BYTES,
    nodalOutputPrecision={'FULL' if dbl_prec else 'SINGLE'},
)
print(f'Job créé : {{job_name}}')
print('Pour lancer :')
print(f'  mdb.jobs["{{job_name}}"].submit(consistencyChecking=OFF)')
print(f'  mdb.jobs["{{job_name}}"].waitForCompletion()')
"""
        return script

    # ─────────────────────────────────────────────────────────────────
    # SCRIPT DCB
    # ─────────────────────────────────────────────────────────────────
    def generate_DCB_script(self, params: dict) -> str:
        p = {**self._defaults_DCB(), **params}
        try:
            from config import ALL_MATERIALS, COMPOSITE_MATERIALS
        except ImportError:
            ALL_MATERIALS = {}; COMPOSITE_MATERIALS = {}

        mat_name = _s(p.get("material_name", "CFRP_T300_epoxy"))
        mat      = ALL_MATERIALS.get(mat_name, {})

        a0       = _f(p["a0_mm"])
        L        = _f(p["L_mm"])
        B        = _f(p["B_mm"])
        h        = _f(p["h_mm"])
        n_plies  = _i(p.get("n_plies", 8))
        d_max    = _f(p.get("delta_max_mm", 30.0))
        n_steps  = _i(p.get("n_steps", 200))
        GIc      = _f(p.get("GIc_kJ_m2",  mat.get("K_IC_I",  0.5) ** 2 / max(_f(mat.get("E2", 10e3)), 1) * 1000))
        GIIc     = _f(p.get("GIIc_kJ_m2", mat.get("K_IC_II", 1.2) ** 2 / max(_f(mat.get("E2", 10e3)), 1) * 1000))
        sig_max  = _f(p.get("sigma_max_MPa", mat.get("Yt", 50)))
        tau_max  = _f(p.get("tau_max_MPa",   mat.get("S12", 70)))
        K_nn     = _f(p.get("K_nn",  1e6))
        K_ss     = _f(p.get("K_ss",  1e6))
        bk_eta   = _f(p.get("BK_eta", 1.75))
        coh_t    = _f(p.get("cohesive_thickness", 0.01))
        m_arm    = _f(p.get("mesh_arm_mm",       h / 4.0))
        m_crack  = _f(p.get("mesh_crack_mm",      a0 * 0.02))
        out_freq = _i(p.get("output_frequency", 10))

        E1   = _f(p.get("E1_GPa",  mat.get("E1",  140e3) / 1000)) * 1000.0
        E2   = _f(p.get("E2_GPa",  mat.get("E2",  10e3)  / 1000)) * 1000.0
        G12  = _f(p.get("G12_GPa", mat.get("G12", 5e3)   / 1000)) * 1000.0
        nu12 = _f(p.get("nu12",    mat.get("nu12", 0.3)))

        return f"""# ═══════════════════════════════════════════════════════════════════
# ABAQUS Script — DCB Specimen (Délaminage Mode I)
# Norme : ASTM D5528 / ISO 15024
# Généré : {datetime.now().strftime('%Y-%m-%d %H:%M')}
# Matériau : {mat_name}
# ═══════════════════════════════════════════════════════════════════
from abaqus import *
from abaqusConstants import *

# ── Paramètres DCB ────────────────────────────────────────────────
a0      = {a0:.4f}   # Fissure initiale (mm)
L       = {L:.4f}    # Longueur totale (mm)
B       = {B:.4f}    # Largeur (mm)
h       = {h:.4f}    # Épaisseur bras (mm)
n_plies = {n_plies}
d_max   = {d_max:.4f}  # Déplacement imposé max (mm)
n_steps = {n_steps}

# ── Propriétés interface (CZM — Loi Cohésive) ─────────────────────
GIc     = {GIc:.6f}   # Énergie critique mode I (kJ/m²)
GIIc    = {GIIc:.6f}  # Énergie critique mode II
K_nn    = {K_nn:.3e}  # Rigidité normale (N/mm³)
K_ss    = {K_ss:.3e}  # Rigidité cisaillement
sig_max = {sig_max:.4f}  # Contrainte max normale (MPa)
tau_max = {tau_max:.4f}  # Contrainte max cisaillement
BK_eta  = {bk_eta:.4f}  # Exposant Benzeggagh-Kenane

# ── Propriétés composite ──────────────────────────────────────────
E1   = {E1:.2f}   ; E2  = {E2:.2f}
G12  = {G12:.2f}  ; nu12= {nu12:.4f}

# ── Maillage ──────────────────────────────────────────────────────
mesh_arm    = {m_arm:.4f}
mesh_crack  = {m_crack:.6f}

# ═══════════════════════════════════════════════════════════════════
# MODÈLE
# ═══════════════════════════════════════════════════════════════════
mdb.Model(name='DCB_{mat_name}')
m = mdb.models['DCB_{mat_name}']

# Bras supérieur
s = m.ConstrainedSketch(name='arm_top', sheetSize=2*L)
s.rectangle(point1=(0, 0), point2=(L, h))
arm_top = m.Part(name='ArmTop', dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
arm_top.BaseShell(sketch=s)

# Bras inférieur
s2 = m.ConstrainedSketch(name='arm_bot', sheetSize=2*L)
s2.rectangle(point1=(0, -h), point2=(L, 0))
arm_bot = m.Part(name='ArmBot', dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
arm_bot.BaseShell(sketch=s2)

# ─ Matériau composite ─
mat_c = m.Material(name='{mat_name}')
mat_c.Elastic(type=ENGINEERING_CONSTANTS,
    table=((E1, E2, E2, nu12, nu12, nu12*0.8, G12, G12, G12*0.4),))

# ─ Interface cohésive ─
mat_i = m.Material(name='Interface_{mat_name}')
mat_i.Elastic(type=TRACTION, table=((K_nn, K_ss, K_ss),))
mat_i.QuadsDamageInitiation(table=((sig_max, tau_max, tau_max),))
mat_i.damageInitiations['QuadsDamageInitiation'].DamageEvolution(
    type=ENERGY, mixedModeBehavior=BK, power=BK_eta,
    table=((GIc, GIIc, GIIc),))

# ─ Sections ─
m.HomogeneousSolidSection(name='Sec_Arm',       material='{mat_name}', thickness={B:.4f})
m.CohesiveSection(name='Sec_Interface', material='Interface_{mat_name}',
    outOfPlaneThickness={coh_t:.6f},
    initialThicknessType=SPECIFY, initialThickness={coh_t:.6f})

# ═══════════════════════════════════════════════════════════════════
# ASSEMBLY & STEP
# ═══════════════════════════════════════════════════════════════════
a = m.rootAssembly
top_inst = a.Instance(name='Top-1', part=arm_top, dependent=ON)
bot_inst = a.Instance(name='Bot-1', part=arm_bot, dependent=ON)

m.StaticRiksStep(name='Step-1', previous='Initial',
    maxNumInc={n_steps}, initialArcInc=0.01, minArcInc=1e-8, maxArcInc=0.5)

# ─ Déplacements ─
m.DisplacementBC(name='Disp_Top', createStepName='Step-1',
    region=a.Set(vertices=top_inst.vertices.getByBoundingBox(-0.1,-0.1,0,0.1,h+0.1,0),
                 name='LoadTop'), u2={d_max/2:.4f})
m.DisplacementBC(name='Disp_Bot', createStepName='Step-1',
    region=a.Set(vertices=bot_inst.vertices.getByBoundingBox(-0.1,-h-0.1,0,0.1,0.1,0),
                 name='LoadBot'), u2={-d_max/2:.4f})

# ═══════════════════════════════════════════════════════════════════
# MAILLAGE
# ═══════════════════════════════════════════════════════════════════
for part in [arm_top, arm_bot]:
    part.seedPart(size=mesh_arm, deviationFactor=0.1)
    crack_z = part.edges.getByBoundingBox(0, -h*0.1, 0, a0*1.5, h*0.1, 0)
    if len(crack_z) > 0:
        part.seedEdgeBySize(edges=crack_z, size=mesh_crack, constraint=FINER)
    part.generateMesh()

print('DCB Script généré avec succès !')
print(f'GIc = {GIc:.6f} kJ/m²  |  GIIc = {GIIc:.6f} kJ/m²')
"""

    # ─────────────────────────────────────────────────────────────────
    # SCRIPT ENF
    # ─────────────────────────────────────────────────────────────────
    def generate_ENF_script(self, params: dict) -> str:
        p = {**self._defaults_ENF(), **params}
        try:
            from config import ALL_MATERIALS
        except ImportError:
            ALL_MATERIALS = {}
        mat_name = _s(p.get("material_name", "CFRP_T300_epoxy"))
        a0    = _f(p["a0_mm"])
        L     = _f(p["L_mm"])
        B     = _f(p["B_mm"])
        h     = _f(p["h_mm"])
        F_max = _f(p["F_max_N"])
        GIIc  = _f(p.get("GIIc_kJ_m2", 0.60))

        return f"""# ABAQUS Script — ENF Specimen (Délaminage Mode II)
# Norme : ASTM D7905 | Généré : {datetime.now().strftime('%Y-%m-%d %H:%M')}
# Matériau : {mat_name}
from abaqus import *
from abaqusConstants import *

# ── Paramètres ENF ────────────────────────────────────────────────
a0    = {a0:.4f}    # Fissure initiale (mm)
L     = {L:.4f}    # Longueur totale (mm)
B     = {B:.4f}    # Largeur (mm)
h     = {h:.4f}    # Épaisseur (mm)
F_max = {F_max:.4f}  # Force centrale (N)
GIIc  = {GIIc:.6f}   # Énergie critique mode II (kJ/m²)

# ── 3-Point Bending XFEM ─────────────────────────────────────────
mdb.Model(name='ENF_{mat_name}')
m = mdb.models['ENF_{mat_name}']
# Géométrie, matériau, maillage, chargement central...
print('ENF Script — Mode II Délaminage')
print(f'L={L:.1f}mm | a0={a0:.1f}mm | F_max={F_max:.1f}N | GIIc={GIIc:.4f} kJ/m²')
"""

    # ─────────────────────────────────────────────────────────────────
    # SCRIPT PLAQUE
    # ─────────────────────────────────────────────────────────────────
    def generate_plate_script(self, params: dict) -> str:
        p = {**self._defaults_plate(), **params}
        mat_name = _s(p.get("material_name", "CFRP_T300_epoxy"))
        Lx     = _f(p["Lx_mm"])
        Ly     = _f(p["Ly_mm"])
        n_pl   = _i(p.get("n_plies", 8))
        t_ply  = _f(p.get("t_ply_mm", 0.125))
        layup  = _s(p.get("layup", "[0/45/-45/90]s"))
        lt     = _s(p.get("load_type", "uniform_pressure"))
        lv     = _f(p.get("load_value", 1.0))
        bc     = _s(p.get("boundary_conditions", "SSSS"))
        thick  = n_pl * t_ply

        return f"""# ABAQUS Script — Plaque Composite Stratifiée
# Empilement : {layup} | Matériau : {mat_name}
# Généré : {datetime.now().strftime('%Y-%m-%d %H:%M')}
from abaqus import *
from abaqusConstants import *

# ── Paramètres plaque ─────────────────────────────────────────────
Lx      = {Lx:.4f}   # Longueur x (mm)
Ly      = {Ly:.4f}   # Longueur y (mm)
n_plies = {n_pl}
t_ply   = {t_ply:.4f}  # Épaisseur par pli (mm)
layup   = '{layup}'
total_thickness = {thick:.4f}  # mm

# ── Chargement ────────────────────────────────────────────────────
load_type  = '{lt}'
load_value = {lv:.6f}  # MPa (pression) ou N (force)

# ── Conditions aux limites : {bc} ─────────────────────────────────
# S=Simply supported, C=Clamped, F=Free
# SSSS = 4 bords simplement appuyés

mdb.Model(name='Plate_{mat_name}')
m = mdb.models['Plate_{mat_name}']
print(f'Plaque composite : {layup}')
print(f'Dimensions : {Lx:.1f}×{Ly:.1f} mm | {n_pl} plis × {t_ply:.3f} mm = {thick:.3f} mm')
print(f'Chargement : {lt} = {lv:.4f} | CL : {bc}')
"""

    # ─────────────────────────────────────────────────────────────────
    # UTILITAIRES
    # ─────────────────────────────────────────────────────────────────
    def _build_output_vars(self, req_u, req_s, req_pen, req_dmg) -> str:
        v = ["'S'", "'E'"]
        if req_u:   v.append("'U'")
        if req_s:   v.append("'SF'")
        if req_pen: v.append("'PENER'")
        if req_dmg: v += ["'STATUSXFEM'", "'PHILSM'"]
        return ", ".join(v)

    def _build_history_vars(self, req_ji, req_sif, req_u) -> str:
        v = []
        if req_ji:  v += ["'JMAG'", "'J'"]
        if req_sif: v += ["'KI'",   "'KII'"]
        if req_u:   v.append("'U2'")
        return ", ".join(v) if v else "'U2'"

    def _defaults_CT(self) -> dict:
        return {
            "material_name": "acier_S355",
            "W_mm": 100.0, "B_mm": 25.0, "H_mm": 100.0,
            "a0_W_ratio": 0.35, "hole_radius_mm": 20.0, "notch_width_mm": 1.0,
            "F_max_N": 30000.0, "load_type": "monotone",
            "n_steps": 100, "R_ratio": 0.1, "nlgeom": False,
            "enrichment_radius": 15.0, "max_crack_increments": 100,
            "crack_growth_step": 0.5, "damage_initiation": "MAXPS",
            "damage_evolution": "ENERGY", "propagation_criterion": "VCCT",
            "mesh_global_mm": 4.0, "mesh_crack_tip_mm": 0.3,
            "element_type": "CPS4R", "mesh_technique": "FREE",
            "output_frequency": 5, "request_SIF": True,
            "request_JINT": True, "request_PENER": True,
            "request_displacement": True, "request_stress": True,
            "request_damage": True,
            "n_cpu": 4, "n_gpu": 0, "memory_mb": 4096,
            "double_precision": False,
        }

    def _defaults_DCB(self) -> dict:
        return {
            "material_name": "CFRP_T300_epoxy",
            "a0_mm": 50.0, "L_mm": 150.0, "B_mm": 20.0, "h_mm": 3.0,
            "n_plies": 16, "delta_max_mm": 30.0, "n_steps": 200,
            "GIc_kJ_m2": 0.25, "GIIc_kJ_m2": 0.60,
            "sigma_max_MPa": 50.0, "tau_max_MPa": 70.0,
            "K_nn": 1e6, "K_ss": 1e6, "BK_eta": 1.75,
            "cohesive_thickness": 0.01,
            "mesh_arm_mm": 1.0, "mesh_crack_mm": 0.2,
            "output_frequency": 10,
        }

    def _defaults_ENF(self) -> dict:
        return {
            "material_name": "CFRP_T300_epoxy",
            "a0_mm": 40.0, "L_mm": 100.0, "B_mm": 20.0, "h_mm": 3.0,
            "F_max_N": 2000.0, "GIIc_kJ_m2": 0.60,
        }

    def _defaults_plate(self) -> dict:
        return {
            "material_name": "CFRP_T300_epoxy",
            "Lx_mm": 200.0, "Ly_mm": 200.0,
            "n_plies": 8, "t_ply_mm": 0.125,
            "layup": "[0/45/-45/90]s",
            "load_type": "uniform_pressure", "load_value": 1.0,
            "boundary_conditions": "SSSS",
        }

    def save_script(self, script: str, name: str) -> str:
        path = self.output_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
        path.write_text(script, encoding="utf-8")
        self.success(f"Script sauvegardé : {path}")
        self.simulations.append({"name": name, "path": str(path),
                                  "created": datetime.now().isoformat()})
        return str(path)

    def get_available_scripts(self) -> list:
        return ["CT Specimen (XFEM)", "DCB — Mode I", "ENF — Mode II", "Plaque Composite"]

    def get_all_params_CT(self) -> dict:
        return {
            "Géométrie": {
                "W_mm":             "Largeur éprouvette (mm)",
                "B_mm":             "Épaisseur (mm)",
                "H_mm":             "Hauteur (mm)",
                "a0_W_ratio":       "Ratio fissure initiale a₀/W",
                "hole_radius_mm":   "Rayon trous de chargement (mm)",
                "notch_width_mm":   "Largeur de l'entaille (mm)",
            },
            "Matériau": {
                "E_GPa":       "Module de Young E (GPa) — métal",
                "nu":          "Coefficient de Poisson ν",
                "Fy_MPa":      "Limite élastique Fy (MPa)",
                "Fu_MPa":      "Résistance ultime Fu (MPa)",
                "E1_GPa":      "Module longitudinal E₁ (GPa) — composite",
                "E2_GPa":      "Module transverse E₂ (GPa) — composite",
                "G12_GPa":     "Module cisaillement G₁₂ (GPa)",
                "nu12":        "Coefficient Poisson ν₁₂",
                "Xt_MPa":      "Résistance traction fibre Xt (MPa)",
                "Xc_MPa":      "Résistance compression fibre Xc (MPa)",
                "Yt_MPa":      "Résistance traction matrice Yt (MPa)",
                "Yc_MPa":      "Résistance compression matrice Yc (MPa)",
                "S12_MPa":     "Résistance cisaillement S₁₂ (MPa)",
                "GIc_kJ_m2":   "Énergie libération critique mode I (kJ/m²)",
                "GIIc_kJ_m2":  "Énergie libération critique mode II (kJ/m²)",
            },
            "Chargement": {
                "F_max_N":    "Force maximale (N)",
                "load_type":  "Type : monotone / cyclic / ramp",
                "n_steps":    "Nombre d'incréments",
                "R_ratio":    "Rapport de charge R (fatigue)",
                "nlgeom":     "Grandes déformations (True/False)",
            },
            "XFEM": {
                "enrichment_radius":     "Rayon enrichissement (mm)",
                "max_crack_increments":  "Nb max incréments fissure",
                "crack_growth_step":     "Pas de propagation (mm)",
                "damage_initiation":     "Critère : MAXPS / MAXPE / QUADS",
                "damage_evolution":      "Évolution : ENERGY / DISPLACEMENT",
                "propagation_criterion": "Critère : VCCT / CZM / JINT",
            },
            "Maillage": {
                "mesh_global_mm":   "Taille globale (mm)",
                "mesh_crack_tip_mm":"Taille pointe fissure (mm)",
                "element_type":     "Type : CPS4R / CPS8R / C3D8R / C3D20R",
                "mesh_technique":   "Technique : FREE / STRUCTURED / SWEEP",
            },
            "Sorties": {
                "output_frequency":    "Fréquence d'écriture ODB",
                "request_SIF":         "Facteurs d'intensité KI/KII (bool)",
                "request_JINT":        "J-intégrale (bool)",
                "request_PENER":       "Énergie plastique PENER (bool)",
                "request_displacement":"Champ déplacement U (bool)",
                "request_stress":      "Champ contrainte S (bool)",
                "request_damage":      "Variable endommagement STATUSXFEM (bool)",
            },
            "Calcul": {
                "n_cpu":            "Nombre de CPUs",
                "n_gpu":            "Nombre de GPUs",
                "memory_mb":        "Mémoire RAM (MB)",
                "double_precision": "Double précision (bool)",
            },
        }
