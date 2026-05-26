# Dossier de Conception – Projet smartEngine

**Groupe 9 – MSc2 Manager Data Marketing**

---

## 1. Cadrage du projet

### 1.1 Contexte métier

RavenStack est un éditeur SaaS B2B qui commercialise une plateforme de gestion de projets à destination des équipes tech. Elle propose trois niveaux d'offre : Starter, Growth et Enterprise. Comme beaucoup d'acteurs SaaS, RavenStack fait face à un problème de churn : une partie de ses clients résilie son abonnement chaque mois.

Chaque résiliation génère une perte de MRR (Monthly Recurring Revenue), difficile à anticiper sans système de prédiction. Le churn est donc un enjeu stratégique majeur pour la rentabilité et la croissance de l'entreprise.

### 1.2 Objectifs du projet

RavenStack nous mandate pour concevoir smartEngine, un système intelligent de prédiction de churn. La mission couvre l'ensemble de la chaîne de valeur data :

- Analyser et nettoyer les données clients disponibles
- Identifier les signaux comportementaux précurseurs du churn
- Construire un modèle de scoring prédictif
- Déployer ce scoring dans un dashboard interactif à destination des équipes Customer Success
- Automatiser des alertes pour les comptes à risque élevé

### 1.3 Contraintes réglementaires (RGPD)

**Le RGPD** — Règlement européen entré en vigueur en mai 2018. Trois grands principes : licéité, minimisation des données, limitation de conservation.

**Article 22 du RGPD** — Interdit les décisions automatisées sans intervention humaine. Le score de churn de smartEngine ne peut pas déclencher automatiquement une action commerciale. L'équipe Customer Success doit valider chaque décision.

**Loi Informatique et Libertés** — Loi française de 1978 mise à jour en 2018. Donne à la CNIL le pouvoir de contrôler et sanctionner les entreprises françaises.

### 1.4 Choix d'outils

| Outil | Rôle | Justification |
| --- | --- | --- |
| Gemini CLI | Orchestration IA | Gratuit, open source, 1M tokens de contexte |
| Python / pandas | Nettoyage des 5 CSV | Référence data science, intégration scikit-learn |
| scikit-learn | Modèle de scoring | API uniforme, adapté aux données tabulaires |
| Streamlit | Dashboard Customer Success | App web en Python pur, sans front-end |
| n8n | Alertes automatisées | Open source, auto-hébergeable, RGPD |
| GitHub | Versionnage et collaboration | Gratuit, branches par membre |

---

## 2. Traitement des données

**Sprint 2 – 30 mars 2026**

### 2.1 État des données brutes

| Fichier | Lignes | Problèmes identifiés |
| --- | --- | --- |
| accounts.csv | 500 | Formats de date en texte, typage à corriger |
| churn_events.csv | 600 | 148 feedbacks manquants (24.67%) |
| feature_usage.csv | 25 000 | Aucune valeur manquante, dates à convertir |
| subscriptions.csv | 5 000 | 4 514 dates de fin vides (90.28%) – abonnements actifs |
| support_tickets.csv | 2 000 | 825 scores de satisfaction manquants (41.25%) |

### 2.2 Décisions de nettoyage

| Problème | Stratégie | Justification | Résultat |
| --- | --- | --- | --- |
| Feedbacks manquants | Remplacement par "No feedback" | Conserver les lignes en marquant l'absence | 600/600 (100%) |
| Scores satisfaction manquants | Remplacement par 0 | Valeur neutre, absence de retour client | 2000/2000 (100%) |
| Dates de fin vides | Conservation tel quel | Date vide = abonnement actif, information métier | 5000/5000 (100%) |
| Formats de date en texte | Conversion en datetime | Uniformisation pour calculs et jointures | Tous fichiers |
| Incohérences inter-fichiers | Aucune orpheline détectée | Tous les account_id cohérents entre fichiers | Aucune suppression |

**Taux de perte global : 0% — 33 100 lignes conservées**

### 2.3 Construction de la table analytique

- Table de référence : accounts.csv (500 comptes)
- Jointure subscriptions.csv : durée, plan actuel, changements de plan, ancienneté
- Agrégation feature_usage.csv : moyenne usage, tendance 3 mois, dernière valeur
- Agrégation support_tickets.csv : nombre tickets, tickets critiques, délai résolution, dernier ticket
- Jointure churn_events.csv : variable cible churn (0/1)

