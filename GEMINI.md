# Projet smartEngine – Groupe 9

## Contexte

Nous développons **smartEngine**, un système de **prédiction du churn client** pour RavenStack, une entreprise SaaS B2B qui commercialise une plateforme de gestion de projets pour équipes techniques.

Le churn correspond à la **résiliation d’un abonnement par un client**. Dans un modèle SaaS, cela entraîne une perte de **MRR (Monthly Recurring Revenue)**.

L’objectif du projet est de :

* analyser les données clients fournies par RavenStack
* identifier les signaux comportementaux précurseurs du churn
* construire un **score prédictif de churn**
* produire des analyses exploitables par les équipes **Customer Success**
* préparer le déploiement d’un système d’alerte pour les comptes à risque

---

## Données

Les données du projet sont stockées dans :

```
data/raw/
```

Elles comprennent 5 fichiers CSV :

* `ravenstack_accounts.csv`
* `ravenstack_subscriptions.csv`
* `ravenstack_feature_usage.csv`
* `ravenstack_support_tickets.csv`
* `ravenstack_churn_events.csv`

⚠️ Les fichiers dans `data/raw/` sont des **données brutes** et **ne doivent jamais être modifiés**.

---

## Conventions du projet

* Les **scripts Python** sont placés dans :

```
src/
```

* Les **rapports générés par les agents** sont placés dans :

```
outputs/
```

* Les **documents du projet** sont stockés dans :

```
docs/
```

* Les **agents IA** sont stockés dans :

```
.gemini/agents/
```

* Tous les **rapports et analyses sont rédigés en français**.

---

## Exploration des données

Un agent IA nommé **data-explorer** est utilisé pour analyser les datasets.

Cet agent :

* explore les fichiers CSV dans `data/raw/`
* identifie les colonnes et types de données
* détecte les valeurs manquantes et incohérences
* produit une synthèse métier
* génère un notebook d’exploration

Les résultats sont enregistrés dans :

```
docs/exploration-florian/
```

---

## Sprint 1 terminé 

**Sprint 1 – Découverte et mise en place**

Objectifs :

* mise en place du dépôt GitHub
* structuration du projet
* rédaction du brief client
* veille sur les outils de la stack
* création d’un agent d’exploration des données
* exploration du dataset RavenStack

---

## Stack technique

Le projet utilise les outils suivants :

* **Gemini CLI** – orchestration d’agents IA
* **Python / pandas** – manipulation des données
* **scikit-learn** – machine learning
* **Streamlit** – création de dashboards
* **n8n** – automatisation de workflows
* **GitHub** – gestion du code et collaboration


## Conventions

- Scripts Python -> /src/

- Rapports -> /outputs/

- Ne jamais modifier /data/raw/

- Tous les rapports sont en français


## Sprint en cours

 Sprint 2 - Traitement des données

## Rôles Sprint 2
- Scrum Master : Marcus
- Product Owner : Florian
- Développeurs IA : Mehdi, Sacha

## Conventions
- Scripts Python -> /src/
- Rapports -> /outputs/
- Données transformées -> /data/processed/
- Ne jamais modifier /data/raw/
- Tous les rapports sont en français

## Ce qui a été fait au Sprint 1
- Dépôt GitHub structuré avec branches par membre
- Veille outils réalisée (docs/veille-outils.md)
- Brief client reformulé (docs/brief-client.md)
- Dataset exploré via Gemini CLI
- Agent d'exploration créé (.gemini/agents/data-explorer.md)
- Dossier de conception section 1 rédigé

## Fichiers importants
- Données brutes : /data/raw/ (ne jamais modifier)
- Données transformées : /data/processed/analytics.csv
- Scripts Python : /src/
- Rapports : /outputs/
- Agents : /.gemini/agents/

## Table analytique à produire
data/processed/analytics.csv
Une ligne par account_id avec toutes les variables utiles pour prédire le churn.

## Objectif du Sprint 2
Transformer les données brutes en une table analytique prête pour la modélisation. À la fin du sprint :
- Les 5 CSV sont nettoyés et documentés
- Une table analytique unique existe dans data/processed/analytics.csv
- Les features utiles pour prédire le churn sont créées et justifiées

