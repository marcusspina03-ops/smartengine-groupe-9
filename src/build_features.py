import pandas as pd
import numpy as np
from datetime import datetime

def build_features():
    # Chemins des fichiers
    PATH_RAW = 'data/raw/'
    PATH_PROCESSED = 'data/processed/'
    
    # Date de référence cohérente avec build_analytics.py
    OBSERVATION_END = pd.to_datetime('2024-10-01')
    
    print("Chargement de la table analytique et des données brutes...")
    df = pd.read_csv(PATH_PROCESSED + 'analytics.csv')
    df_sub = pd.read_csv(PATH_RAW + 'ravenstack_subscriptions.csv')
    df_usage = pd.read_csv(PATH_RAW + 'ravenstack_feature_usage.csv')
    df_acc = pd.read_csv(PATH_RAW + 'ravenstack_accounts.csv')
    
    # Récupération des colonnes catégorielles si elles manquent (cas d'un script déjà exécuté)
    cat_cols = ['industry', 'country', 'type_plan_actuel']
    if not all(col in df.columns for col in ['industry', 'country']):
        print("Récupération des colonnes industry et country depuis les données brutes...")
        df = df.merge(df_acc[['account_id', 'industry', 'country']], on='account_id', how='left')
    
    if 'type_plan_actuel' not in df.columns:
        print("Récupération de type_plan_actuel depuis subscriptions...")
        # On recalcule le type_plan_actuel comme dans build_analytics.py
        df_sub_obs = df_sub[pd.to_datetime(df_sub['start_date']) < OBSERVATION_END].copy()
        last_plan = df_sub_obs.sort_values('start_date').groupby('account_id')['plan_tier'].last().reset_index()
        last_plan.columns = ['account_id', 'type_plan_actuel']
        df = df.merge(last_plan, on='account_id', how='left')
        # Complétion par le plan initial si toujours vide
        df['type_plan_actuel'] = df['type_plan_actuel'].fillna(df['plan_tier'])
    
    # Conversion des dates
    df_sub['start_date'] = pd.to_datetime(df_sub['start_date'])
    df_usage['usage_date'] = pd.to_datetime(df_usage['usage_date'])
    
    # 1. Comportement d'usage (déjà en partie calculé, on s'assure de la clarté)
    # Les colonnes 'moyenne_usage' et 'tendance_sur_3_mois' sont déjà présentes.
    # On les renomme si nécessaire ou on les garde.
    
    # 2. Engagement
    print("Calcul des variables d'engagement...")
    # Lien usage -> account via subscriptions
    df_usage_acc = df_usage.merge(df_sub[['subscription_id', 'account_id']], on='subscription_id', how='left')
    df_usage_obs = df_usage_acc[df_usage_acc['usage_date'] < OBSERVATION_END]
    
    engagement_agg = df_usage_obs.groupby('account_id').agg(
        derniere_date_usage=('usage_date', 'max'),
        jours_actifs=('usage_date', 'nunique')
    )
    
    # Jours depuis la dernière connexion
    engagement_agg['jours_depuis_derniere_connexion'] = (OBSERVATION_END - engagement_agg['derniere_date_usage']).dt.days
    
    # Ratio jours actifs / jours totaux
    # On récupère l'ancienneté depuis df
    engagement_agg = engagement_agg.reset_index().merge(df[['account_id', 'anciennete_en_mois']], on='account_id', how='left')
    # Conversion mois -> jours (approximation)
    engagement_agg['anciennete_jours'] = engagement_agg['anciennete_en_mois'] * 30.44
    # Éviter division par zéro
    engagement_agg['ratio_jours_actifs'] = (engagement_agg['jours_actifs'] / engagement_agg['anciennete_jours']).replace([np.inf, -np.inf], 0).fillna(0)
    
    # Suppression des colonnes si elles existent déjà pour éviter les suffixes _x, _y
    cols_to_drop = ['jours_depuis_derniere_connexion', 'ratio_jours_actifs']
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns])
    
    df = df.merge(engagement_agg[['account_id', 'jours_depuis_derniere_connexion', 'ratio_jours_actifs']], on='account_id', how='left')
    df['jours_depuis_derniere_connexion'] = df['jours_depuis_derniere_connexion'].fillna(df['jours_depuis_derniere_connexion'].max())
    df['ratio_jours_actifs'] = df['ratio_jours_actifs'].fillna(0)
    
    # 3. Support
    print("Calcul des variables de support...")
    # Ratio tickets critiques / total
    # On supprime si existe déjà
    if 'ratio_tickets_critiques' in df.columns:
        df = df.drop(columns=['ratio_tickets_critiques'])
    df['ratio_tickets_critiques'] = (df['nombre_tickets_critiques'] / df['nombre_total_tickets']).replace([np.inf, -np.inf], 0).fillna(0)
    
    # 4. Abonnement
    # 'anciennete_en_mois' et 'nb_changements_plan' sont déjà là.
    
    # 5. Financier
    print("Calcul des variables financières...")
    # On cherche le MRR le plus récent avant la date d'observation
    df_sub_obs = df_sub[df_sub['start_date'] < OBSERVATION_END].copy()
    last_mrr = df_sub_obs.sort_values('start_date').groupby('account_id').agg(
        mrr_compte=('mrr_amount', 'last'),
        plan_tier_mrr=('plan_tier', 'last') # Pour l'écart par plan
    ).reset_index()
    
    # Calcul de la moyenne par plan
    mrr_moyen_par_plan = last_mrr.groupby('plan_tier_mrr')['mrr_compte'].mean().to_dict()
    last_mrr['mrr_moyen_plan'] = last_mrr['plan_tier_mrr'].map(mrr_moyen_par_plan)
    last_mrr['ecart_mrr_plan'] = last_mrr['mrr_compte'] - last_mrr['mrr_moyen_plan']
    
    # Suppression des colonnes si elles existent déjà
    cols_fin = ['mrr_compte', 'ecart_mrr_plan']
    df = df.drop(columns=[c for c in cols_fin if c in df.columns])
    
    df = df.merge(last_mrr[['account_id', 'mrr_compte', 'ecart_mrr_plan']], on='account_id', how='left')
    df['mrr_compte'] = df['mrr_compte'].fillna(0)
    df['ecart_mrr_plan'] = df['ecart_mrr_plan'].fillna(0)
    
    # 6. Encodage des variables catégorielles
    print("Encodage des variables catégorielles...")
    cat_cols = ['industry', 'country', 'type_plan_actuel']
    
    # Avant d'encoder, on vérifie si les colonnes dummy existent déjà. 
    # Si oui, on les supprime pour éviter les doublons ou erreurs de get_dummies
    existing_dummies = [c for c in df.columns if any(c.startswith(cat + '_') for cat in cat_cols)]
    if existing_dummies:
        df = df.drop(columns=existing_dummies)
    
    # On garde les colonnes originales et on ajoute les dummies en format int (0/1)
    df_encoded = pd.get_dummies(df, columns=cat_cols, prefix=cat_cols, dtype=int)
    
    # Nettoyage final : suppression des colonnes de dates brutes qui ne sont pas utiles pour le ML
    cols_to_drop = ['signup_date', 'dernier_ticket']
    df_final = df_encoded.drop(columns=[c for c in cols_to_drop if c in df_encoded.columns])
    
    # Sauvegarde
    print(f"Sauvegarde de {len(df_final)} lignes avec {len(df_final.columns)} colonnes dans {PATH_PROCESSED}analytics.csv")
    df_final.to_csv(PATH_PROCESSED + 'analytics.csv', index=False)
    print("Terminé avec succès !")

if __name__ == "__main__":
    build_features()
