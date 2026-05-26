"""
build_prioritization.py — Sprint 4 smartEngine
Segmentation risque / valeur : croise churn_score (Sprint 3) avec MRR (analytics.csv)
Produit : outputs/priorisation.csv

Usage : python src/build_prioritization.py
"""

import pandas as pd
import numpy as np
import os
import sys

# ── Chemins ──────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCORES_PATH    = os.path.join(BASE_DIR, "outputs", "scores.csv")
ANALYTICS_PATH = os.path.join(BASE_DIR, "data", "processed", "analytics.csv")
OUTPUT_PATH    = os.path.join(BASE_DIR, "outputs", "priorisation.csv")

# Fallback chemins pour exécution depuis la racine
if not os.path.exists(SCORES_PATH):
    SCORES_PATH = "outputs/scores.csv"
if not os.path.exists(ANALYTICS_PATH):
    ANALYTICS_PATH = "data/processed/analytics.csv"


# ── Actions par quadrant ──────────────────────────────────────────────────────
QUADRANT_ACTIONS = {
    "critical": "Appel CSM immédiat + offre de rétention personnalisée (< 24h)",
    "automate": "Séquence email automatisée + webinaire de réengagement",
    "nurture":  "Programme de fidélisation VIP + upsell ciblé",
    "monitor":  "Aucune action prioritaire — surveillance passive",
}

QUADRANT_LABELS = {
    "critical": "Risque élevé / Valeur élevée",
    "automate": "Risque élevé / Valeur faible",
    "nurture":  "Risque faible / Valeur élevée",
    "monitor":  "Risque faible / Valeur faible",
}


def load_data():
    """Charge scores.csv et analytics.csv, fusionne sur account_id."""
    scores = pd.read_csv(SCORES_PATH)
    analytics = pd.read_csv(ANALYTICS_PATH)

    # Vérifications colonnes obligatoires
    required_scores = {"account_id", "churn_score", "risk_level"}
    missing_s = required_scores - set(scores.columns)
    if missing_s:
        sys.exit(f"[ERREUR] scores.csv manque les colonnes : {missing_s}")

    # Colonne MRR réelle dans le dataset RavenStack
    if "mrr_compte" not in analytics.columns:
        sys.exit("[ERREUR] analytics.csv manque la colonne : mrr_compte")

    # Colonnes optionnelles à joindre si elles existent
    optional_cols = [
        "plan_tier", "anciennete_en_mois", "tendance_sur_3_mois",
        "jours_depuis_derniere_connexion", "nombre_total_tickets",
        "nombre_tickets_critiques", "moyenne_usage", "seats"
    ]
    join_cols = ["account_id", "mrr_compte"] + [
        c for c in optional_cols if c in analytics.columns
    ]

    df = pd.merge(scores, analytics[join_cols], on="account_id", how="left")

    # Renommer mrr_compte → mrr pour homogénéité dans le reste du pipeline
    df.rename(columns={"mrr_compte": "mrr"}, inplace=True)

    if df["mrr"].isna().sum() > 0:
        print(f"[WARN] {df['mrr'].isna().sum()} comptes sans MRR → médiane appliquée")
        df["mrr"].fillna(df["mrr"].median(), inplace=True)

    return df


def assign_quadrant(df: pd.DataFrame, mrr_threshold: float) -> pd.DataFrame:
    """
    Matrice 2×2 :
        - Axe risque  : high = churn_score >= 0.7 (seuil Sprint 3)
        - Axe valeur  : élevée = MRR >= médiane du portefeuille
    """
    def get_quadrant(row):
        hr = row["churn_score"] >= 0.7
        hv = row["mrr"] >= mrr_threshold
        if hr and hv:       return "critical"
        if hr and not hv:   return "automate"
        if not hr and hv:   return "nurture"
        return "monitor"

    df["quadrant"]            = df.apply(get_quadrant, axis=1)
    df["quadrant_label"]      = df["quadrant"].map(QUADRANT_LABELS)
    df["recommended_action"]  = df["quadrant"].map(QUADRANT_ACTIONS)

    return df


def compute_roi_stats(df: pd.DataFrame) -> dict:
    high_risk    = df[df["churn_score"] >= 0.7]
    critical     = df[df["quadrant"] == "critical"]
    return {
        "total_accounts":  len(df),
        "high_risk_count": len(high_risk),
        "critical_count":  len(critical),
        "mrr_total":       df["mrr"].sum(),
        "mrr_at_risk":     high_risk["mrr"].sum(),
        "mrr_critical":    critical["mrr"].sum(),
        "pct_at_risk":     round(len(high_risk) / len(df) * 100, 1),
        "avg_churn_score": round(df["churn_score"].mean(), 3),
    }


def main():
    print("=" * 60)
    print("smartEngine — Sprint 4 : Segmentation risque / valeur")
    print("=" * 60)

    # 1. Chargement
    df = load_data()
    print(f"\n✓ Données chargées : {len(df)} comptes")
    print(f"  Colonnes disponibles : {list(df.columns)}")

    # 2. Seuil de valeur = médiane MRR
    mrr_median = df["mrr"].median()
    print(f"✓ Seuil valeur (médiane MRR) : {mrr_median:.0f} €/mois")

    # 3. Segmentation
    df = assign_quadrant(df, mrr_threshold=mrr_median)

    # 4. Réordonnancement des colonnes (garder seulement celles qui existent)
    cols_wanted = [
        "account_id", "churn_score", "risk_level", "mrr",
        "plan_tier", "anciennete_en_mois", "tendance_sur_3_mois",
        "jours_depuis_derniere_connexion", "nombre_total_tickets",
        "nombre_tickets_critiques", "moyenne_usage",
        "quadrant", "quadrant_label", "recommended_action"
    ]
    df = df[[c for c in cols_wanted if c in df.columns]]

    # 5. Tri : critical en tête, puis churn_score décroissant
    quadrant_order = {"critical": 0, "automate": 1, "nurture": 2, "monitor": 3}
    df["_sort_q"] = df["quadrant"].map(quadrant_order)
    df = df.sort_values(["_sort_q", "churn_score"], ascending=[True, False])
    df = df.drop(columns=["_sort_q"])

    # 6. Sauvegarde
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"✓ Fichier sauvegardé : {OUTPUT_PATH}")

    # 7. Distribution
    print("\n── Distribution des quadrants ────────────────────────────")
    dist = df.groupby("quadrant").agg(
        comptes=("account_id", "count"),
        mrr_total=("mrr", "sum"),
        score_moyen=("churn_score", "mean")
    ).round(2)
    dist["mrr_total"] = dist["mrr_total"].apply(lambda x: f"{x:,.0f} €")
    print(dist.to_string())

    # 8. Stats ROI
    stats = compute_roi_stats(df)
    print("\n── Statistiques ROI ──────────────────────────────────────")
    print(f"  Comptes total       : {stats['total_accounts']}")
    print(f"  Comptes high risk   : {stats['high_risk_count']} ({stats['pct_at_risk']}%)")
    print(f"  Comptes CRITICAL    : {stats['critical_count']}")
    print(f"  MRR total           : {stats['mrr_total']:,.0f} €")
    print(f"  MRR à risque        : {stats['mrr_at_risk']:,.0f} €")
    print(f"  MRR critique        : {stats['mrr_critical']:,.0f} €")
    print(f"  Score moyen churn   : {stats['avg_churn_score']}")
    print("\n✓ Segmentation terminée.")


if __name__ == "__main__":
    main()