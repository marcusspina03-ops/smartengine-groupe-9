# Recommandations stratégiques — smartEngine
**Projet** : Prédiction de churn SaaS B2B — RavenStack  
**Document** : outputs/recommandations.md  
**Sprint** : 4 — Déploiement  
**Destinataire** : Direction RavenStack, équipes Customer Success  
**Rédigé par** : Équipe smartEngine (groupe 9)

---

## 1. Ce que dit le modèle — résumé en langage non technique

Le modèle smartEngine a analysé les comportements de **500 comptes clients** de RavenStack sur la base de 30 variables (usage des fonctionnalités, tickets support, ancienneté, MRR, tendance d'engagement sur 3 mois).

**En résumé :**

- **18,8 % des comptes** présentent un risque élevé de départ dans les prochaines semaines (94 comptes)
- **49 691 € de MRR mensuel** sont exposés au risque de départ, soit ~596 k€/an
- **22 comptes critiques** cumulent à eux seuls **46 071 € de MRR** menacé — soit 92,7 % du MRR à risque concentré sur ce seul quadrant

Les trois signaux qui précèdent le churn le plus fortement dans le dataset RavenStack :
1. **La tendance d'usage sur 3 mois négative** — un client en déclin d'utilisation progressif est le signal n°1
2. **L'inactivité prolongée** (jours depuis dernière connexion) — au-delà de 60 jours sans connexion, le risque augmente significativement
3. **Les tickets critiques non résolus** — un nombre élevé de tickets critiques corrèle fortement avec la décision de partir

> **À retenir** : Le score de churn est un indicateur d'alerte, pas une certitude. Il identifie les comptes sur lesquels concentrer l'attention des équipes **avant** que la décision de départ soit prise. Conformément à l'article 22 du RGPD, toute action doit être validée par un humain.

---

## 2. Actions recommandées par segment (matrice risque / valeur)

La segmentation croise le score de churn (Sprint 3) avec le MRR de chaque compte. Le seuil de valeur est la médiane du MRR du portefeuille. Elle produit quatre groupes d'action distincts.

### 🔴 Quadrant CRITIQUE — Risque élevé / Valeur élevée
**22 comptes · 46 071 € MRR menacé · Score moyen : 0,88**

Ces 22 comptes représentent 92,7 % du MRR à risque malgré leur faible nombre. Chaque départ dans ce groupe est une perte majeure.

| Action | Délai | Responsable |
|--------|-------|-------------|
| Appel téléphonique du Customer Success Manager | < 24 heures | CSM dédié |
| Diagnostic d'usage personnalisé (revue des fonctionnalités sous-utilisées) | Semaine 1 | CSM + Product |
| Offre de rétention sur-mesure (remise, formation, account review) | Semaine 1–2 | CS + Direction |
| Point de suivi hebdomadaire pendant 4 semaines | Continu | CSM |

**Règle absolue** : aucune action automatisée pour ce segment. Chaque contact doit être humain et personnalisé.

---

### 🟠 Quadrant AUTOMATISER — Risque élevé / Valeur faible
**72 comptes · 3 620 € MRR · Score moyen : 0,78**

72 comptes à risque élevé mais MRR individuel limité. Une action humaine dédiée ne serait pas rentable. L'objectif est d'agir à volume, à faible coût.

| Action | Délai | Canal |
|--------|-------|-------|
| Email de réengagement automatisé personnalisé | J+1 | Email |
| Invitation au prochain webinaire "Tips & Best Practices" | Semaine 1 | Email |
| Accès gratuit à une ressource de formation ciblée | Semaine 2 | Plateforme |
| Relance si pas d'ouverture à J+7 | J+8 | Email |

**Indicateur de succès** : taux d'ouverture > 30%, reconnexion dans les 14 jours.

---

### 🔵 Quadrant FIDÉLISER — Risque faible / Valeur élevée
**232 comptes · 803 376 € MRR stable · Score moyen : 0,35**

Le quadrant le plus important en valeur absolue — 91,3 % du MRR total. Ces comptes sont satisfaits et précieux. L'objectif est de consolider la relation et saisir les opportunités d'expansion.

| Action | Fréquence | Objectif |
|--------|-----------|---------|
| Newsletter VIP avec nouvelles fonctionnalités en avant-première | Mensuel | Engagement |
| Invitation aux bêtas produit et comités clients | Trimestriel | Fidélisation |
| Business Review annuelle avec la Direction | Annuel | Upsell / Cross-sell |
| Programme de parrainage (referral) | Continu | Acquisition |

**Ne pas déranger inutilement** : un contact non sollicité sur un client satisfait peut créer de la friction.

---

### ⚪ Quadrant SURVEILLER — Risque faible / Valeur faible
**174 comptes · 26 817 € MRR stable · Score moyen : 0,45**

Aucune action prioritaire. Surveillance passive via les métriques du dashboard.

**Condition de reclassement** : si le score d'un compte dépasse 0,7 lors du prochain cycle de scoring, il bascule automatiquement en quadrant "Automatiser".

---

## 3. ROI estimé — combien peut-on sauver ?

### Coût actuel du churn

| Indicateur | Valeur |
|-----------|--------|
| MRR total du portefeuille | 879 884 € |
| MRR à risque (high risk) | 49 691 € |
| MRR annualisé à risque | ~596 292 € |
| Comptes à risque élevé | 94 |
| Dont comptes critiques | 22 |

### Scénario de rétention (hypothèse conservatrice : 60%)

En retenant **60 % des 94 comptes à risque élevé** :

| Levier | Calcul | Résultat |
|--------|--------|---------|
| Comptes retenus | 94 × 60 % | **56 comptes** |
| MRR sauvé | 49 691 € × 60 % | **29 815 €/mois** |
| ARR sauvé | × 12 | **357 780 €/an** |
| Coût quadrant CRITIQUE (22 comptes × 1 200 €) | CSM + account review | 26 400 € |
| Coût quadrant AUTOMATISER (72 comptes × 300 €) | Email + automation | 21 600 € |
| **Coût total des actions** | | **48 000 €** |
| **ROI net estimé** | 357 780 − 48 000 | **~309 780 €/an** |
| **ROI ratio** | 357 780 / 48 000 | **~7,5× l'investissement** |

> **Note** : Ces chiffres sont des estimations basées sur les données actuelles. Le taux de rétention de 60 % est délibérément conservateur. Le ROI réel sera mesuré via le protocole A/B décrit ci-dessous.

---

## 4. Feuille de route de déploiement

### Phase 1 — Pilote (Mois 1–2)
**Périmètre** : Quadrant CRITIQUE uniquement (22 comptes)  
**Objectif** : Valider que les actions de rétention réduisent effectivement le churn sur les comptes les plus précieux

- Semaine 1 : Formation des CSM à l'utilisation du dashboard (session 1h)
- Semaine 2 : Premier cycle d'appels sur les 22 comptes critiques
- Semaine 3–8 : Suivi hebdomadaire, mesure des indicateurs

### Phase 2 — Élargissement (Mois 3–4)
**Périmètre** : Quadrant AUTOMATISER (72 comptes) + maintien CRITIQUE  
**Objectif** : Déployer la séquence email automatisée, mesurer l'uplift via test A/B

- Mise en place des séquences email dans l'outil marketing existant
- Test A/B sur la moitié du quadrant AUTOMATISER (36 traités / 36 témoins)

### Phase 3 — Opérationnel continu (Mois 5+)
**Périmètre** : Tous quadrants  
**Objectif** : Intégrer smartEngine dans les processus quotidiens de RavenStack

- Mise à jour mensuelle des scores (ré-exécution de `generate_scores.py`)
- Alerte automatique si un compte "nurture" bascule en risque élevé
- Revue trimestrielle du modèle avec la data team

---

## 5. Protocole de mesure d'impact

### Pourquoi un groupe témoin est indispensable

Si on applique des actions à tous les 94 comptes à risque et qu'on observe 65 % de rétention, on ne peut pas savoir si c'est grâce aux actions ou si ces comptes seraient restés de toute façon. Le groupe témoin répond à cette question.

### Protocole A/B — Quadrant AUTOMATISER (72 comptes)

Le quadrant AUTOMATISER est idéal pour le test A/B : volume suffisant et actions entièrement automatisables.

| Groupe | Taille | Traitement |
|--------|--------|-----------|
| **Groupe traité** | 36 comptes (tirage aléatoire) | Séquence email de réengagement complète |
| **Groupe témoin** | 36 comptes | Aucune action ciblée (traitement standard) |

**Durée du test** : 8 semaines  
**Critère de succès** : taux de churn observé dans le groupe traité significativement inférieur au groupe témoin

### Calcul de l'uplift

```
Uplift = Taux de rétention (groupe traité) − Taux de rétention (groupe témoin)
```

**Exemple** : si 78 % du groupe traité reste actif vs 55 % du groupe témoin → uplift = +23 points

### KPIs de suivi

| KPI | Fréquence | Cible |
|-----|-----------|-------|
| Uplift rétention (traité vs témoin) | À 8 semaines | > +15 points |
| MRR sauvé | Mensuel | > 15 000 €/mois |
| Taux d'ouverture email (quadrant AUTOMATISER) | Par campagne | > 30 % |
| Score moyen du portefeuille | Mensuel | Tendance décroissante |
| Délai intervention CSM (quadrant CRITIQUE) | Hebdomadaire | < 24h |
| Coût par compte retenu | Mensuel | < 860 € |

### Règles éthiques et RGPD

- **Art. 22 RGPD** : Aucune action ne peut être déclenchée automatiquement par le seul score. Chaque action doit être validée par un membre de l'équipe.
- Les comptes du groupe témoin reçoivent le traitement standard — ils ne sont pas "abandonnés".
- Les scores de churn sont des données internes non communiquées aux clients.

---

## 6. Conditions de succès

**Adoption par les équipes CSM** : le dashboard doit être consulté chaque semaine (revue du portefeuille le lundi matin). Sans usage régulier, le modèle ne crée pas de valeur.

**Mise à jour mensuelle des scores** : le modèle est entraîné sur des données passées. Des scores non recalculés deviennent obsolètes et trompeurs en quelques semaines.

**Feedback loop** : les actions menées et leurs résultats doivent être tracés pour permettre une amélioration continue du modèle lors du prochain cycle d'entraînement.

---