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

## Sprint en cours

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
# Projet smartEngine - Groupe 9



## Contexte

Nous construisons smartEngine, un système de prédiction de churn pour RavenStack, un SaaS B2B.



Les données sont stockées dans /data/raw/.



## Conventions

- Scripts Python -> /src/

- Rapports -> /outputs/

- Ne jamais modifier /data/raw/

- Tous les rapports sont en français



## Sprint en cours

Sprint 1 - Découverte et mise en place

