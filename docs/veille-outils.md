# Veille des outils - Project smartengine

**Projet :** smartengine - Prédicition de churn pour RavenStack
**Sprint :** 1 - Décourverte et mise en place
**Fichier :** docs/veille-outils.md

---

## 1.Gemini CLI

### Présentation
Gemini CLI est un agent IA en open source développé par Google. Sa première date de lancement est en juin 2025. Gemini CLI permet d'intéragir avec le modèle de Gemini directement à partir du terminal, sans passer par une interface graphique. Il utilise la méthode de la boucle ReAct pour raisonner, planifier et éxecuter des actions sur les fichiers et le système local.

### Rôle dans le projet
Le rôle de Gemini CLI c'est d'être l'outil d'orchestration central du projet smartengine. Il lit les fichiers `.md` que nous rédigeons, génère le code Python correspondant, l'exécute et produit les résultats. Nous ne codons pas nous-mêmes : nous dirigeaons l'agent. Le fichier `GEMINI.md` à la racine du dépôt lui donne le contexte permanent du projet (conventions, fichiers à ne pas toucher, sprint en cours)
- Gratuit avec un compte Google (60 requêtes/minute, 1 000/jour)
- Open source (licence Apache 2.0), auditable et modifiable
- Fenêtre de contexte de 1 million de tokens : peut analyser des bases de code entières
- Outils intégrés : lecture/écriture de fichiers, exécution de commandes shell, recherche web
- Lit automatiquement le fichier `GEMINI.md` au démarrage pour conserver le contexte du projet
- Compatible avec VS Code via Gemini Code Assist

### Limites
- Nécessite une connexion internet permanente (le traitement IA se fait sur les serveurs de Google)
- Aucune mémoire entre deux sessions sans le fichier GEMINI.md
- Courbe d'apprentissage pour bien rédiger des instructions efficaces (prompts)
- Les quotas gratuits peuvent être atteints sur des projets intensifs

### Alternatives
- **Claude Code** (Anthropic) : concurrent direct, même approche d'agent terminal
- **GitHub Copilot CLI** : IA dans le terminal, orienté assistance à la commande
- **Cursor** : IDE avec IA intégrée, approche différente (interface graphique)
- **OpenAI Codex CLI** : agent terminal basé sur les modèles OpenAI

### Sources
- https://geminicli.com
- https://github.com/google-gemini/gemini-cli
- https://developers.google.com/gemini-code-assist/docs/gemini-cli

---

## 2. Python / pandas

### Présentation
Python est le langage de programmation de référence en data science, créé en 1991. pandas est une bibliothèque open source construite par-dessus Python, créée en 2008 par Wes McKinney. Son nom vient de l'expression « Panel Data ». Elle fournit des structures de données (DataFrame, Series) et des outils pour charger, nettoyer, transformer et analyser des données tabulaires.

### Rôle dans le projet
Python est le langage dans lequel tous les scripts du projet seront écrits (dans `/src/`). pandas sera utilisé pour charger les 5 fichiers CSV de RavenStack, nettoyer les données manquantes ou incohérentes, fusionner les tables entre elles, et préparer les variables pour le modèle de machine learning.

### Avantages
- Syntaxe simple et lisible, très accessible pour les non-développeurs
- Lit nativement les fichiers CSV, Excel, JSON, SQL
- Méthodes intégrées pour gérer les valeurs manquantes, les doublons, les fusions de tables
- S'intègre parfaitement avec scikit-learn, matplotlib et NumPy
- Communauté immense, documentation très complète, nombreux tutoriels
- Gratuit et open source

### Limites
- Performances limitées sur de très grands volumes de données (plusieurs centaines de millions de lignes)
- Tout le dataset est chargé en RAM : peut poser problème sur des machines peu puissantes
- Les opérations en boucle explicite peuvent être lentes si mal structurées
- Pas adapté au deep learning ou au traitement distribué

### Alternatives
- **Polars** : alternative plus rapide à pandas pour les grands volumes
- **Dask** : pandas parallélisé, pour traiter des données qui dépassent la RAM
- **R / dplyr** : écosystème statistique alternatif, populaire en recherche
- **SQL** : pour des requêtes sur base de données directement

