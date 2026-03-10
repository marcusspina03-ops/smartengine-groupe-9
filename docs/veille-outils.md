\# 5.1 Veille sur les outils – Stack technique du projet smartEngine



Dans le cadre du projet smartEngine, une veille technologique a été réalisée afin de comprendre les outils composant la stack technique utilisée. Cette analyse permet d’identifier le rôle de chaque outil dans le projet, ses avantages, ses limites et ses alternatives possibles.



---



\# 1. Gemini CLI



\## Présentation

Gemini CLI est un outil en ligne de commande développé par Google permettant d’interagir avec un agent d’intelligence artificielle directement depuis un terminal. Il permet de lire, créer et modifier des fichiers dans un projet grâce à des instructions écrites par l’utilisateur.



\## Rôle dans le projet

Dans le projet smartEngine, Gemini CLI sert à orchestrer les agents IA. Les étudiants rédigent des fichiers d’instructions (agents) et l’outil génère automatiquement le code nécessaire pour analyser les données et produire les résultats.



\## Avantages

\- Automatisation de la génération de code

\- Gain de temps pour les analyses

\- Interaction directe avec l’IA depuis le terminal

\- Facilite la reproductibilité des tâches



\## Limites

\- Les résultats générés doivent être vérifiés par l’utilisateur

\- Dépendance à l’outil et à l’IA

\- Nécessite une connexion internet



\## Alternatives

\- OpenAI CLI

\- LangChain

\- AutoGPT



\## Sources

https://geminicli.com  

https://ai.google.dev/



---



\# 2. Python / Pandas



\## Présentation

Python est un langage de programmation très utilisé dans le domaine de la data science. La bibliothèque Pandas est spécialement conçue pour manipuler et analyser des données structurées, notamment sous forme de tableaux ou de fichiers CSV.



\## Rôle dans le projet

Python et Pandas seront utilisés pour :

\- charger les datasets RavenStack

\- nettoyer et transformer les données

\- analyser les comportements des clients

\- préparer les variables utilisées dans le modèle prédictif de churn



\## Avantages

\- Facile à apprendre et très populaire en data science

\- Grande communauté et documentation abondante

\- Compatible avec de nombreuses bibliothèques d’analyse et de machine learning



\## Limites

\- Peut devenir moins performant sur de très grands volumes de données

\- Dépend de nombreuses bibliothèques externes



\## Alternatives

\- R

\- SQL

\- Julia



\## Sources

https://www.python.org  

https://pandas.pydata.org



---



\# 3. Scikit-learn



\## Présentation

Scikit-learn est une bibliothèque Python dédiée au machine learning. Elle propose de nombreux algorithmes permettant de créer des modèles prédictifs à partir de données.



\## Rôle dans le projet

Dans le projet smartEngine, scikit-learn sera utilisé pour construire un modèle de prédiction du churn. Ce modèle analysera les données clients afin d’identifier les comptes présentant un risque de résiliation.



\## Avantages

\- Simple à utiliser

\- Documentation claire

\- Large choix d’algorithmes de machine learning

\- Bonne intégration avec Pandas et NumPy



\## Limites

\- Moins adapté aux modèles de deep learning

\- Moins performant pour les très grands volumes de données



\## Alternatives

\- TensorFlow

\- PyTorch

\- XGBoost



\## Sources

https://scikit-learn.org



---



\# 4. Streamlit



\## Présentation

Streamlit est un framework Python permettant de créer rapidement des applications web interactives pour visualiser des données et présenter des analyses.



\## Rôle dans le projet

Streamlit sera utilisé pour créer un dashboard permettant aux équipes Customer Success de visualiser les scores de churn et d’identifier les comptes à risque.



\## Avantages

\- Développement rapide

\- Facile à utiliser avec Python

\- Idéal pour les projets data



\## Limites

\- Personnalisation plus limitée qu’un développement web complet

\- Moins adapté aux applications web complexes



\## Alternatives

\- Dash (Plotly)

\- Flask

\- React



\## Sources

https://streamlit.io



---



\# 5. n8n



\## Présentation

n8n est un outil open source d’automatisation de workflows. Il permet de connecter différentes applications entre elles et d’automatiser des processus.



\## Rôle dans le projet

Dans smartEngine, n8n pourra être utilisé pour automatiser certaines actions, par exemple :

\- envoyer des alertes lorsque des clients présentent un risque élevé de churn

\- déclencher des actions de suivi pour les équipes Customer Success



\## Avantages

\- Open source

\- Interface visuelle intuitive

\- Possibilité d’automatiser de nombreux processus



\## Limites

\- Configuration technique nécessaire

\- Hébergement parfois nécessaire



\## Alternatives

\- Zapier

\- Make (anciennement Integromat)

\- Apache Airflow



\## Sources

https://n8n.io



---



\# 6. GitHub



\## Présentation

GitHub est une plateforme de gestion de code source basée sur Git. Elle permet de stocker les projets, gérer les versions du code et faciliter la collaboration entre plusieurs développeurs.



\## Rôle dans le projet

GitHub sert de dépôt central pour le projet smartEngine. Il permet :

\- de stocker le code et les agents IA

\- de travailler avec un système de branches

\- de suivre les modifications du projet

\- de collaborer entre membres de l’équipe



\## Avantages

\- Gestion efficace des versions

\- Collaboration facilitée

\- Intégration avec de nombreux outils



\## Limites

\- Courbe d’apprentissage pour les utilisateurs débutants

\- Dépendance à la plateforme



\## Alternatives

\- GitLab

\- Bitbucket



\## Sources

https://github.com