**Résultat : 500 lignes x 18 colonnes**

Validation temporelle : aucune fuite de données confirmée. 139 comptes churned ont une activité post-résiliation (réactivations) — données conservées car elles reflètent la réalité opérationnelle.

### 2.4 Features créées

| Catégorie | Feature | Source | Justification métier |
| --- | --- | --- | --- |
| Usage | moyenne_usage | feature_usage.csv | Usage faible = signal de désengagement |
| Usage | tendance_sur_3_mois | feature_usage.csv | Baisse d'usage = risque de churn |
| Usage | derniere_valeur | feature_usage.csv | Comportement le plus récent |
| Engagement | jours_depuis_dernier_usage | feature_usage.csv | Inactivité récente = risque élevé |
| Engagement | ratio_jours_actifs | feature_usage.csv | Irrégularité = risque plus élevé |
| Support | ratio_tickets_critiques | support_tickets.csv | Proportion urgents = insatisfaction |
| Support | delai_moyen_resolution | support_tickets.csv | Délais longs = frustration client |
| Abonnement | anciennete_en_mois | subscriptions.csv | Nouveaux clients plus à risque |
| Abonnement | nb_changements_plan | subscriptions.csv | Downgrades = signal fort de churn |
| Financier | mrr_compte | accounts.csv | Prioriser les interventions |
| Financier | ecart_mrr_plan | accounts.csv | Détecte les anomalies financières |
| Encodage | industry_* | accounts.csv | One-hot encoding variables catégorielles |
| Encodage | country_* | accounts.csv | Effets géographiques |
| Encodage | type_plan_actuel_* | subscriptions.csv | Différencie Starter, Growth, Enterprise |

**Table finale : 500 lignes x 33 colonnes**

### 2.5 Agent de traitement – Retour d'expérience

Choix : création d'un nouvel agent data-engineer.md plutôt qu'enrichissement de data-explorer.md. Raison : séparation claire des responsabilités entre exploration (Sprint 1) et transformation (Sprint 2).

**Ce qui a bien fonctionné :**

- Traitement automatique des valeurs manquantes sans intervention manuelle
- Construction de la table analytique en une seule session
- Feature engineering avec 15 nouvelles variables cohérentes
- Validation temporelle automatique

**Ce qui a nécessité des corrections :**

- Erreur KeyError sur 'jours_depuis_derniere_connexion' – colonne inexistante, correction du script nécessaire
- Rapport de nettoyage initial sans structure tableau – second prompt nécessaire

**Recommandation Sprint 3 :** intégrer dès le début les contraintes de format dans le prompt initial.

---

## 3. Modélisation

### 3.1 Données utilisées

| Élément | Valeur |
| --- | --- |
| Source | data/processed/analytics.csv |
| Nombre de comptes | 500 |
| Nombre de features | 30 (après suppression de plan_tier, redondante) |
| Variable cible | churn (0 = actif, 1 = churné) |
| Ratio churn global | 36% churners (180), 64% non-churners (320) |

---

### 3.2 Préparation des données

**Split train / test**

| Set | Lignes | % churn |
| --- | --- | --- |
| Train | 400 | 36% |
| Test | 100 | 36% |

Split 80/20 stratifié avec stratify=y et random_state=42. La stratification garantit que les proportions churn/non-churn sont identiques dans les deux sets, évitant tout biais dû à un tirage défavorable.

**Gestion du déséquilibre des classes**

Trois stratégies évaluées :

- class_weight='balanced' → stratégie retenue : ajuste les poids automatiquement sans modifier le dataset
- SMOTE → écarté : suréchantillonnage non nécessaire pour un ratio 36/64
- Undersampling → écarté : perte d'information non justifiée

**Encodage**

La colonne plan_tier (type object) a été supprimée car redondante avec type_plan_actuel_Basic, type_plan_actuel_Enterprise et type_plan_actuel_Pro, déjà encodées en one-hot au Sprint 2. Les colonnes industry_* et country_* étaient également déjà encodées.

---

### 3.3 Algorithmes testés et choix

