"""
train_model.py
Sprint 3 - smartEngine / RavenStack
Chargement, split, entraînement de 3 algorithmes, sauvegarde du meilleur modèle.
Exécution : python src/train_model.py
"""

import os
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import recall_score, f1_score, roc_auc_score
from xgboost import XGBClassifier

# ─────────────────────────────────────────────
# 1. CHARGEMENT DES DONNÉES
# ─────────────────────────────────────────────

df = pd.read_csv("data/processed/analytics.csv")

# Séparation features / cible
# plan_tier droppé car redondant avec type_plan_actuel_Basic/Enterprise/Pro (déjà encodé au Sprint 2)
X = df.drop(columns=["churn", "account_id", "plan_tier"], errors="ignore")
y = df["churn"]


print(f"Dataset chargé : {df.shape[0]} comptes, {X.shape[1]} features")
print(f"Ratio churn global : {y.mean():.2%}")

# ─────────────────────────────────────────────
# 2. SPLIT TRAIN / TEST (80/20 stratifié)
# ─────────────────────────────────────────────

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    stratify=y,        # conserve les proportions churn/non-churn
    random_state=42
)

print(f"\nSplit train/test :")
print(f"  Train : {X_train.shape[0]} lignes | churn = {y_train.mean():.2%}")
print(f"  Test  : {X_test.shape[0]} lignes  | churn = {y_test.mean():.2%}")

# ─────────────────────────────────────────────
# 3. DÉFINITION DES MODÈLES
# Stratégie déséquilibre : class_weight='balanced'
# Ratio 36/64 modéré → SMOTE non nécessaire
# ─────────────────────────────────────────────

# Ratio pour XGBoost (scale_pos_weight = nb non-churners / nb churners)
ratio_poids = (y_train == 0).sum() / (y_train == 1).sum()

modeles = {
    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        class_weight="balanced",
        n_estimators=100,
        random_state=42
    ),
    "XGBoost": XGBClassifier(
        scale_pos_weight=ratio_poids,
        random_state=42,
        eval_metric="logloss",
        verbosity=0
    )
}

# ─────────────────────────────────────────────
# 4. ENTRAÎNEMENT ET COMPARAISON
# Métrique prioritaire : recall sur la classe churn (1)
# Justification : rater un churn coûte plus cher qu'une alerte à tort
# ─────────────────────────────────────────────

resultats = {}

print("\n── Entraînement des modèles ──")

for nom, modele in modeles.items():
    modele.fit(X_train, y_train)
    y_pred = modele.predict(X_test)
    y_proba = modele.predict_proba(X_test)[:, 1]

    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)

    resultats[nom] = {
        "modele": modele,
        "recall": recall,
        "f1": f1,
        "auc": auc
    }

    print(f"  {nom:25s} | Recall: {recall:.3f} | F1: {f1:.3f} | AUC: {auc:.3f}")

# ─────────────────────────────────────────────
# 5. SÉLECTION DU MEILLEUR MODÈLE (recall max)
# ─────────────────────────────────────────────

meilleur_nom = max(resultats, key=lambda n: resultats[n]["recall"])
meilleur_modele = resultats[meilleur_nom]["modele"]

print(f"\n✔ Meilleur modèle retenu : {meilleur_nom}")
print(f"  Recall : {resultats[meilleur_nom]['recall']:.3f}")
print(f"  F1     : {resultats[meilleur_nom]['f1']:.3f}")
print(f"  AUC    : {resultats[meilleur_nom]['auc']:.3f}")

# ─────────────────────────────────────────────
# 6. SAUVEGARDE
# ─────────────────────────────────────────────

os.makedirs("outputs/models", exist_ok=True)

joblib.dump(meilleur_modele, "outputs/models/churn_model.joblib")

# Sauvegarde du split pour réutilisation dans evaluate et generate_scores
joblib.dump((X_train, X_test, y_train, y_test), "outputs/models/split_data.joblib")

# Sauvegarde du nom du meilleur modèle
with open("outputs/models/meilleur_modele.txt", "w") as f:
    f.write(meilleur_nom)

print("\n✔ Modèle sauvegardé dans outputs/models/churn_model.joblib")
print("✔ Split sauvegardé dans outputs/models/split_data.joblib")