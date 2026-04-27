# Rapport de modélisation — Sprint 3
**Projet** : smartEngine — Prédiction de churn SaaS B2B (RavenStack)  
**Date** : Sprint 3  
**Modèle retenu** : Logistic Regression  

---

## 1. Données utilisées

| Élément | Valeur |
|---|---|
| Source | `data/processed/analytics.csv` |
| Nombre de comptes | 500 |
| Nombre de features | 30 |
| Variable cible | `churn` (0 = actif, 1 = churné) |
| Ratio churn global | 36% churners (180), 64% non-churners (320) |

---

## 2. Préparation des données

### Split train / test

| Set | Lignes | % churn |
|---|---|---|
| Train | 400 | 36% |
| Test | 100 | 36% |

Split 80/20 stratifié (`stratify=y`, `random_state=42`). La stratification garantit que les proportions churn/non-churn sont identiques dans les deux sets.

### Gestion du déséquilibre

Le ratio 36/64 est un déséquilibre modéré. Stratégie retenue : `class_weight='balanced'` dans chaque algorithme. Cette approche ajuste automatiquement les poids des classes sans modifier le dataset. SMOTE n'a pas été jugé nécessaire pour ce niveau de déséquilibre.

### Encodage

La colonne `plan_tier` (object) a été supprimée car redondante avec `type_plan_actuel_Basic`, `type_plan_actuel_Enterprise` et `type_plan_actuel_Pro`, déjà encodées en one-hot au Sprint 2. Les colonnes `industry_*` et `country_*` étaient également déjà encodées.

---

## 3. Algorithmes testés

| Algorithme | Recall | F1 | AUC-ROC |
|---|---|---|---|
| Logistic Regression | **0.556** | 0.526 | 0.640 |
| Random Forest | 0.444 | 0.516 | 0.676 |
| XGBoost | 0.417 | 0.455 | 0.674 |

**Modèle retenu : Logistic Regression**

Critère de sélection : recall maximal sur la classe churn. Pour RavenStack, rater un churn (faux négatif) est plus coûteux qu'une alerte à tort (faux positif) — un client qui part sans avoir été contacté représente une perte de revenu définitive, tandis qu'une alerte à tort génère au pire une action Customer Success inutile.

---

## 4. Résultats sur le set de test

### Matrice de confusion

|  | Prédit Non-churn | Prédit Churn |
|---|---|---|
| **Réel Non-churn** | 44 (VN) | 20 (FP) |
| **Réel Churn** | 16 (FN) | 20 (VP) |

- **16 faux négatifs** : churns non détectés — clients perdus sans intervention
- **20 faux positifs** : alertes à tort — clients fidèles contactés inutilement

### Métriques

| Métrique | Valeur | Interprétation |
|---|---|---|
| Accuracy | 0.640 | Trompeuse avec classes déséquilibrées |
| Precision | 0.500 | 1 alerte churn sur 2 est un vrai churn |
| Recall | 0.556 | 20 churns détectés sur 36 |
| F1-score | 0.526 | Compromis precision/recall |
| AUC-ROC | 0.640 | Capacité de discrimination modérée |

L'écart Accuracy/F1 est de 0.114, signal que le modèle tend à prédire majoritairement non-churn. Le recall de 0.556 est en dessous de l'objectif > 0.75 fixé dans le backlog. Cela s'explique par l'absence de standardisation des features (pénalisant pour la régression logistique) et l'absence d'optimisation des hyperparamètres.

---

## 5. Feature importances

Les 10 variables les plus influentes (coefficients Logistic Regression) :

| Feature | Coefficient | Interprétation métier |
|---|---|---|
| ratio_jours_actifs | +0.537 | Plus un client est actif, moins il churne |
| nb_changements_plan | -0.249 | Les changements de plan réduisent le risque |
| type_plan_actuel_Basic | -0.188 | Les clients Basic churnent moins |
| country_US | +0.181 | Les comptes US ont un risque légèrement plus élevé |
| industry_DevTools | +0.147 | Les DevTools sont plus à risque |
| industry_EdTech | -0.118 | Les EdTech churnent moins |
| type_plan_actuel_Pro | +0.109 | Les Pro ont un risque légèrement plus élevé |
| country_IN | +0.101 | Les comptes India légèrement plus à risque |
| nombre_tickets_critiques | +0.096 | Les tickets critiques signalent un risque |
| type_plan_actuel_Enterprise | +0.092 | Les Enterprise légèrement plus à risque |