## Étapes du Sprint 2
1. Nettoyage des données (valeurs manquantes, doublons, outliers, types)
2. Construction de la table analytique (jointure des 5 CSV, 1 ligne par account_id)
3. Feature engineering (variables comportementales, tendances, ratios)

## Les 5 fichiers CSV
- accounts.csv : données des comptes clients (secteur, taille, plan)
- subscriptions.csv : historique des abonnements
- feature_usage.csv : utilisation mensuelle des fonctionnalités
- support_tickets.csv : tickets de support
- churn_events.csv : dates et motifs de résiliation (variable cible)
``
## Sprint 2 terminé ✅
Sprint 2 – Traitement des données
Rôles :

- Scrum Master : Marcus
- Product Owner : Florian
- Développeurs IA : Mehdi, Sacha

Ce qui a été fait :

Nettoyage des 5 CSV documenté (outputs/rapport-nettoyage.md)
Table analytique construite : data/processed/analytics.csv (500 lignes x 33 colonnes)
Feature engineering : 15 variables comportementales créées et justifiées
Agent data-engineer.md créé (.gemini/agents/data-engineer.md)
Dossier de conception section 2 rédigé

## Sprint en cours
Sprint 3 – Modélisation prédictive

## Rôles Sprint 3

Scrum Master : Sacha
Product Owner : Florian
Développeurs IA : Marcus, Mehdi

## Objectif du Sprint 3
Transformer la table analytique en un modèle de scoring prédictif opérationnel. À la fin du sprint :

- Un modèle entraîné et sauvegardé existe dans outputs/models/churn_model.joblib
- Un fichier de scores existe dans outputs/scores.csv (500 comptes scorés)
- Un rapport de performance documenté existe dans outputs/rapport-modele.md

## Étapes du Sprint 3

1. Préparation des données pour la modélisation (split train/test, gestion du déséquilibre)
2. Entraînement de 3 algorithmes (Logistic Regression, Random Forest, XGBoost)
3. Évaluation et comparaison des modèles (matrice de confusion, recall, F1, AUC)
4. Interprétation et analyse des biais (feature importances, biais par sous-groupe)
5. Génération des scores et sauvegarde du modèle

## Résultats Sprint 3

Dataset : 500 comptes, 30 features, ratio churn 36/64
Modèle retenu : Logistic Regression (recall=0.556, F1=0.526, AUC=0.640)
Critère de sélection : recall maximal (rater un churn coûte plus cher qu'une alerte à tort)
94 comptes high risk, 184 medium, 222 low

Fichiers importants

Données brutes : /data/raw/ (ne jamais modifier)
Données transformées : /data/processed/analytics.csv
Modèle sauvegardé : /outputs/models/churn_model.joblib
Scores par compte : /outputs/scores.csv
Scripts Python : /src/
Rapports : /outputs/
Agents : /.gemini/agents/

Agents disponibles

.gemini/agents/data-explorer.md – exploration des données (Sprint 1)
.gemini/agents/data-engineer.md – nettoyage, transformation, préparation modélisation (Sprint 2 + enrichi Sprint 3)
.gemini/agents/model-trainer.md – entraînement, évaluation, scoring (Sprint 3)

Scripts disponibles

src/clean_data.py – nettoyage des données brutes
src/build_analytics.py – construction de la table analytique
src/build_features.py – feature engineering
src/train_model.py – entraînement des 3 modèles, sélection et sauvegarde
src/evaluate_model.py – métriques, matrice de confusion, feature importances, biais
src/generate_scores.py – génération des scores pour tous les comptes

Seuils de risque retenus

high : churn_score >= 0.7 → action immédiate CSM
medium : 0.4 <= churn_score < 0.7 → surveillance
low : churn_score < 0.4 → aucune action prioritaire

Les 5 fichiers CSV

accounts.csv : données des comptes clients (secteur, taille, plan)
subscriptions.csv : historique des abonnements
feature_usage.csv : utilisation mensuelle des fonctionnalités
support_tickets.csv : tickets de support
churn_events.csv : dates et motifs de résiliation (variable cible)