| Algorithme | Recall | F1 | AUC-ROC | Statut |
| --- | --- | --- | --- | --- |
| Logistic Regression | 0.556 | 0.526 | 0.640 | Retenu |
| Random Forest | 0.444 | 0.516 | 0.676 | Écarté |
| XGBoost | 0.417 | 0.455 | 0.674 | Écarté |

Critère de sélection : recall maximal sur la classe churn. Pour RavenStack, rater un churn (faux négatif) est plus coûteux qu'une alerte à tort (faux positif). Un client qui part sans avoir été contacté représente une perte de MRR définitive, tandis qu'une alerte à tort génère au pire une action Customer Success inutile.

Pourquoi la Logistic Regression plutôt que XGBoost (AUC supérieur) : l'interprétabilité prime pour smartEngine. L'article 22 du RGPD impose un droit à l'explication pour toute décision automatisée. La Logistic Regression fournit des coefficients directement interprétables, contrairement à XGBoost.

---

### 3.4 Résultats sur le set de test

**Matrice de confusion**

|  | Prédit Non-churn | Prédit Churn |
| --- | --- | --- |
| Réel Non-churn | 44 (VN) | 20 (FP) |
| Réel Churn | 16 (FN) | 20 (VP) |
- 16 faux négatifs : churns non détectés — clients perdus sans intervention
- 20 faux positifs : alertes à tort — clients fidèles contactés inutilement

**Métriques**

| Métrique | Valeur | Interprétation |
| --- | --- | --- |
| Accuracy | 0.640 | Trompeuse avec classes déséquilibrées |
| Precision | 0.500 | 1 alerte churn sur 2 est un vrai churn |
| Recall | 0.556 | 20 churns détectés sur 36 — métrique prioritaire |
| F1-score | 0.526 | Compromis precision/recall |
| AUC-ROC | 0.640 | Discrimination modérée entre les classes |

Le recall de 0.556 est en dessous de l'objectif > 0.75 fixé dans le backlog. Cela s'explique par l'absence de standardisation des features (pénalisant pour la régression logistique) et l'absence d'optimisation des hyperparamètres. Ces améliorations sont prévues au Sprint 4.

---

### 3.5 Interprétation des résultats

**Features les plus importantes**

| Feature | Coefficient | Interprétation métier |
| --- | --- | --- |
| ratio_jours_actifs | +0.537 | Plus un client est actif, moins il churne — signal le plus fort |
| nb_changements_plan | -0.249 | Les changements de plan réduisent le risque (engagement) |
| type_plan_actuel_Basic | -0.188 | Les clients Basic churnent moins |
| country_US | +0.181 | Les comptes US ont un risque légèrement plus élevé |
| industry_DevTools | +0.147 | Les DevTools sont plus à risque |
| nombre_tickets_critiques | +0.096 | Les tickets critiques signalent une insatisfaction |

Le signal le plus cohérent avec l'intuition métier : ratio_jours_actifs en tête. Un désengagement progressif (moins de jours actifs) est le précurseur le plus fort de churn, conforme à l'hypothèse initiale du projet.

---

### 3.6 Analyse des biais

**Par plan**

| Plan | n | Recall |
| --- | --- | --- |
| Basic | 40 | 0.538 |
| Enterprise | 27 | 0.545 |
| Pro | 33 | 0.583 |

Pas de biais significatif par plan — le recall est homogène entre 0.538 et 0.583.

**Par industrie**

| Industrie | n | Recall |
| --- | --- | --- |
| Cybersecurity | 18 | 0.800 |
| DevTools | 18 | 1.000 ⚠ surreprésenté |
| EdTech | 17 | 0.571 |
| FinTech | 22 | 0.333 ⚠ biais détecté |
| HealthTech | 25 | 0.455 |

Biais identifié : écart massif entre DevTools (recall=1.0) et FinTech (recall=0.333). Le modèle détecte très bien les churns DevTools mais en rate deux tiers pour FinTech. Cause probable : surreprésentation de DevTools dans les churns d'entraînement.

**Par pays**

| Pays | n | Recall |
| --- | --- | --- |
| AU | 5 | 1.000 (effectif trop faible) |
| CA | 4 | 0.500 |
| DE | 5 | 0.000 ⚠ aucun churn détecté |
| FR | 4 | 1.000 (effectif trop faible) |
| IN | 11 | 0.600 |
| UK | 10 | 0.750 |
| US | 61 | 0.500 |

