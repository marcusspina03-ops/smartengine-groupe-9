# Brief client reformulé – Projet smartEngine

## 1. Présentation du client

RavenStack est une entreprise SaaS B2B qui propose une plateforme de gestion de projets destinée principalement aux équipes techniques. La solution est accessible en ligne via abonnement et permet aux entreprises de planifier, organiser et suivre l’avancement de leurs projets.

La plateforme est proposée selon trois niveaux d’abonnement :

- Starter
- Growth
- Enterprise

Ces différentes offres permettent de s’adapter à la taille et aux besoins des entreprises clientes.

---

## 2. Problématique du client

RavenStack rencontre un problème de **churn**, c’est-à-dire que certains clients résilient leur abonnement chaque mois.

Dans un modèle SaaS basé sur l’abonnement, chaque résiliation représente une perte de revenu récurrent pour l’entreprise. Cette perte est mesurée à travers le **MRR (Monthly Recurring Revenue)**, qui correspond au chiffre d’affaires mensuel généré par les abonnements actifs.

Le principal défi pour RavenStack est d’identifier à l’avance les clients qui risquent de quitter la plateforme afin de pouvoir intervenir avant la résiliation.

---

## 3. Solution proposée : smartEngine

Pour répondre à cette problématique, nous allons développer **smartEngine**, un système intelligent de prédiction du churn.

Ce système analysera les données d’utilisation de la plateforme afin de détecter les signaux indiquant qu’un client pourrait résilier son abonnement.

Les objectifs du système sont :

- analyser les données clients
- identifier les comportements indiquant un risque de churn
- attribuer un score de risque à chaque compte
- fournir ces informations aux équipes Customer Success

Les résultats seront visualisés dans un **dashboard interactif** permettant aux équipes de prioriser les actions de rétention.

---

## 4. Le modèle économique SaaS B2B

Le modèle **SaaS B2B (Software as a Service Business to Business)** consiste à fournir un logiciel accessible en ligne via un abonnement payé par des entreprises.

Contrairement aux logiciels traditionnels installés localement, les solutions SaaS sont hébergées dans le cloud et accessibles depuis un navigateur web.

### Les principales métriques d’un SaaS

Plusieurs indicateurs permettent de mesurer la performance d’une entreprise SaaS :

- **MRR (Monthly Recurring Revenue)** : revenu mensuel récurrent généré par les abonnements
- **ARR (Annual Recurring Revenue)** : revenu annuel récurrent
- **Churn rate** : taux de clients qui résilient leur abonnement
- **Customer Lifetime Value (LTV)** : valeur totale générée par un client sur toute la durée de la relation
- **Customer Acquisition Cost (CAC)** : coût moyen pour acquérir un nouveau client

Le churn est une métrique essentielle car un taux de résiliation élevé peut fortement impacter la croissance de l’entreprise.

---

## 5. Parcours client dans un SaaS

Le parcours client dans un SaaS se compose généralement de plusieurs étapes :

1. **Acquisition**  
   Le client découvre la plateforme et s’inscrit.

2. **Onboarding**  
   Le client découvre les fonctionnalités et apprend à utiliser la plateforme.

3. **Adoption**  
   Le client utilise régulièrement le produit et l’intègre dans ses processus de travail.

4. **Engagement et fidélisation**  
   Le client continue d’utiliser la plateforme et renouvelle son abonnement.

5. **Churn**  
   Le client décide de résilier son abonnement.

Le problème de churn intervient généralement après la phase d’adoption lorsque l’usage du produit diminue ou lorsque le client ne perçoit plus suffisamment de valeur.

---

## 6. Rôle de l’équipe Customer Success

L’équipe **Customer Success** est responsable de la relation client après la vente.

Son objectif principal est d’aider les clients à tirer le maximum de valeur du produit afin d’améliorer leur satisfaction et réduire le risque de résiliation.

Les principales missions de l’équipe Customer Success sont :

- accompagner les clients dans l’utilisation du produit
- répondre aux questions et résoudre les problèmes
- suivre l’utilisation de la plateforme
- détecter les signes de désengagement
- mettre en place des actions de rétention

Dans le cadre du projet smartEngine, les équipes Customer Success pourront utiliser les scores de churn pour identifier les clients à risque et intervenir rapidement.

---

## 7. Canaux de communication utilisés par un SaaS B2B

Les entreprises SaaS utilisent différents canaux pour communiquer avec leurs clients :

- email
- chat en ligne
- support technique via tickets
- appels téléphoniques ou visioconférences
- webinaires et formations
- documentation et base de connaissances

Ces canaux permettent d’accompagner les clients dans leur utilisation du produit et d’améliorer leur satisfaction.

---

## 8. Critères de succès du projet

Le projet smartEngine sera considéré comme réussi si plusieurs objectifs mesurables sont atteints :

1. Le modèle prédictif est capable d’identifier les clients à risque avec une précision d’au moins **75 %**.

2. Les équipes Customer Success disposent d’un **dashboard clair permettant d’identifier rapidement les comptes à risque**.

3. Le système permet de **prioriser les actions de rétention** sur les clients les plus susceptibles de churn.

4. Les alertes générées permettent d’intervenir **avant la résiliation effective des clients**.