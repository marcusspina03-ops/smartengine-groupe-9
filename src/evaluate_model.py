"""
evaluate_model.py
Sprint 3 - smartEngine / RavenStack
Évaluation du meilleur modèle : matrice de confusion, métriques, feature importances, analyse des biais.
Exécution : python src/evaluate_model.py
"""

import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
    recall_score,
    precision_score,
    f1_score,
    roc_auc_score
)

# ─────────────────────────────────────────────
# 1. CHARGEMENT DU MODÈLE ET DU SPLIT
# ─────────────────────────────────────────────

modele = joblib.load("outputs/models/churn_model.joblib")
X_train, X_test, y_train, y_test = joblib.load("outputs/models/split_data.joblib")

with open("outputs/models/meilleur_modele.txt") as f:
    nom_modele = f.read().strip()

print(f"Modèle évalué : {nom_modele}")
print(f"Set de test   : {X_test.shape[0]} comptes\n")

# ─────────────────────────────────────────────
# 2. PRÉDICTIONS
# ─────────────────────────────────────────────

y_pred  = modele.predict(X_test)
y_proba = modele.predict_proba(X_test)[:, 1]

# ─────────────────────────────────────────────
# 3. MATRICE DE CONFUSION
# ─────────────────────────────────────────────

cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, vp = cm.ravel()

print("── Matrice de confusion ──")
print(f"  Vrais Négatifs  (VN) : {tn}  — prédit non-churn, était non-churn ✔")
print(f"  Faux Positifs   (FP) : {fp}  — prédit churn, était non-churn (alerte à tort)")
print(f"  Faux Négatifs   (FN) : {fn}  — prédit non-churn, était churn (churn raté) ✘")
print(f"  Vrais Positifs  (VP) : {vp}  — prédit churn, était churn ✔")

# ─────────────────────────────────────────────
# 4. MÉTRIQUES
# ─────────────────────────────────────────────

accuracy  = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall    = recall_score(y_test, y_pred)
f1        = f1_score(y_test, y_pred)
auc       = roc_auc_score(y_test, y_proba)

print("\n── Métriques sur le set de test ──")
print(f"  Accuracy  : {accuracy:.3f}  (attention : trompeuse avec classes déséquilibrées)")
print(f"  Precision : {precision:.3f} (parmi les alertes churn, combien étaient vrais churns)")
print(f"  Recall    : {recall:.3f}  (parmi les vrais churns, combien détectés) ← métrique prioritaire")
print(f"  F1-score  : {f1:.3f}  (compromis precision/recall)")
print(f"  AUC-ROC   : {auc:.3f}  (capacité à distinguer churn / non-churn)")

# Comparaison accuracy vs F1 pour illustrer l'effet du déséquilibre
print(f"\n  → Écart Accuracy/F1 : {accuracy - f1:.3f}")
if accuracy - f1 > 0.1:
    print("    ⚠ Écart important : le modèle tend à prédire majoritairement non-churn.")
else:
    print("    ✔ Écart faible : le modèle détecte bien les deux classes.")

print("\n── Rapport complet ──")
print(classification_report(y_test, y_pred, target_names=["Non-churn", "Churn"]))

# ─────────────────────────────────────────────
# 5. FEATURE IMPORTANCES
# ─────────────────────────────────────────────

print("── Feature importances ──")

if hasattr(modele, "feature_importances_"):
    # Random Forest ou XGBoost
    importances = modele.feature_importances_
    features = X_test.columns
    df_imp = pd.DataFrame({"feature": features, "importance": importances})
    df_imp = df_imp.sort_values("importance", ascending=False).head(10)

    print(df_imp.to_string(index=False))

    # Graphique
    plt.figure(figsize=(10, 6))
    plt.barh(df_imp["feature"][::-1], df_imp["importance"][::-1])
    plt.xlabel("Importance")
    plt.title(f"Top 10 features — {nom_modele}")
    plt.tight_layout()
    plt.savefig("outputs/feature_importances.png")
    print("\n✔ Graphique sauvegardé dans outputs/feature_importances.png")

elif hasattr(modele, "coef_"):
    # Logistic Regression
    coefs = pd.DataFrame({
        "feature": X_test.columns,
        "coefficient": modele.coef_[0]
    })
    coefs["abs"] = coefs["coefficient"].abs()
    coefs = coefs.sort_values("abs", ascending=False).head(10)
    print(coefs[["feature", "coefficient"]].to_string(index=False))

    plt.figure(figsize=(10, 6))
    plt.barh(coefs["feature"][::-1], coefs["coefficient"][::-1])
    plt.xlabel("Coefficient")
    plt.title(f"Top 10 features — {nom_modele}")
    plt.tight_layout()
    plt.savefig("outputs/feature_importances.png")
    print("\n✔ Graphique sauvegardé dans outputs/feature_importances.png")

else:
    print("  Feature importances non disponibles pour ce modèle.")

# ─────────────────────────────────────────────
# 6. ANALYSE DES BIAIS PAR SOUS-GROUPE
# ─────────────────────────────────────────────

print("\n── Analyse des biais par sous-groupe ──")

# Recharger le dataset complet pour récupérer les colonnes de groupe
df_full = pd.read_csv("data/processed/analytics.csv")
df_test = df_full.loc[X_test.index].copy()
df_test["y_pred"]  = y_pred
df_test["y_proba"] = y_proba

def recall_groupe(df, colonne):
    """Calcule le recall par modalité d'une colonne."""
    if colonne not in df.columns:
        print(f"  Colonne '{colonne}' absente du dataset.")
        return
    print(f"\n  Recall par {colonne} :")
    for val in sorted(df[colonne].dropna().unique()):
        subset = df[df[colonne] == val]
        if subset["churn"].sum() == 0:
            continue
        r = recall_score(subset["churn"], subset["y_pred"], zero_division=0)
        n = len(subset)
        print(f"    {str(val):20s} | n={n:3d} | recall={r:.3f}")

# Biais par plan
recall_groupe(df_test, "plan_tier")

# Biais par industrie (colonnes encodées → on reconstruit)
if "industry_DevTools" in df_test.columns:
    industries = [c.replace("industry_", "") for c in df_test.columns if c.startswith("industry_")]
    df_test["industry"] = "Other"
    for ind in industries:
        df_test.loc[df_test[f"industry_{ind}"] == 1, "industry"] = ind
    recall_groupe(df_test, "industry")

# Biais par pays
if "country_FR" in df_test.columns:
    pays = [c.replace("country_", "") for c in df_test.columns if c.startswith("country_")]
    df_test["country"] = "Other"
    for p in pays:
        df_test.loc[df_test[f"country_{p}"] == 1, "country"] = p
    recall_groupe(df_test, "country")

print("\n✔ Évaluation terminée.")