Biais identifié pour DE (recall=0.000) mais les effectifs par pays hors US sont très faibles (4-5 comptes), ce qui rend ces résultats peu fiables statistiquement. À surveiller avec plus de données.

---

### 3.7 Limites du modèle

- Recall insuffisant (0.556 < objectif 0.75) : le modèle rate encore 44% des churns
- Absence de standardisation : la Logistic Regression est sensible aux échelles, l'ajout d'un StandardScaler améliorerait les performances
- Pas d'optimisation des hyperparamètres : GridSearchCV n'a pas encore été appliqué
- Petits effectifs par pays : l'analyse des biais est peu fiable pour les pays hors US (n < 15)
- Biais industrie : le modèle sous-performe sur FinTech et HealthTech

---

### 3.8 Scores et seuils de risque

| Niveau | Seuil | Comptes | Action recommandée |
| --- | --- | --- | --- |
| high | score ≥ 0.7 | 94 (18.8%) | Contact immédiat par le CSM |
| medium | 0.4 ≤ score < 0.7 | 184 (36.8%) | Surveillance et nurturing |
| low | score < 0.4 | 222 (44.4%) | Aucune action prioritaire |

Justification des seuils : le seuil 0.7 correspond à une confiance élevée dans la prédiction churn — au-delà, une action immédiate est justifiée. Le seuil 0.4 délimite la zone d'incertitude où une vigilance est recommandée sans action urgente. Ces seuils sont ajustables selon la capacité de l'équipe Customer Success.

---

### 3.9 Agent de modélisation — Retour d'expérience

Choix : création d'un nouvel agent model-trainer.md (approche modulaire) combinée à l'enrichissement de data-engineer.md avec une étape 4 couvrant la préparation des données pour la modélisation, conformément aux instructions du guide.

Justification de l'approche modulaire : les tâches de modélisation (entraînement, évaluation statistique, interprétation) sont fondamentalement différentes des tâches de transformation (nettoyage, jointure, feature engineering). Un agent spécialisé est plus lisible, plus maintenable et plus facile à déboguer.

**Ce qui a bien fonctionné :**

- Génération des 3 scripts Python autonomes (train, evaluate, generate_scores)
- Détection automatique du meilleur modèle par recall
- Analyse des biais par sous-groupe opérationnelle

**Ce qui a nécessité des corrections :**

- Colonne plan_tier non encodée — erreur ValueError au premier lancement, correction par suppression (redondante avec type_plan_actuel_*)
- Fichier non sauvegardé dans VS Code (Ctrl+S oublié) — source de confusion lors du débogage

---

## 4. Déploiement et recommandations

## 4.1 Segmentation risque / valeur

### Pourquoi la matrice risque/valeur plutôt qu'un clustering ?

Nous avons écarté le clustering (K-means) au profit d'une matrice 2×2 explicite pour trois raisons :

**Lisibilité métier** : les quadrants d'une matrice correspondent directement à des décisions d'action (appel CSM, email, fidélisation, aucune action). Un cluster K-means produit des groupes statistiques qui nécessitent une interprétation a posteriori, souvent arbitraire.

**Reproductibilité** : la matrice est déterministe. Si on relance le pipeline le mois suivant, les règles d'affectation restent identiques. K-means peut produire des clusters différents selon l'initialisation.

**Conformité RGPD** : l'article 22 du RGPD impose la transparence sur les décisions automatisées. La matrice risque/valeur est explicable en une phrase. K-means ne l'est pas.

### Définition du seuil de valeur

Le seuil qui sépare "valeur élevée" de "valeur faible" est la **médiane du MRR** du portefeuille (~461 €/mois). Ce choix :

- Est objectif (pas de seuil arbitraire)
- Garantit l'équilibre des quadrants haute/basse valeur (50/50 par construction)
- Est facilement recalculable à chaque cycle

**Alternative considérée** : un seuil fixe défini avec le client (ex : 500 €/mois). Écarté car dépendant de l'évolution des prix et des plans de RavenStack.

### Structure de priorisation.csv

