# Découverte du dataset RavenStack

## Objectif
Cette exploration vise à analyser les données brutes de RavenStack pour comprendre les facteurs influençant le churn (résiliation) des clients SaaS B2B. L'objectif est d'identifier les signaux faibles, la qualité des données et les variables clés pour la modélisation future.

## Analyse des fichiers

### 1. ravenstack_accounts.csv
Ce fichier contient les informations de base sur les comptes clients.
- **Nombre de lignes :** 500
- **Nombre de colonnes :** 10
- **Colonnes principales :** `account_id`, `industry`, `country`, `signup_date`, `plan_tier`, `seats`, `churn_flag`.
- **Types :** IDs et catégories en `string`, `seats` en `int`, flags en `bool`.
- **Valeurs manquantes :** Aucune.
- **Observations :** Données propres, pas de doublons. Le `churn_flag` ici semble être un indicateur statique de l'état actuel ou historique.
- **Intérêt pour le churn :** Fondamental pour segmenter par industrie, pays ou taille de compte (seats).

### 2. ravenstack_subscriptions.csv
Historique des abonnements pour chaque compte.
- **Nombre de lignes :** 5000
- **Nombre de colonnes :** 14
- **Colonnes principales :** `subscription_id`, `account_id`, `start_date`, `end_date`, `mrr_amount`, `billing_frequency`.
- **Types :** Dates et IDs en `string`, montants en `int`, flags en `bool`.
- **Valeurs manquantes :** `end_date` (4514 manquantes, ce qui est normal pour les abonnements actifs).
- **Observations :** Permet de suivre l'évolution des revenus par compte.
- **Intérêt pour le churn :** Les dates de fin d'abonnement et les montants MRR/ARR sont des indicateurs directs de santé financière.

### 3. ravenstack_feature_usage.csv
Données d'utilisation granulaire des fonctionnalités du produit.
- **Nombre de lignes :** 25000
- **Nombre de colonnes :** 8
- **Colonnes principales :** `usage_date`, `feature_name`, `usage_count`, `usage_duration_secs`, `error_count`.
- **Types :** `usage_count` et `duration` en `int`.
- **Valeurs manquantes :** Aucune.
- **Observations :** Volume important de données, idéal pour l'analyse comportementale.
- **Intérêt pour le churn :** Un baisse d'usage ou une augmentation du nombre d'erreurs (`error_count`) sont souvent des signes précurseurs de churn.

### 4. ravenstack_support_tickets.csv
Historique des interactions avec le support client.
- **Nombre de lignes :** 2000
- **Nombre de colonnes :** 9
- **Colonnes principales :** `submitted_at`, `priority`, `resolution_time_hours`, `satisfaction_score`.
- **Types :** `resolution_time_hours` en `float`, `satisfaction_score` en `float`.
- **Valeurs manquantes :** `satisfaction_score` (825 manquantes, soit environ 41%).
- **Observations :** Beaucoup de tickets n'ont pas de score de satisfaction rempli.
- **Intérêt pour le churn :** Des temps de résolution longs ou des scores de satisfaction bas sont des déclencheurs majeurs de résiliation.

### 5. ravenstack_churn_events.csv
Détails spécifiques sur les événements de churn.
- **Nombre de lignes :** 600
- **Nombre de colonnes :** 9
- **Colonnes principales :** `churn_date`, `reason_code`, `refund_amount_usd`, `feedback_text`.
- **Types :** `refund_amount_usd` en `float`.
- **Valeurs manquantes :** `feedback_text` (148 manquantes).
- **Observations :** Contient des raisons explicites de départ (`reason_code`) et du texte libre. Notez qu'il y a 600 événements pour 500 comptes dans `accounts.csv`, suggérant que certains comptes ont pu churner plusieurs fois (réactivations possibles mentionnées par `is_reactivation`).
- **Intérêt pour le churn :** C'est la variable cible directe avec le contexte du "pourquoi".

## Synthèse générale
- **Variables les plus utiles :** `usage_count` (feature usage), `mrr_amount` (subscriptions), `resolution_time_hours` (support), et `reason_code` (churn events).
- **Risques qualité :** Manque important de `satisfaction_score` dans les tickets support. Le lien entre `account_id` et `subscription_id` doit être solidifié pour les comptes multi-abonnements.
- **Premières hypothèses métier :**
    1. Le churn est corrélé à une baisse de l'usage des features clés dans les 30 jours précédant la fin d'abonnement.
    2. Les comptes Enterprise ont un taux de churn plus faible mais un impact financier plus élevé.
    3. Un `error_count` élevé dans l'usage produit précède souvent l'ouverture de tickets support "Urgent".

## 5 questions métier à explorer
1. Quelle est la durée de vie moyenne (LTV) avant le premier événement de churn ?
2. Existe-t-il une industrie plus volatile que les autres (ex: EdTech vs FinTech) ?
3. Le type de forfait (`plan_tier`) influence-t-il la raison du churn (ex: budget vs features) ?
4. Quel est l'impact réel d'un ticket non résolu sous 24h sur la probabilité de churn ?
5. Les clients réactivés ont-ils une probabilité plus forte de re-churner rapidement ?
