# smartengine-groupe-9 - Prédiction de churn SaaS B2B

## Contexte du projet

Ce projet est réalisé dans le cadre du **MSc2 Manager Data Marketing – Kit 1 / Sprint 1**.

L’objectif est de concevoir **smartEngine**, un système de **prédiction du churn client** pour l’entreprise fictive **RavenStack**, une plateforme SaaS B2B de gestion de projets destinée aux équipes techniques.

Dans un modèle **SaaS (Software as a Service)**, les clients paient un abonnement mensuel ou annuel. Lorsqu’un client résilie son abonnement, cela crée une perte de revenus récurrents appelée **MRR (Monthly Recurring Revenue)**.

Le projet vise à développer un système capable d’identifier les clients à risque de churn afin d’aider les équipes **Customer Success** à intervenir en amont.

---

## Objectifs du projet

Les objectifs du projet smartEngine sont :

* analyser les données clients fournies par RavenStack
* identifier les signaux comportementaux précurseurs du churn
* construire un **score prédictif de churn**
* produire des analyses exploitables pour les équipes Customer Success
* préparer le déploiement d’un système de monitoring et d’alertes

---

## Dataset

Le projet utilise un dataset SaaS synthétique composé de **5 fichiers CSV interconnectés**.

| Fichier                          | Description                          |
| -------------------------------- | ------------------------------------ |
| `ravenstack_accounts.csv`        | Informations sur les comptes clients |
| `ravenstack_subscriptions.csv`   | Historique des abonnements           |
| `ravenstack_feature_usage.csv`   | Utilisation des fonctionnalités      |
| `ravenstack_support_tickets.csv` | Tickets de support                   |
| `ravenstack_churn_events.csv`    | Événements de churn                  |

Les données sont stockées dans :

```
data/raw/
```

Ces fichiers **ne doivent jamais être modifiés** et sont exclus du suivi Git via le fichier `.gitignore`.

---

## Stack technique

Le projet repose sur la stack suivante :

* **Gemini CLI** – orchestration d’agents IA depuis le terminal
* **Python / pandas** – manipulation et analyse des données
* **scikit-learn** – modélisation et machine learning
* **Streamlit** – création d’interfaces web pour visualiser les résultats
* **n8n** – automatisation de workflows
* **GitHub** – gestion du code et collaboration

---

## Organisation du projet

Le projet est organisé selon la structure suivante :

```
smartengine-groupe-9
│
├── .gemini/
│   └── agents/
│       └── data-explorer.md
│
├── data/
│   └── raw/
│       └── fichiers CSV RavenStack
│
├── docs/
│   ├── exploration-florian/
│   │   ├── notebooks/
│   │   └── decouverte-dataset.md
│   │
│   ├── brief-client.md
│   ├── dossier-conception.docx
│   └── veille-outils.md
│
├── outputs/
│
├── .gitignore
├── GEMINI.md
└── README.md
```

---

## Méthodologie de travail

Le projet est réalisé en équipe selon la méthodologie **Scrum**, avec plusieurs sprints :

| Sprint   | Objectif                                           |
| -------- | -------------------------------------------------- |
| Sprint 1 | Mise en place du projet et exploration des données |
| Sprint 2 | Nettoyage et préparation des données               |
| Sprint 3 | Modélisation du churn                              |
| Sprint 4 | Déploiement et dashboard                           |

Chaque membre de l’équipe travaille sur sa **branche Git personnelle**, puis les contributions sont fusionnées dans la branche `main`.

---

## Sprint 1 – Découverte du dataset

Lors du premier sprint, les principales tâches sont :

* mise en place du dépôt GitHub
* rédaction du brief client
* veille sur les outils de la stack
* création d’un agent IA d’exploration des données
* exploration du dataset RavenStack

L’agent `data-explorer` permet d’analyser automatiquement les fichiers CSV afin d’identifier les variables pertinentes pour la prédiction du churn.

---

## Auteurs

Projet réalisé par le **Groupe 9 – MSc2 Manager Data Marketing**.

Ce dépôt contient l’ensemble des livrables du projet smartEngine.

## Lien Backlog
https://www.notion.so/Backlog-Sprint-1-smartEngine-3207cefd735e8024928ddb5b5a5c5226?source=copy_link