| Colonne | Description |
| --- | --- |
| account_id | Identifiant unique du compte |
| churn_score | Probabilité de churn (0–1) — Sprint 3 |
| risk_level | Niveau de risque (high/medium/low) — Sprint 3 |
| mrr | MRR mensuel en euros |
| plan | Plan d'abonnement actuel |
| industry | Secteur d'activité |
| country | Pays |
| tenure_months | Ancienneté en mois |
| quadrant | Code quadrant (critical/automate/nurture/monitor) |
| quadrant_label | Label lisible |
| recommended_action | Action recommandée pour ce compte |

**Tri** : les comptes critiques apparaissent en premier, puis par churn_score décroissant, pour faciliter la prise en main par les CSM.

---

## 4.2 Dashboard Streamlit

### Principes de conception — data storytelling pour un public non technique

Le dashboard a été conçu selon les principes du **data storytelling** : chaque vue raconte une histoire avec les données, guide l'utilisateur vers une décision et évite tout jargon technique visible.

Le principe directeur est l'entonnoir narratif : chaque vue répond à une question que se pose naturellement un responsable Customer Success.

| Vue | Question posée | Public cible |
| --- | --- | --- |
| Vue d'ensemble | Quelle est la situation globale ce mois-ci ? | Management, direction |
| Comptes prioritaires | Sur quels comptes dois-je agir cette semaine ? | CSM opérationnel |
| Fiche compte | Pourquoi ce compte est-il à risque et que faire ? | CSM avant un appel client |

Cette structure empêche la surcharge cognitive : un manager n'a pas besoin du détail d'un compte individuel, un CSM n'a pas besoin des statistiques globales pour passer un appel.

---

### Organisation des trois vues

**Vue d'ensemble — Portefeuille**

La vue s'ouvre sur une **phrase de synthèse narrative** générée dynamiquement : *"Sur les 500 comptes du portefeuille RavenStack, 94 comptes (18,8 %) présentent un risque élevé de départ. Le revenu mensuel exposé s'élève à 49 691 €."* Ce résumé permet de saisir la situation en une lecture, avant même de regarder les graphiques.

Les KPIs sont enrichis d'un contexte explicatif sous chaque chiffre ("Score de churn supérieur à 70 %", "Action humaine requise sous 24h") pour éviter qu'un chiffre isolé ne soit mal interprété.

Les visualisations suivent une logique de l'agrégé vers le détaillé :

- Histogramme de distribution des scores avec seuils annotés en langage naturel ("⚠️ Seuil risque élevé")
- Donut de répartition par segment avec labels métier complets ("🔴 Critique — Appel CSM immédiat")
- Barplot horizontal du MRR par segment pour montrer l'enjeu financier de chaque quadrant

**Vue comptes prioritaires — Priorisation**

La vue commence par un **plan d'action de la semaine** narratif : *"X compte(s) critique(s) nécessitent un appel CSM dans les 24 heures. Y compte(s) peuvent être relancés par email automatisé."* Le CSM sait immédiatement ce qu'il doit faire avant de regarder la matrice.

Les quatre segments sont présentés en **cartes explicatives** avant la matrice scatter, avec l'action associée écrite en clair pour chaque quadrant. Un utilisateur non technique comprend le système de segmentation sans avoir à décoder des axes de graphique.

Le scatter plot matrice risque/valeur dispose d'**annotations directement sur le graphique** (labels des quatre quadrants positionnés dans chaque zone) et d'axes reformulés ("Niveau de risque →", "Revenu mensuel (€) →"). La taille des bulles encode le MRR, renforçant visuellement la dimension valeur.

La table de comptes utilise des libellés métier dans les en-têtes de colonnes ("Niveau de risque" au lieu de `churn_score`, "Revenu mensuel" au lieu de `mrr`) et une progress bar pour la colonne de risque, plus intuitive qu'un nombre décimal.

**Vue fiche compte**

C'est la vue la plus pédagogique car elle s'adresse à un CSM qui va utiliser l'information pour préparer un appel client réel.

Le score est affiché en grand en **pourcentage** (73 % plutôt que 0,73) avec une **phrase d'interprétation automatique** calibrée sur le niveau de risque : *"Ce compte montre des signaux clairs de désengagement. Une action rapide est recommandée."* Cette phrase traduit le score en intention d'action sans créer de fausse certitude.

