"""
run_pipeline.py — Lancement CLI du Pipeline ML Complet
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def main():
    print("="*68)
    print("  PhD Complete Lab — Pipeline ML (10 étapes PADOC)")
    print("  Fissuration XFEM · Composites & Métaux")
    print("="*68)
    print("\n[1/3] Génération des données...")
    from ml.data_generator import save_all
    df, df_ts = save_all(output_dir="data")

    print("\n[2/3] Pipeline ML...")
    from ml.pipeline import run_full_pipeline
    results = run_full_pipeline(df, verbose=True)

    print("\n[3/3] Résumé:")
    print(f"  Meilleur modèle : {results['best_name']}")
    print(f"  Test Accuracy   : {results['best_acc']:.4f}")
    print(f"  Figures         : results/figures/")
    print(f"  Modèle          : models/best_crack_model.joblib")
    print("\n  Interface web : streamlit run app.py")
    print("="*68)

if __name__ == "__main__":
    main()
