# Rapport de Nettoyage des Données - RavenStack

Ce rapport détaille les étapes de nettoyage effectuées sur les fichiers CSV bruts pour préparer la table analytique de prédiction du churn.

## ravenstack_accounts.csv
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Formats de date | 500 | 0% | Conversion en datetime | Uniformisation pour les calculs de durée. | 500/500 (100%) |
| Types de données | 500 | 0% | Typage explicite | Assurer la cohérence des variables numériques. | 500/500 (100%) |
| Valeurs aberrantes (outliers) | 25 | 0% | Conservation (keeping) | Les comptes avec un grand nombre de sièges (seats) sont des clients stratégiques (key accounts). | 500/500 (100%) |

## ravenstack_churn_events.csv
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Feedbacks vides | 148 | 24.67% | Remplacement par "No feedback" | Conserver les lignes tout en marquant l'absence de commentaire. | 600/600 (100%) |
| Formats de date | 600 | 0% | Conversion en datetime | Permettre les jointures temporelles. | 600/600 (100%) |
| Outliers (refund_amount_usd) | 142 | 0% | Conservation | Les remboursements élevés sont des signaux critiques de churn. | 600/600 (100%) |

## ravenstack_feature_usage.csv
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Valeurs négatives | 0 | 0% | Correction à 0 (si présent) | Un usage ne peut pas être négatif physiquement. | 25000/25000 (100%) |
| Formats de date | 25000 | 0% | Conversion en datetime | Analyse des tendances temporelles. | 25000/25000 (100%) |
| Outliers (error_count) | 1660 | 0% | Conservation | Un grand nombre d'erreurs est un indicateur de frustration et donc de risque de churn. | 25000/25000 (100%) |

## ravenstack_subscriptions.csv
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Dates de fin vides | 4514 | 90.28% | Conservation tel quel | Une date de fin vide indique un abonnement actif. | 5000/5000 (100%) |
| MRR/ARR manquants | 0 | 0% | Remplacement par 0 | Éviter les erreurs dans les agrégations financières. | 5000/5000 (100%) |
| Outliers (mrr_amount) | 471 | 0% | Conservation | Les abonnements à haut revenu sont critiques à monitorer pour le churn (impact MRR). | 5000/5000 (100%) |

## ravenstack_support_tickets.csv
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Score de satisfaction | 825 | 41.25% | Remplacement par 0 | Indique l'absence de retour client (neutre/inconnu). | 2000/2000 (100%) |
| Dates de clôture | 2000 | 0% | Conversion en datetime | Calcul des temps de résolution. | 2000/2000 (100%) |
| Outliers (resolution_time) | 0 | 0% | Aucune action | Les temps de résolution sont dans les normes (pas de valeurs aberrantes extrêmes). | 2000/2000 (100%) |

## Incohérences entre fichiers
| Problème | Lignes concernées | % valeurs manquantes | Stratégie choisie | Justification | Résultat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Account_id orphelins | 0 | 0% | Aucune (vérification OK) | Tous les ID sont présents dans la table de référence `accounts`. | 0 orphelins (100%) |
| Churn_event vs Churn_flag | 277 | 0% | Priorité à `churn_events` | Le fichier d'événements est la source de vérité pour le label de churn (variable cible). | 277 réajustés |
| Churn vs Abonnement actif | 318 | 0% | Conservation de l'événement | Un client peut churner (annoncer son départ) tout en ayant encore un abonnement techniquement actif jusqu'à la fin du mois. | 318 conservés |

## Bilan Global
- **Nombre total de lignes traitées :** 33 100
- **Nombre total de lignes conservées :** 33 100
- **Taux de perte global :** 0%
- **Note :** La stratégie a privilégié l'imputation (remplacement des valeurs manquantes) plutôt que la suppression pour maximiser le volume de données disponible pour le feature engineering. Les incohérences de statut (churn) seront résolues lors de la construction de la table analytique unique.