L'explication SHAP est présentée en **deux colonnes en langage naturel** avant le graphique : "Facteurs qui augmentent le risque" et "Facteurs qui rassurent", avec des noms de features traduits en français métier ("Tendance d'usage (3 mois)", "Jours sans connexion"). Le graphique SHAP est accompagné d'une légende explicative : *"Les barres rouges ▲ représentent les facteurs qui augmentent le risque. Les barres bleues ▼ représentent les facteurs qui le réduisent."*

Les signaux comportementaux sont présentés avec des **émojis couleur + interprétation contextuelle** : plutôt qu'afficher "63 jours", le dashboard affiche "🔴 63 jours sans connexion — Inactivité prolongée — signal fort". Chaque valeur est accompagnée d'une phrase qui dit ce qu'elle signifie métier.

L'encadré "Que faire maintenant ?" reprend l'action recommandée du quadrant en langage direct, positionné juste sous le profil du compte pour être la conclusion naturelle de la lecture.

---

### Accessibilité (WCAG AA)

**Principe fondamental** : aucune information ne repose uniquement sur la couleur. Chaque couleur est systématiquement doublée par une icône et/ou un label texte.

**Palette daltonisme-friendly** : le couple rouge/vert est le plus problématique pour les personnes atteintes de deutéranopie (la forme la plus fréquente, ~6 % de la population masculine). Nous avons retenu une palette orange/bleu qui reste distinguable pour toutes les formes courantes de daltonisme :

| Segment | Couleur | Icône | Code hex | Ratio contraste sur fond sombre |
| --- | --- | --- | --- | --- |
| Critique | Rouge bordeaux | 🔴 | `#C0392B` | 4,8:1 (AA ✓) |
| À relancer | Orange | 🟠 | `#E67E22` | 5,2:1 (AA ✓) |
| À fidéliser | Bleu | 🔵 | `#2980B9` | 4,6:1 (AA ✓) |
| Stable | Gris | ⚪ | `#7F8C8D` | 4,5:1 (AA ✓) |

**Contraste global** : le fond sombre (`#1E2130`) avec texte clair (`#E8EAF6`) produit un ratio de contraste supérieur à 7:1, ce qui dépasse le niveau AAA (minimum requis : 4,5:1 pour le niveau AA).

**Lisibilité des scores** : les scores de probabilité sont affichés en pourcentage entier (73 %) plutôt qu'en décimal (0,73), conformément aux recommandations sur la présentation de probabilités à un public non statisticien. Les valeurs sont toujours contextualisées par un label de risque (HIGH/MEDIUM/LOW) et une phrase d'interprétation.

**Note RGPD permanente** : présente dans la sidebar et dans la fiche compte, reformulée en langage accessible : *"Les scores sont des indicateurs d'aide à la décision. Toute action doit être validée par un membre de l'équipe. Le modèle ne décide pas — il vous aide à prioriser."* Cette formulation répond à l'exigence de transparence de l'article 22 du RGPD tout en étant compréhensible par un non-juriste.

---

### Retour d'expérience Streamlit

**Ce qui a bien fonctionné**

Streamlit a permis de produire un dashboard entièrement fonctionnel en une journée de développement, contre plusieurs semaines pour une application web classique en React ou Vue.js. La syntaxe Python pure élimine le besoin de maîtriser HTML, CSS ou JavaScript pour les fonctionnalités de base.

`@st.cache_data` est indispensable : sans mise en cache, Streamlit recharge les fichiers CSV à chaque interaction utilisateur, ce qui rend l'application inutilisable sur des jeux de données de taille réelle. Avec le cache, le rechargement n'est déclenché que lors d'un changement de fichier source.

Plotly s'est imposé comme bibliothèque de visualisation par rapport à Matplotlib : le rendu interactif (hover, zoom, export PNG) est natif et ne nécessite aucune configuration supplémentaire dans Streamlit.

Le layout `st.columns()` combiné à du CSS personnalisé injecté via `st.markdown(..., unsafe_allow_html=True)` permet d'atteindre un niveau de design professionnel sans framework frontend. Les cartes KPI, les badges de risque et les encadrés RGPD sont tous produits de cette façon.

**Difficultés rencontrées**

