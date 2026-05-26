**Groupe 9 · MSc2 Manager Data Marketing**  
Projet académique — 4 sprints · Méthodologie Scrum

---

## Présentation

**smartEngine** est un système de prédiction du churn client développé pour **RavenStack**, une plateforme SaaS B2B fictive. Le projet couvre l'ensemble de la chaîne data : exploration, nettoyage, modélisation, déploiement.

**Problème métier** : dans un modèle SaaS, chaque client qui résilie entraîne une perte de MRR (Monthly Recurring Revenue). smartEngine identifie les comptes à risque avant qu'ils ne partent, pour permettre aux équipes Customer Success d'agir en amont.

**Résultat final** : un dashboard Streamlit interactif qui affiche pour chaque compte client sa probabilité de churn, son segment d'action et une explication des facteurs de risque.

---

## Équipe

Marcus - Florian - Mehdi - Sacha

---

## Lancer le projet

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Générer la segmentation risque/valeur
python src/build_prioritization.py

# 3. Lancer le dashboard
streamlit run src/dashboard.py
```

> Les scripts de nettoyage et de modélisation (Sprints 2 et 3) s'exécutent dans l'ordre :
> `clean_data.py` → `build_features.py` → `build_analytics.py` → `train_model.py` → `evaluate_model.py` → `generate_scores.py`

---

## Dataset

5 fichiers CSV synthétiques RavenStack — stockés dans `data/raw/` — **ne jamais modifier**.

| Fichier | Contenu |
|---------|---------|
| `ravenstack_accounts.csv` | Informations sur les comptes clients |
| `ravenstack_subscriptions.csv` | Historique des abonnements |
| `ravenstack_feature_usage.csv` | Utilisation mensuelle des fonctionnalités |
| `ravenstack_support_tickets.csv` | Tickets de support |
| `ravenstack_churn_events.csv` | Événements de churn (variable cible) |

---

## Architecture du projet

```
smartengine-groupe-9/
│
├── .gemini/
│   └── agents/
│       ├── data-explorer.md       # Sprint 1 — exploration
│       ├── data-engineer.md       # Sprint 2 — nettoyage & transformation
│       ├── model-trainer.md       # Sprint 3 — modélisation
│       └── deployment-agent.md    # Sprint 4 — déploiement
│
├── data/
│   ├── raw/                       # CSV bruts (jamais modifiés)
│   └── processed/
│       └── analytics.csv          # Table analytique Sprint 2 (500 lignes × 33 colonnes)
│
├── docs/
│   ├── standups/                  # Comptes-rendus quotidiens
│   ├── dossier-conception.docx    # Dossier de conception sections 1 à 4
│   └── veille-outils.md           # Veille technologique Sprint 1
│
├── outputs/
│   ├── models/
│   │   └── churn_model.joblib     # Modèle sauvegardé (Logistic Regression)
│   ├── scores.csv                 # Scores de churn par compte (Sprint 3)
│   ├── priorisation.csv           # Segmentation risque/valeur (Sprint 4)
│   ├── recommandations.md         # Recommandations stratégiques (Sprint 4)
│   ├── rapport-nettoyage.md       # Rapport de nettoyage (Sprint 2)
│   ├── rapport-modele.md          # Rapport de modélisation (Sprint 3)
│   └── feature_importances.png    # Graphique feature importances
│
├── src/
│   ├── clean_data.py              # Nettoyage des données brutes
│   ├── build_features.py          # Feature engineering
│   ├── build_analytics.py         # Construction de la table analytique
│   ├── train_model.py             # Entraînement des 3 algorithmes
│   ├── evaluate_model.py          # Évaluation et analyse des biais
│   ├── generate_scores.py         # Génération des scores par compte
│   ├── build_prioritization.py    # Segmentation risque/valeur
│   └── dashboard.py               # Dashboard Streamlit 3 vues
│
├── GEMINI.md                      # Configuration des agents IA
├── requirements.txt               # Dépendances Python
└── README.md
```

---

## Résultats par sprint

### Sprint 1 — Exploration
- Dépôt GitHub initialisé, structure du projet mise en place
- Exploration des 5 CSV RavenStack, identification des variables clés
- Veille outils (Gemini CLI, scikit-learn, Streamlit, pandas)
- Agent `data-explorer.md` créé

### Sprint 2 — Traitement des données
- Nettoyage des 5 CSV (valeurs manquantes, doublons, types, outliers)
- Table analytique construite : **500 comptes × 33 variables**
- 15 variables comportementales créées (tendance d'usage, ratios, ancienneté)
- Agent `data-engineer.md` créé

### Sprint 3 — Modélisation
- 3 algorithmes comparés : Logistic Regression, Random Forest, XGBoost
- **Modèle retenu : Logistic Regression** (recall prioritisé — rater un churn coûte plus cher qu'une alerte à tort)
- Gestion du déséquilibre des classes : `class_weight='balanced'`
- Scores générés pour les 500 comptes avec 3 niveaux de risque (high / medium / low)
- Agent `model-trainer.md` créé

### Sprint 4 — Déploiement
- Segmentation risque/valeur : matrice 2×2 (score de churn × MRR)
- **22 comptes critiques** identifiés — 46 071 € de MRR menacé
- Dashboard Streamlit 3 vues déployé (portefeuille, priorisation, fiche compte)
- Recommandations stratégiques avec ROI estimé (~309 780 € net sur 12 mois)
- Agent `deployment-agent.md` créé

---

## Stack technique

| Outil | Usage |
|-------|-------|
| Python / pandas / numpy | Manipulation et analyse des données |
| scikit-learn | Modélisation ML (Logistic Regression, Random Forest) |
| XGBoost | 3e algorithme comparé |
| imbalanced-learn | Gestion du déséquilibre des classes |
| SHAP | Interprétabilité des prédictions individuelles |
| joblib | Sauvegarde du modèle |
| Streamlit | Dashboard interactif |
| Plotly | Visualisations interactives |
| Matplotlib / Seaborn | Graphiques d'évaluation du modèle |
| Gemini CLI | Orchestration d'agents IA |
| GitHub | Gestion du code et collaboration |

---

## Backlog

[Backlog smartEngine — Notion](https://www.notion.so/Backlog-Sprint-2-smartEngine-3207cefd735e8024928ddb5b5a5c5226?source=copy_link)