### Sources
- https://pandas.pydata.org
- https://www.python.org
- https://datascientest.com/pandas-python-data-science

---

## 3. scikit-learn

### Présentation
scikit-learn est une bibliothèque open source Python dédiée au machine learning, lancée en 2007 et maintenue par une communauté internationale active. Elle propose une large gamme d'algorithmes de classification, régression, clustering et réduction de dimension, ainsi que des outils de preprocessing et d'évaluation des modèles. Elle est construite sur NumPy et SciPy.

### Rôle dans le projet
scikit-learn sera utilisé pour construire le modèle de scoring prédictif du churn. Il permettra d'entraîner plusieurs algorithmes (régression logistique, forêt aléatoire, gradient boosting...) sur les données préparées avec pandas, puis d'évaluer leurs performances avec des métriques adaptées (AUC-ROC, précision, rappel). Le modèle retenu attribuera un score de risque de churn à chaque compte client.

### Avantages
- API uniforme pour tous les algorithmes (`.fit()`, `.predict()`, `.score()`) : facile à prendre en main
- Documentation excellente avec de nombreux exemples concrets
- Inclut des outils de preprocessing, de validation croisée et de sélection de modèles
- Intégration native avec pandas et NumPy
- Gratuit, open source, très utilisé en entreprise et en recherche

### Limites
- Pas adapté au deep learning (pas de support GPU natif)
- Moins performant que XGBoost ou LightGBM sur des datasets tabulaires complexes
- Pas conçu pour le traitement en temps réel ou les très grands volumes
- Certains algorithmes peuvent être lents à entraîner sans optimisation

### Alternatives
- **XGBoost / LightGBM** : plus performants sur des données tabulaires, souvent utilisés en compétition
- **TensorFlow / PyTorch** : pour du deep learning
- **PyCaret** : AutoML qui automatise la sélection et l'évaluation des modèles
- **H2O.ai** : plateforme ML avec AutoML intégré

### Sources
- https://scikit-learn.org
- https://fr.wikipedia.org/wiki/Scikit-learn

---

## 4. Streamlit

### Présentation
Streamlit est un framework Python open source créé en 2018. Il permet de créer des applications web interactives en Python pur, sans avoir besoin de connaissances en HTML, CSS ou JavaScript. Il est particulièrement utilisé en data science pour créer rapidement des dashboards et des outils de visualisation de données.