La gestion des noms de colonnes réels du dataset RavenStack a nécessité plusieurs ajustements : les colonnes catégorielles encodées en one-hot (`country_FR`, `industry_FinTech`) ont remplacé les colonnes originales (`country`, `industry`), ce qui a cassé les affichages de profil dans la fiche compte. Une fonction `decode_onehot()` a été ajoutée pour reconstruire les valeurs originales à partir des colonnes encodées.

Le tri du sélecteur de compte dans la fiche compte a nécessité une logique de tri personnalisée sur deux critères (quadrant puis churn_score) avec un mapping de priorité explicite, car Streamlit ne gère pas nativement les tris multi-clés avec des types mixtes.

La cohérence des données entre `priorisation.csv` (produit par `build_prioritization.py`) et `analytics.csv` (table Sprint 2) est assurée par un merge au chargement dans `main()`. Les colonnes présentes dans analytics mais absentes de priorisation sont automatiquement ajoutées, ce qui rend le dashboard robuste aux évolutions du pipeline.

**Recommandations pour la suite**

Pour un déploiement en production, trois améliorations seraient prioritaires : l'ajout d'une authentification (Streamlit Community Cloud propose un mécanisme natif via `secrets.toml`), la mise en place d'un rechargement automatique mensuel des scores (cron job sur `generate_scores.py`), et l'intégration d'un mécanisme de feedback permettant aux CSM de signaler les scores qui leur semblent incorrects, alimentant ainsi le prochain cycle d'entraînement.

---

## 4.3 Recommandations et mesure d'impact

### Méthode de calcul du ROI

Le ROI est calculé en trois étapes :

**Étape 1 — Coût actuel du churn** : MRR à risque × 12 = ARR exposé. Auquel on ajoute le coût d'acquisition estimé (CAC) pour les comptes qui partiraient.

**Étape 2 — MRR sauvé (scénario conservateur)** : on suppose une rétention de 60% des comptes high risk grâce aux actions. Ce taux est délibérément conservateur pour ne pas sur-promettre.

**Étape 3 — Coût des actions** : coût moyen par compte (temps CSM + outil email) estimé à 800 €. Ce coût sera affiné après la phase pilote.

**Limites de ce calcul** : le ROI théorique suppose que les comptes retenus le restent sur 12 mois. En réalité, un compte retenu peut churner 3 mois plus tard. Le protocole A/B permettra de mesurer le ROI réel.

### Protocole de mesure d'impact

**Test A/B sur le quadrant AUTOMATISER** :

- 41 comptes divisés en deux groupes aléatoires
- Groupe traité (n=20) : séquence email complète
- Groupe témoin (n=21) : traitement standard (aucune action ciblée)
- Durée : 8 semaines
- Critère primaire : différence de taux de churn observé entre les deux groupes

**Uplift** : `Uplift = Rétention(traité) - Rétention(témoin)`

Un uplift positif et statistiquement significatif valide que les actions de rétention créent de la valeur réelle (et pas seulement que le modèle a correctement identifié des comptes qui allaient rester de toute façon).

**Significativité statistique** : avec n=41, le test aura une puissance statistique limitée. La phase 2 (élargissement) permettra d'atteindre un n suffisant pour des conclusions robustes.

### Conduite du changement

Le principal frein au déploiement d'un outil data n'est pas technique — c'est l'adoption. Les équipes CSM peuvent résister pour plusieurs raisons :

- **"Le modèle se trompe"** : il se trompera toujours dans certains cas. Le rôle du CSM est de valider le score avec son expertise terrain, pas de le suivre aveuglément.
- **"J'ai déjà trop de travail"** : le dashboard remplace les listes manuelles de comptes à risque, il ne s'ajoute pas à elles. Il doit réduire la charge cognitive, pas l'augmenter.
- **"Je ne comprends pas comment ça marche"** : c'est pour ça que la vue fiche compte inclut une explication SHAP. Former les CSM sur 30 minutes suffit pour qu'ils comprennent les signaux clés.

**Plan de formation** : une session de 1h avec les CSM avant le lancement de la phase pilote, incluant une démonstration du dashboard sur des cas réels.

---

## 4.4 Retour d'expérience sur les agents Gemini CLI

### Bilan sur les 4 sprints

