import pandas as pd
import os
import numpy as np

def clean_data():
    raw_dir = 'data/raw'
    processed_dir = 'data/processed'
    report_path = 'outputs/rapport-nettoyage.md'
    
    if not os.path.exists(processed_dir):
        os.makedirs(processed_dir)
    
    # Chargement initial pour les vérifications croisées
    df_accounts = pd.read_csv(os.path.join(raw_dir, 'ravenstack_accounts.csv'))
    df_churn = pd.read_csv(os.path.join(raw_dir, 'ravenstack_churn_events.csv'))
    df_usage = pd.read_csv(os.path.join(raw_dir, 'ravenstack_feature_usage.csv'))
    df_subs = pd.read_csv(os.path.join(raw_dir, 'ravenstack_subscriptions.csv'))
    df_tickets = pd.read_csv(os.path.join(raw_dir, 'ravenstack_support_tickets.csv'))

    print("Début du nettoyage approfondi...")

    # 1. ravenstack_accounts.csv
    df_accounts['country'] = df_accounts['country'].fillna('Unknown')
    df_accounts['signup_date'] = pd.to_datetime(df_accounts['signup_date'])
    # Incohérence : Aligner le churn_flag avec les événements réels
    churn_ids = df_churn['account_id'].unique()
    df_accounts.loc[df_accounts['account_id'].isin(churn_ids), 'churn_flag'] = True
    df_accounts.to_csv(os.path.join(processed_dir, 'ravenstack_accounts.csv'), index=False)

    # 2. ravenstack_churn_events.csv
    df_churn['feedback_text'] = df_churn['feedback_text'].fillna('No feedback')
    df_churn['churn_date'] = pd.to_datetime(df_churn['churn_date'])
    # Outliers : On conserve refund_amount_usd tel quel (choix stratégique)
    df_churn.to_csv(os.path.join(processed_dir, 'ravenstack_churn_events.csv'), index=False)

    # 3. ravenstack_feature_usage.csv
    # Correction des valeurs négatives si présentes
    df_usage.loc[df_usage['usage_count'] < 0, 'usage_count'] = 0
    df_usage['usage_date'] = pd.to_datetime(df_usage['usage_date'])
    # Outliers : On conserve error_count car c'est un signal de churn
    df_usage.to_csv(os.path.join(processed_dir, 'ravenstack_feature_usage.csv'), index=False)

    # 4. ravenstack_subscriptions.csv
    df_subs['mrr_amount'] = df_subs['mrr_amount'].fillna(0)
    df_subs['arr_amount'] = df_subs['arr_amount'].fillna(0)
    df_subs['start_date'] = pd.to_datetime(df_subs['start_date'])
    df_subs['end_date'] = pd.to_datetime(df_subs['end_date'])
    df_subs.to_csv(os.path.join(processed_dir, 'ravenstack_subscriptions.csv'), index=False)

    # 5. ravenstack_support_tickets.csv
    df_tickets['satisfaction_score'] = df_tickets['satisfaction_score'].fillna(0)
    df_tickets['submitted_at'] = pd.to_datetime(df_tickets['submitted_at'])
    df_tickets['closed_at'] = pd.to_datetime(df_tickets['closed_at'])
    df_tickets.to_csv(os.path.join(processed_dir, 'ravenstack_support_tickets.csv'), index=False)

    print(f"Nettoyage terminé. Les fichiers sont dans {processed_dir}")

if __name__ == "__main__":
    clean_data()

if __name__ == "__main__":
    clean_data()