### Rôle dans le projet
Streamlit sera utilisé pour déployer le dashboard interactif à destination des équipes Customer Success de RavenStack. Ce dashboard affichera les scores de churn de chaque compte client, permettra de filtrer les comptes à risque élevé, et visualisera les indicateurs clés (MRR à risque, tendances d'utilisation...). L'objectif est de rendre le modèle de prédiction accessible à des non-techniciens.

### Avantages
- Création d'une application web complète en quelques dizaines de lignes de Python
- Rechargement automatique de l'application à chaque modification du code
- Composants intégrés : graphiques interactifs, tableaux, filtres
- Compatible avec pandas, matplotlib, plotly et scikit-learn
- Déploiement gratuit sur Streamlit Community Cloud
- Aucune compétence front-end requise

### Limites
- Performances limitées pour de nombreux utilisateurs simultanés (pas adapté à la production à grande échelle)
- Personnalisation graphique avancée difficile sans CSS personnalisé
- Pas conçu pour des applications web complexes avec authentification avancée
- Chaque interaction utilisateur re-exécute tout le script Python

### Alternatives
- **Dash (Plotly)** : plus flexible mais plus complexe à maîtriser
- **Gradio** : orienté démo de modèles IA
- **Flask / FastAPI + React** : solution complète mais nécessite des compétences full-stack
- **Power BI / Tableau** : solutions BI sans code, mais payantes et moins flexibles

### Sources
- https://streamlit.io
- https://docs.streamlit.io

---

## 5. n8n

### Présentation
n8n (prononcé « n-huit-n ») est une plateforme d'automatisation de workflows open source, créée en 2019 par Jan Oberhauser. Elle permet de connecter des applications et des services entre eux via une interface visuelle par glisser-déposer, sans nécessiter de compétences avancées en développement. Elle est auto-hébergeable et intègre plus de 1 000 applications (Gmail, Slack, Notion, bases de données SQL, APIs, etc.).

### Rôle dans le projet
n8n sera utilisé pour automatiser les alertes sur les comptes à risque élevé de churn. Il sera configuré pour déclencher automatiquement des notifications (email, Slack...) vers les équipes Customer Success lorsqu'un compte dépasse un certain seuil de score de churn. Il peut également automatiser la mise à jour régulière des données et l'exécution périodique du pipeline de scoring.

### Avantages
- Open source et auto-hébergeable : contrôle total sur les données (important pour le RGPD)
- Interface visuelle no-code / low-code accessible sans expertise technique avancée
- Plus de 1 000 intégrations natives disponibles
- Possibilité d'intégrer du code JavaScript personnalisé dans les workflows
- Gratuit en auto-hébergement (seuls les coûts d'infrastructure s'appliquent)
- Supporte les agents IA avec connexion à des LLMs (OpenAI, Mistral, etc.)

### Limites
- Courbe d'apprentissage plus raide que Zapier ou Make pour les débutants
- L'auto-hébergement requiert des compétences techniques (serveur, Docker, maintenance)
- Les workflows complexes peuvent être difficiles à déboguer
- La gestion des erreurs et des limites de débit API nécessite une configuration rigoureuse

### Alternatives
- **Zapier** : plus simple à prendre en main, mais payant et données hébergées chez un tiers
- **Make (ex-Integromat)** : fonctionnalités proches, interface différente
- **Apache Airflow** : puissant pour l'orchestration de pipelines data, mais complexe
- **Microsoft Power Automate** : bien intégré à l'écosystème Microsoft

### Sources
- https://n8n.io
- https://docs.n8n.io
- https://www.it-connect.fr/n8n-cest-quoi-cet-outil-automatisation/

---

## 6. GitHub

### Présentation
GitHub est une plateforme de gestion de code source basée sur Git, rachetée par Microsoft en 2018. Git est un système de contrôle de version distribué créé par Linus Torvalds en 2005. GitHub y ajoute une interface web, des outils de collaboration (pull requests, issues, code review) et des fonctionnalités d'automatisation (GitHub Actions). C'est la plateforme de développement collaboratif la plus utilisée au monde.

### Rôle dans le projet
GitHub est le point central de tout le travail de l'équipe. Le dépôt privé `smartengine-groupe-X` héberge le code, les agents IA, les rapports et le dossier de conception. Chaque membre travaille sur sa propre branche, et les livrables validés sont fusionnés dans la branche `main` à la fin de chaque sprint. GitHub Projects sera utilisé pour gérer le backlog Scrum.

### Avantages
- Versionnage complet de tous les fichiers : on peut revenir à n'importe quel état antérieur
- Travail collaboratif en parallèle grâce aux branches, sans risque d'écrasement mutuel
- Gratuit pour les dépôts privés avec collaborateurs
- GitHub Projects intégré pour la gestion du backlog Scrum
- Interface web claire pour consulter les fichiers sans installer Git

### Limites
- Courbe d'apprentissage pour les débutants (commandes Git, gestion des conflits)
- Les conflits de fusion (merge conflicts) peuvent être complexes à résoudre
- Les fichiers volumineux (CSV, modèles ML) ne sont pas bien gérés par Git sans Git LFS
- Dépendance à une plateforme tierce (Microsoft)

### Alternatives
- **GitLab** : alternative open source à GitHub, avec CI/CD intégré plus poussé
- **Bitbucket** : solution Atlassian, bien intégrée avec Jira
- **Azure DevOps** : solution Microsoft pour les équipes enterprise
- **Gitea** : alternative légère auto-hébergeable

### Sources
- https://github.com
- https://docs.github.com/fr/get-started
- https://fr.wikipedia.org/wiki/GitHub












ddddtest1