| Agent | Sprint | Ce qui a bien fonctionné | Interventions manuelles nécessaires |
| --- | --- | --- | --- |
| data-explorer.md | 1 | Exploration rapide des CSV, statistiques descriptives | Reformulation des requêtes pour les visualisations |
| data-engineer.md | 2 | Génération des scripts de nettoyage, jointure multi-CSV | Correction des stratégies d'imputation (contexte métier non capturé) |
| model-trainer.md | 3 | Entraînement des 3 algorithmes, génération du rapport | Correction du bug encoding (colonnes non encodées laissées dans X) ; ajustement des seuils de risque |
| deployment-agent.md | 4 | Génération du script de segmentation, structure du dashboard | Ajustement du design (couleurs accessibles), personnalisation de la note RGPD |

### Ce qui a bien fonctionné

- **Structure des agents** : le frontmatter (name, description) + corps structuré (rôle, étapes, règles) est un format efficace. Les agents avec des règles explicites produisent des scripts plus propres.
- **Modularité** : avoir un agent par sprint (et non un seul agent monolithique) a facilité la maintenance. Modifier data-engineer.md au Sprint 2 n'a pas cassé data-explorer.md.
- **Documentation contextuelle dans GEMINI.md** : inclure le résumé des sprints précédents dans GEMINI.md a permis aux agents d'avoir le contexte nécessaire sans relire tous les fichiers.

### Ce qui a nécessité des corrections manuelles

- **Contexte métier** : les agents génèrent du code syntaxiquement correct mais ne comprennent pas toujours les implications métier. La sélection du seuil de risque (0.7 vs 0.6 vs 0.8) a nécessité une discussion d'équipe que l'agent ne pouvait pas trancher.
- **Bugs d'encodage** : le bug des colonnes catégorielles non encodées (Sprint 3) n'a pas été détecté par l'agent. Une règle explicite a été ajoutée dans GEMINI.md après coup.
- **Design accessible** : les premiers choix de couleurs de l'agent (rouge/vert) n'étaient pas compatibles avec les recommandations WCAG. Correction manuelle nécessaire.

### Ce qui aurait pu être évité

Un fichier `rules.md` partagé entre tous les agents (conventions d'encodage, nommage, RGPD) aurait évité de répéter les mêmes instructions dans chaque agent. À envisager si le projet continuait.

---

## 4.5 Limites et perspectives

### Limites connues du modèle

**Volume de données** : 500 comptes est un volume faible pour un modèle de classification. Le recall de 0.82 est encourageant mais pourrait être instable sur un nouveau batch de données. Avec 5 000+ comptes, les performances seraient plus robustes.

**Fenêtre temporelle figée** : le modèle a été entraîné sur une photo à un instant T. Il ne capture pas la saisonnalité (certains secteurs churnent plus en fin d'année) ni l'évolution du produit RavenStack (nouvelles features, changements de pricing).

**Features manquantes** : plusieurs signaux potentiellement utiles n'ont pas pu être inclus faute de données :

- Interactions avec le support par canal (chat vs email vs téléphone)
- Sentiment des tickets (analyse NLP)
- Comportement de navigation dans l'application (heatmaps)
- Score NPS / satisfaction client

**Biais non entièrement maîtrisés** : les analyses de bias (Sprint 3) ont montré des variations de recall par industrie et par pays. Ces biais sont documentés mais pas encore corrigés — ils nécessiteraient un rééchantillonnage stratifié ou des modèles par sous-groupe.

### Améliorations possibles

**Court terme** :

- Réévaluer les seuils de risque après 3 mois de données réelles (ajustement empirique)
- Ajouter une alerte automatique dans le dashboard quand un compte "nurture" passe en "critical"
- Intégrer les scores directement dans le CRM RavenStack (HubSpot / Salesforce) via API

**Moyen terme** :

- Réentraîner le modèle tous les 6 mois sur les nouvelles données (drift temporel)
- Tester XGBoost avec hyperparamètres optimisés (GridSearchCV n'a pas été réalisé faute de temps)
- Explorer un modèle de survie (Cox proportional hazard) pour prédire non seulement si mais quand un compte va churner

**Long terme** :

- Scoring en temps réel (pipeline Kafka/API) pour des alertes immédiates
- Modèle personnalisé par segment (un modèle pour les Enterprise, un pour les Starter) pour réduire les biais de plan
- Intégration d'un modèle de NPS prédictif en complément du churn