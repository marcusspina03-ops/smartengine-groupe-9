"""
generate_scores.py
Sprint 3 - smartEngine / RavenStack
Génération des scores de churn pour tous les comptes.
Exécution : python src/generate_scores.py
"""

import joblib
import pandas as pd

# ─────────────────────────────────────────────
# 1. CHARGEMENT
# ─────────────────────────────────────────────

modele = joblib.load("outputs/models/churn_model.joblib")
df = pd.read_csv("data/processed/analytics.csv")

with open("outputs/models/meilleur_modele.txt") as f:
    nom_modele = f.read().strip()

print(f"Modèle chargé : {nom_modele}")
print(f"Comptes à scorer : {len(df)}")

# ─────────────────────────────────────────────
# 2. PRÉPARATION DES FEATURES
# Même traitement que dans train_model.py
# ─────────────────────────────────────────────

account_ids = df["account_id"]
X = df.drop(columns=["churn", "account_id", "plan_tier"], errors="ignore")

# ─────────────────────────────────────────────
# 3. GÉNÉRATION DES SCORES
# ─────────────────────────────────────────────

churn_scores = modele.predict_proba(X)[:, 1]

# ─────────────────────────────────────────────
# 4. ATTRIBUTION DES NIVEAUX DE RISQUE
# Seuils métier :
#   high   : score >= 0.7 → action immédiate requise
#   medium : score >= 0.4 → à surveiller
#   low    : score <  0.4 → faible risque
# Justification : seuil 0.7 = confiance élevée dans le churn prédit,
# seuil 0.4 = zone d'incertitude où une vigilance est recommandée
# ─────────────────────────────────────────────

def attribuer_risque(score):
    if score >= 0.7:
        return "high"
    elif score >= 0.4:
        return "medium"
    else:
        return "low"

risk_levels = [attribuer_risque(s) for s in churn_scores]

# ─────────────────────────────────────────────
# 5. CONSTRUCTION ET SAUVEGARDE DU FICHIER
# ─────────────────────────────────────────────

df_scores = pd.DataFrame({
    "account_id": account_ids,
    "churn_score": churn_scores.round(4),
    "risk_level": risk_levels
})

df_scores = df_scores.sort_values("churn_score", ascending=False).reset_index(drop=True)

df_scores.to_csv("outputs/scores.csv", index=False)

# ─────────────────────────────────────────────
# 6. RÉSUMÉ
# ─────────────────────────────────────────────

print("\n── Répartition des niveaux de risque ──")
print(df_scores["risk_level"].value_counts().to_string())

print(f"\n── Top 10 comptes à risque ──")
print(df_scores.head(10).to_string(index=False))

print(f"\n✔ Scores sauvegardés dans outputs/scores.csv")
print(f"  {len(df_scores)} comptes scorés")