**Signal le plus cohérent** : `ratio_jours_actifs` en tête — un désengagement progressif (moins de jours actifs) est le signal le plus fort de churn. C'est cohérent avec l'intuition métier.

---

## 6. Analyse des biais

### Par plan

| Plan | n | Recall |
|---|---|---|
| Basic | 40 | 0.538 |
| Enterprise | 27 | 0.545 |
| Pro | 33 | 0.583 |

Pas de biais significatif par plan — le recall est homogène entre 0.538 et 0.583.

### Par industrie

| Industrie | n | Recall |
|---|---|---|
| Cybersecurity | 18 | 0.800 |
| DevTools | 18 | 1.000 |
| EdTech | 17 | 0.571 |
| FinTech | 22 | 0.333 |
| HealthTech | 25 | 0.455 |

**Biais identifié** : écart important entre DevTools (recall=1.0) et FinTech (recall=0.333). Le modèle détecte très bien les churns DevTools mais en rate deux tiers pour FinTech. Ce biais peut s'expliquer par une surreprésentation de DevTools dans les churns d'entraînement.

### Par pays

| Pays | n | Recall |
|---|---|---|
| AU | 5 | 1.000 |
| CA | 4 | 0.500 |
| DE | 5 | 0.000 |
| FR | 4 | 1.000 |
| IN | 11 | 0.600 |
| UK | 10 | 0.750 |
| US | 61 | 0.500 |

**Biais identifié** : recall=0.000 pour DE (Allemagne) — aucun churn détecté. Cependant, les effectifs sont très faibles (4-5 comptes par pays hors US), ce qui rend ces résultats peu fiables statistiquement. À surveiller avec plus de données.

---

## 7. Limites du modèle

- **Recall insuffisant** (0.556 < objectif 0.75) : le modèle rate encore 44% des churns
- **Absence de standardisation** : la Logistic Regression est sensible aux échelles. L'ajout d'un `StandardScaler` améliorerait les performances
- **Pas d'optimisation des hyperparamètres** : GridSearchCV ou RandomizedSearchCV n'ont pas encore été appliqués
- **Petits effectifs par pays** : l'analyse des biais par pays est peu fiable pour les pays hors US (n < 15)
- **Biais industrie** : le modèle sous-performe sur FinTech et HealthTech

---

## 8. Scores et seuils de risque

### Seuils retenus

| Niveau | Seuil | Comptes | Action recommandée |
|---|---|---|---|
| high | score ≥ 0.7 | 94 (18.8%) | Contact immédiat par le CSM |
| medium | 0.4 ≤ score < 0.7 | 184 (36.8%) | Surveillance et nurturing |
| low | score < 0.4 | 222 (44.4%) | Aucune action prioritaire |

**Justification des seuils** : le seuil 0.7 correspond à une confiance élevée dans la prédiction churn — au-delà, une action immédiate est justifiée. Le seuil 0.4 délimite la zone d'incertitude où une vigilance est recommandée sans action urgente. Ces seuils sont des seuils métier ajustables selon la capacité de l'équipe Customer Success.

---

## 9. Fichiers produits

| Fichier | Description |
|---|---|
| `outputs/models/churn_model.joblib` | Modèle Logistic Regression sauvegardé |
| `outputs/scores.csv` | Scores et niveaux de risque pour les 500 comptes |
| `outputs/feature_importances.png` | Graphique des 10 features les plus importantes |
| `src/train_model.py` | Script d'entraînement |
| `src/evaluate_model.py` | Script d'évaluation |
| `src/generate_scores.py` | Script de génération des scores |