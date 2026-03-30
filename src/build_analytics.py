import pandas as pd
import numpy as np
from datetime import datetime

def build_analytics():
    # Chemins des fichiers
    PATH_RAW = 'data/raw/'
    PATH_PROCESSED = 'data/processed/'
    
    # Date de référence : fin de la période d'observation
    # On choisit le 2024-10-01 pour avoir un historique solide (21 mois) 
    # et une fenêtre de prédiction (cible) de 3 mois (Oct-Dec 2024).
    OBSERVATION_END = pd.to_datetime('2024-10-01')
    
    print("Chargement des données...")
    df_acc = pd.read_csv(PATH_RAW + 'ravenstack_accounts.csv')
    df_sub = pd.read_csv(PATH_RAW + 'ravenstack_subscriptions.csv')
    df_usage = pd.read_csv(PATH_RAW + 'ravenstack_feature_usage.csv')
    df_tickets = pd.read_csv(PATH_RAW + 'ravenstack_support_tickets.csv')
    df_churn = pd.read_csv(PATH_RAW + 'ravenstack_churn_events.csv')
    
    # Conversion des dates
    df_acc['signup_date'] = pd.to_datetime(df_acc['signup_date'])
    df_sub['start_date'] = pd.to_datetime(df_sub['start_date'])
    df_sub['end_date'] = pd.to_datetime(df_sub['end_date'])
    df_usage['usage_date'] = pd.to_datetime(df_usage['usage_date'])
    df_tickets['submitted_at'] = pd.to_datetime(df_tickets['submitted_at'])
    df_churn['churn_date'] = pd.to_datetime(df_churn['churn_date'])
    
    # --- 1. Table de référence (Accounts) ---
    analytics = df_acc[['account_id', 'industry', 'country', 'signup_date', 'plan_tier', 'seats']].copy()
    
    # --- 2. Subscriptions ---
    print("Traitement des abonnements...")
    # On ne prend que les abonnements ayant débuté avant la fin de l'observation
    df_sub_obs = df_sub[df_sub['start_date'] < OBSERVATION_END].copy()
    
    sub_agg = df_sub_obs.sort_values('start_date').groupby('account_id').agg(
        date_debut_premier=('start_date', 'min'),
        date_fin_dernier=('end_date', 'max'),
        type_plan_actuel=('plan_tier', 'last'),
        nb_changements_plan=('plan_tier', 'nunique')
    )
    
    sub_agg['nb_changements_plan'] = sub_agg['nb_changements_plan'] - 1
    sub_agg['anciennete_en_mois'] = ((OBSERVATION_END - sub_agg['date_debut_premier']).dt.days / 30.44).round(1)
    
    # Durée d'abonnement : de l'origine à la fin de l'observation (ou date de fin si avant)
    sub_agg['date_fin_calcul'] = sub_agg['date_fin_dernier'].fillna(OBSERVATION_END)
    sub_agg['date_fin_calcul'] = sub_agg['date_fin_calcul'].clip(upper=OBSERVATION_END)
    sub_agg['duree_abonnement'] = ((sub_agg['date_fin_calcul'] - sub_agg['date_debut_premier']).dt.days / 30.44).round(1)
    
    analytics = analytics.merge(sub_agg[['duree_abonnement', 'type_plan_actuel', 'nb_changements_plan', 'anciennete_en_mois']], 
                               on='account_id', how='left')
    
    # --- 3. Feature Usage ---
    print("Traitement de l'usage...")
    df_usage_enriched = df_usage.merge(df_sub[['subscription_id', 'account_id']], on='subscription_id', how='left')
    df_usage_obs = df_usage_enriched[df_usage_enriched['usage_date'] < OBSERVATION_END].copy()
    
    usage_agg = df_usage_obs.groupby('account_id').agg(
        moyenne_usage=('usage_count', 'mean')
    )
    
    # Tendance sur 3 mois (Dernier trimestre vs reste)
    THREE_MONTHS_AGO = OBSERVATION_END - pd.DateOffset(months=3)
    usage_recent = df_usage_obs[df_usage_obs['usage_date'] >= THREE_MONTHS_AGO].groupby('account_id')['usage_count'].mean()
    usage_ancien = df_usage_obs[df_usage_obs['usage_date'] < THREE_MONTHS_AGO].groupby('account_id')['usage_count'].mean()
    usage_agg['tendance_sur_3_mois'] = (usage_recent / usage_ancien).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    
    # Dernière valeur
    usage_agg['derniere_valeur'] = df_usage_obs.sort_values('usage_date').groupby('account_id').tail(1).set_index('account_id')['usage_count']
    
    analytics = analytics.merge(usage_agg, on='account_id', how='left')
    
    # --- 4. Support Tickets ---
    print("Traitement des tickets support...")
    df_tickets_obs = df_tickets[df_tickets['submitted_at'] < OBSERVATION_END].copy()
    
    tickets_agg = df_tickets_obs.groupby('account_id').agg(
        nombre_total_tickets=('ticket_id', 'count'),
        nombre_tickets_critiques=('priority', lambda x: x.isin(['high', 'urgent']).sum()),
        delai_moyen_resolution=('resolution_time_hours', 'mean'),
        dernier_ticket=('submitted_at', 'max')
    )
    
    analytics = analytics.merge(tickets_agg, on='account_id', how='left')
    
    # --- 5. Churn Events ---
    print("Traitement du churn...")
    # On ne compte que les churns après la période d'observation (>= 2024-10-01)
    # On s'assure qu'un compte n'a pas déjà churné AVANT la fin de l'observation (et pas réactivé depuis)
    # Pour simplifier, on suit l'instruction : 1 si churné après, 0 sinon.
    churn_target = df_churn[df_churn['churn_date'] >= OBSERVATION_END]['account_id'].unique()
    analytics['churn'] = analytics['account_id'].isin(churn_target).astype(int)
    
    # Nettoyage et complétion des valeurs manquantes
    analytics['nombre_total_tickets'] = analytics['nombre_total_tickets'].fillna(0)
    analytics['nombre_tickets_critiques'] = analytics['nombre_tickets_critiques'].fillna(0)
    # Pour les durées et usages, on remplit par 0 si pas de données dans la période
    cols_to_fill = ['duree_abonnement', 'nb_changements_plan', 'anciennete_en_mois', 
                    'moyenne_usage', 'tendance_sur_3_mois', 'derniere_valeur', 'delai_moyen_resolution']
    analytics[cols_to_fill] = analytics[cols_to_fill].fillna(0)
    
    # Pour dernier_ticket, on laisse NaN ou on peut mettre une date très ancienne si nécessaire pour le ML, 
    # mais ici on le laisse tel quel pour garder le type date.
    
    # Remplissage du plan actuel avec le plan initial si pas de sub_obs
    analytics['type_plan_actuel'] = analytics['type_plan_actuel'].fillna(analytics['plan_tier'])
    
    # Sauvegarde
    print(f"Sauvegarde de {len(analytics)} lignes dans {PATH_PROCESSED}analytics.csv")
    analytics.to_csv(PATH_PROCESSED + 'analytics.csv', index=False)
    print("Terminé !")

if __name__ == "__main__":
    build_analytics()
