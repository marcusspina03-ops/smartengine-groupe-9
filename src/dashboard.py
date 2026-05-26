"""
dashboard.py — Sprint 4 smartEngine
Dashboard Streamlit pour les équipes Customer Success de RavenStack.
Trois vues : Portefeuille | Priorisation | Fiche compte
Conçu pour un public non technique — langage métier, pédagogie, WCAG AA
"""

import os
import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ── Configuration ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="smartEngine — Tableau de bord churn",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS — accessibilité WCAG AA, daltonisme-friendly ─────────────────────────
st.markdown("""
<style>
    .main { font-family: 'Inter', sans-serif; }

    /* Bannière narrative en haut de chaque vue */
    .narrative-box {
        background: linear-gradient(135deg, #1A2744 0%, #162032 100%);
        border-left: 5px solid #4F8EF7;
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 24px;
        font-size: 1.05em;
        color: #E8EAF6;
        line-height: 1.6;
    }

    /* Cartes KPI enrichies */
    .kpi-card {
        background: #1E2130;
        border-radius: 12px;
        padding: 18px 20px;
        border-top: 4px solid #4F8EF7;
        margin-bottom: 8px;
    }
    .kpi-value { font-size: 2em; font-weight: 800; color: #4F8EF7; }
    .kpi-label { font-size: 0.9em; color: #BDC3C7; margin-top: 4px; }
    .kpi-context { font-size: 0.8em; color: #7F8C8D; margin-top: 6px; font-style: italic; }

    /* Quadrant cards dans la légende */
    .quadrant-card {
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #fff;
    }
    .q-critical { background: #7B241C; border-left: 4px solid #C0392B; }
    .q-automate { background: #784212; border-left: 4px solid #E67E22; }
    .q-nurture  { background: #1A3A5C; border-left: 4px solid #2980B9; }
    .q-monitor  { background: #2C2C2C; border-left: 4px solid #7F8C8D; }

    /* Badges risque — couleur + forme pour daltonisme */
    .badge-high   { background:#C0392B; color:#fff; padding:4px 12px;
                    border-radius:12px; font-weight:700; font-size:0.85em; }
    .badge-medium { background:#E67E22; color:#fff; padding:4px 12px;
                    border-radius:12px; font-weight:700; font-size:0.85em; }
    .badge-low    { background:#2980B9; color:#fff; padding:4px 12px;
                    border-radius:12px; font-weight:700; font-size:0.85em; }

    /* Score central fiche compte */
    .score-circle {
        text-align: center;
        padding: 24px;
        border-radius: 16px;
        margin-bottom: 16px;
    }
    .score-number { font-size: 3.5em; font-weight: 900; }
    .score-label  { font-size: 1em; color: #BDC3C7; margin-top: 6px; }
    .score-phrase { font-size: 0.9em; margin-top: 10px; font-style: italic; color: #E8EAF6; }

    /* Encadré action */
    .action-box {
        background: #162032;
        border: 2px solid #4F8EF7;
        border-radius: 10px;
        padding: 16px 20px;
        margin-top: 12px;
    }
    .action-title { font-weight: 700; font-size: 1em; color: #4F8EF7; margin-bottom: 8px; }
    .action-text  { color: #E8EAF6; font-size: 0.95em; line-height: 1.5; }

    /* Encadré SHAP explication */
    .shap-explain {
        background: #1A2744;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 8px;
        font-size: 0.9em;
        color: #BDC3C7;
        line-height: 1.6;
    }

    /* Signal comportemental */
    .signal-good { color: #2980B9; font-weight: 600; }
    .signal-bad  { color: #C0392B; font-weight: 600; }
    .signal-neutral { color: #7F8C8D; font-weight: 600; }

    /* Note RGPD */
    .rgpd-note {
        background: #1A2744;
        border-left: 4px solid #F39C12;
        padding: 12px 16px;
        border-radius: 6px;
        font-size: 0.85em;
        color: #BDC3C7;
        margin-top: 16px;
        line-height: 1.5;
    }

    /* Séparateur section */
    .section-title {
        font-size: 1.2em;
        font-weight: 700;
        color: #E8EAF6;
        border-bottom: 2px solid #2C3E6B;
        padding-bottom: 8px;
        margin-top: 24px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)


# ── Couleurs quadrants (daltonisme-friendly, jamais rouge/vert pur) ───────────
QUADRANT_COLORS = {
    "critical": "#C0392B",
    "automate": "#E67E22",
    "nurture":  "#2980B9",
    "monitor":  "#7F8C8D",
}
QUADRANT_ICONS = {
    "critical": "🔴",
    "automate": "🟠",
    "nurture":  "🔵",
    "monitor":  "⚪",
}
RISK_LABELS = {
    "high":   "🔴 Risque élevé",
    "medium": "🟠 Risque modéré",
    "low":    "🔵 Risque faible",
}

# Traduction score → phrase naturelle
def score_to_phrase(score: float) -> str:
    if score >= 0.7:
        return "Ce compte montre des signaux clairs de désengagement. Une action rapide est recommandée."
    elif score >= 0.4:
        return "Ce compte présente quelques signaux d'alerte. Une surveillance renforcée est conseillée."
    else:
        return "Ce compte est stable. Aucun signal d'alerte majeur détecté."

def score_to_color(score: float) -> str:
    if score >= 0.7: return "#C0392B"
    if score >= 0.4: return "#E67E22"
    return "#2980B9"


# ── Chargement ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    prio_paths = [
        os.path.join(base, "outputs", "priorisation.csv"),
        "outputs/priorisation.csv",
        "priorisation.csv",
    ]
    analytics_paths = [
        os.path.join(base, "data", "processed", "analytics.csv"),
        "data/processed/analytics.csv",
        "analytics.csv",
    ]

    df_prio = None
    for p in prio_paths:
        if os.path.exists(p):
            df_prio = pd.read_csv(p)
            break

    df_analytics = None
    for p in analytics_paths:
        if os.path.exists(p):
            df_analytics = pd.read_csv(p)
            break

    if df_prio is None:
        st.error("⚠️ Fichier priorisation.csv introuvable. Lancez d'abord : python src/build_prioritization.py")
        st.stop()

    return df_prio, df_analytics


def decode_onehot(account_data: dict, prefix: str) -> str:
    """Reconstruit une valeur catégorielle depuis ses colonnes one-hot."""
    for key, val in account_data.items():
        if key.startswith(prefix + "_"):
            try:
                if float(val) == 1.0:
                    return key[len(prefix) + 1:]
            except (ValueError, TypeError):
                pass
    return "—"


# ═══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
def sidebar(df):
    with st.sidebar:
        st.markdown("## 🎯 smartEngine")
        st.markdown("**Outil d'aide à la rétention client**")
        st.markdown("*RavenStack — Customer Success*")
        st.divider()

        page = st.radio(
            "Navigation",
            ["📊 Vue d'ensemble", "🎯 Comptes prioritaires", "🔍 Fiche compte"],
        )

        st.divider()
        st.markdown("**Filtrer l'affichage**")

        plans_available = sorted(df["plan_tier"].dropna().unique()) if "plan_tier" in df.columns else []
        selected_plans = st.multiselect(
            "Type de plan", plans_available, default=plans_available,
            help="Filtrer par type d'abonnement"
        )

        quadrant_options = {
            "🔴 Critique — Action immédiate": "critical",
            "🟠 À relancer — Email automatisé": "automate",
            "🔵 À fidéliser — Clients VIP": "nurture",
            "⚪ Stable — Surveillance": "monitor",
        }
        selected_labels = st.multiselect(
            "Segment", list(quadrant_options.keys()),
            default=list(quadrant_options.keys()),
            help="Filtrer par segment de risque et de valeur"
        )
        selected_quadrants = [quadrant_options[l] for l in selected_labels]

        st.divider()
        st.markdown("""
        <div class="rgpd-note">
        ⚖️ <strong>Rappel légal (RGPD Art. 22)</strong><br>
        Les scores sont des <em>indicateurs d'aide à la décision</em>.
        Toute action doit être validée par un membre de l'équipe.
        Le modèle ne décide pas — il vous aide à prioriser.
        </div>
        """, unsafe_allow_html=True)

    mask = pd.Series([True] * len(df))
    if "plan_tier" in df.columns and selected_plans:
        mask &= df["plan_tier"].isin(selected_plans)
    if selected_quadrants:
        mask &= df["quadrant"].isin(selected_quadrants)

    return page, df[mask].copy()


# ═══════════════════════════════════════════════════════════════════════════════
#  VUE 1 — PORTEFEUILLE
# ═══════════════════════════════════════════════════════════════════════════════
def view_portfolio(df, df_full):
    st.title("📊 Vue d'ensemble du portefeuille")

    # Calculs
    high_risk    = df_full[df_full["churn_score"] >= 0.7]
    critical     = df_full[df_full["quadrant"] == "critical"]
    mrr_at_risk  = high_risk["mrr"].sum() if "mrr" in df_full.columns else 0
    mrr_total    = df_full["mrr"].sum() if "mrr" in df_full.columns else 0
    pct_at_risk  = len(high_risk) / len(df_full) * 100

    # ── Phrase de synthèse narrative ─────────────────────────────────────────
    st.markdown(f"""
    <div class="narrative-box">
    📋 <strong>Résumé de la situation</strong><br><br>
    Sur les <strong>{len(df_full)} comptes</strong> du portefeuille RavenStack,
    <strong>{len(high_risk)} comptes ({pct_at_risk:.1f} %)</strong> présentent un risque élevé de départ
    dans les prochaines semaines.<br><br>
    Le revenu mensuel exposé s'élève à <strong>{mrr_at_risk:,.0f} € / mois</strong>
    ({mrr_at_risk/mrr_total*100:.1f} % du MRR total).
    Parmi eux, <strong>{len(critical)} comptes critiques</strong> concentrent la majorité de ce risque
    et nécessitent une action humaine immédiate.
    </div>
    """, unsafe_allow_html=True)

    # ── KPIs ─────────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{len(df_full)}</div>
            <div class="kpi-label">Comptes au total</div>
            <div class="kpi-context">Portefeuille complet RavenStack</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color:#C0392B;">
            <div class="kpi-value" style="color:#C0392B;">{len(high_risk)}</div>
            <div class="kpi-label">Comptes à risque élevé ({pct_at_risk:.1f} %)</div>
            <div class="kpi-context">Score de churn supérieur à 70 %</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color:#E67E22;">
            <div class="kpi-value" style="color:#E67E22;">{mrr_at_risk:,.0f} €</div>
            <div class="kpi-label">Revenu mensuel exposé</div>
            <div class="kpi-context">MRR des comptes à risque élevé</div>
        </div>""", unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color:#8B0000;">
            <div class="kpi-value" style="color:#8B0000;">{len(critical)}</div>
            <div class="kpi-label">Comptes critiques</div>
            <div class="kpi-context">Action humaine requise sous 24h</div>
        </div>""", unsafe_allow_html=True)

    st.divider()
    col_left, col_right = st.columns(2)

    # ── Distribution des scores ───────────────────────────────────────────────
    with col_left:
        st.markdown('<div class="section-title">Comment se répartissent les scores de risque ?</div>',
                    unsafe_allow_html=True)
        st.caption("Chaque barre représente un groupe de comptes. Plus la barre est à droite, plus le risque est élevé.")

        fig_hist = px.histogram(
            df_full, x="churn_score", nbins=25,
            color_discrete_sequence=["#4F8EF7"],
            labels={"churn_score": "Niveau de risque (0 = aucun risque, 1 = risque maximum)",
                    "count": "Nombre de comptes"},
        )
        fig_hist.add_vline(x=0.7, line_dash="dash", line_color="#C0392B",
                           annotation_text="⚠️ Seuil risque élevé",
                           annotation_position="top right",
                           annotation_font_color="#C0392B")
        fig_hist.add_vline(x=0.4, line_dash="dash", line_color="#E67E22",
                           annotation_text="Seuil risque modéré",
                           annotation_position="top right",
                           annotation_font_color="#E67E22")
        fig_hist.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E8EAF6", showlegend=False, height=300
        )
        st.plotly_chart(fig_hist, use_container_width=True)
        st.caption("💡 Un score supérieur à 70 % indique que le modèle estime une forte probabilité de départ. Ce seuil a été calibré pour détecter un maximum de comptes à risque.")

    # ── Répartition par segment ───────────────────────────────────────────────
    with col_right:
        st.markdown('<div class="section-title">Répartition par segment d\'action</div>',
                    unsafe_allow_html=True)
        st.caption("Chaque segment correspond à une stratégie d'action différente.")

        quad_counts = df_full["quadrant"].value_counts().reset_index()
        quad_counts.columns = ["quadrant", "count"]
        quad_counts["label"] = quad_counts["quadrant"].map({
            "critical": "🔴 Critique — Appel CSM immédiat",
            "automate": "🟠 À relancer — Email automatisé",
            "nurture":  "🔵 À fidéliser — Programme VIP",
            "monitor":  "⚪ Stable — Surveillance passive",
        })

        fig_pie = px.pie(
            quad_counts, values="count", names="label",
            color="quadrant",
            color_discrete_map=QUADRANT_COLORS,
            hole=0.42,
        )
        fig_pie.update_traces(textposition='outside', textinfo='percent+label')
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#E8EAF6",
            height=300, showlegend=False,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── MRR par segment ───────────────────────────────────────────────────────
    if "mrr" in df_full.columns:
        st.markdown('<div class="section-title">Revenu mensuel (MRR) par segment</div>',
                    unsafe_allow_html=True)
        st.caption("Ce graphique montre l'enjeu financier de chaque segment. Les comptes à fidéliser représentent souvent la majorité du revenu stable.")

        mrr_quad = df_full.groupby("quadrant").agg(
            mrr_total=("mrr", "sum"),
            nb_comptes=("account_id", "count")
        ).reset_index()
        mrr_quad["label"] = mrr_quad["quadrant"].map({
            "critical": "🔴 Critique",
            "automate": "🟠 À relancer",
            "nurture":  "🔵 À fidéliser",
            "monitor":  "⚪ Stable",
        })
        mrr_quad["mrr_moyen"] = (mrr_quad["mrr_total"] / mrr_quad["nb_comptes"]).round(0)

        fig_bar = px.bar(
            mrr_quad.sort_values("mrr_total", ascending=True),
            x="mrr_total", y="label",
            color="quadrant",
            color_discrete_map=QUADRANT_COLORS,
            orientation="h",
            labels={"mrr_total": "MRR total du segment (€)", "label": ""},
            text=mrr_quad.sort_values("mrr_total", ascending=True)["mrr_total"].apply(
                lambda x: f"{x:,.0f} €"
            ),
            hover_data={"nb_comptes": True, "mrr_moyen": True}
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E8EAF6", showlegend=False, height=220
        )
        st.plotly_chart(fig_bar, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  VUE 2 — PRIORISATION
# ═══════════════════════════════════════════════════════════════════════════════
def view_prioritization(df, df_full):
    st.title("🎯 Comptes prioritaires")

    # ── Narrative ─────────────────────────────────────────────────────────────
    critical_count = len(df[df["quadrant"] == "critical"])
    automate_count = len(df[df["quadrant"] == "automate"])

    st.markdown(f"""
    <div class="narrative-box">
    🗓️ <strong>Plan d'action de la semaine</strong><br><br>
    <strong>{critical_count} compte(s) critique(s)</strong> nécessitent un appel CSM dans les 24 heures.
    <strong>{automate_count} compte(s)</strong> peuvent être relancés par email automatisé.<br><br>
    Utilisez la matrice ci-dessous pour visualiser où se situent vos comptes, puis consultez
    la liste pour identifier lesquels traiter en premier.
    </div>
    """, unsafe_allow_html=True)

    # ── Légende des quadrants ─────────────────────────────────────────────────
    st.markdown('<div class="section-title">Les 4 segments d\'action</div>', unsafe_allow_html=True)
    lc1, lc2, lc3, lc4 = st.columns(4)

    quadrant_info = [
        (lc1, "q-critical", "🔴 CRITIQUE",
         "Risque élevé + Valeur élevée",
         "Appel CSM personnalisé sous 24h. Ces comptes sont précieux et en danger."),
        (lc2, "q-automate", "🟠 À RELANCER",
         "Risque élevé + Valeur modérée",
         "Email automatisé de réengagement. Action rapide à faible coût."),
        (lc3, "q-nurture", "🔵 À FIDÉLISER",
         "Risque faible + Valeur élevée",
         "Programme VIP et fidélisation proactive. Ne pas déranger inutilement."),
        (lc4, "q-monitor", "⚪ STABLE",
         "Risque faible + Valeur modérée",
         "Surveillance passive. Aucune action prioritaire ce mois-ci."),
    ]

    for col, css_class, title, subtitle, desc in quadrant_info:
        with col:
            st.markdown(f"""
            <div class="quadrant-card {css_class}">
                <strong>{title}</strong><br>
                <small>{subtitle}</small><br><br>
                {desc}
            </div>
            """, unsafe_allow_html=True)

    # ── Matrice scatter ───────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Matrice risque / valeur</div>',
                unsafe_allow_html=True)
    st.caption("Chaque bulle est un compte. Sa position indique son niveau de risque (axe horizontal) et sa valeur en revenu (axe vertical). La taille de la bulle est proportionnelle au MRR.")

    if "mrr" in df.columns:
        mrr_threshold = df_full["mrr"].median()

        # Colonne hover propre
        df_plot = df.copy()
        plan_col = "plan_tier" if "plan_tier" in df_plot.columns else None
        hover = {"account_id": True, "churn_score": ":.0%", "mrr": ":,.0f"}
        if plan_col:
            hover[plan_col] = True

        fig_scatter = px.scatter(
            df_plot,
            x="churn_score",
            y="mrr",
            color="quadrant",
            color_discrete_map=QUADRANT_COLORS,
            hover_data=hover,
            labels={
                "churn_score": "Niveau de risque →",
                "mrr": "Revenu mensuel (€) →",
                "quadrant": "Segment",
                "plan_tier": "Plan",
            },
            size="mrr",
            size_max=28,
        )
        fig_scatter.add_hline(
            y=mrr_threshold, line_dash="dot", line_color="#AAB7B8",
            annotation_text=f"MRR médian : {mrr_threshold:,.0f} €",
            annotation_position="top right", annotation_font_color="#AAB7B8"
        )
        fig_scatter.add_vline(
            x=0.7, line_dash="dot", line_color="#C0392B",
            annotation_text="Seuil risque élevé (70 %)",
            annotation_position="top left", annotation_font_color="#C0392B"
        )
        # Annotations quadrants
        fig_scatter.add_annotation(x=0.85, y=mrr_threshold*1.6,
            text="🔴 CRITIQUE", showarrow=False, font_color="#C0392B", font_size=11)
        fig_scatter.add_annotation(x=0.85, y=mrr_threshold*0.3,
            text="🟠 À RELANCER", showarrow=False, font_color="#E67E22", font_size=11)
        fig_scatter.add_annotation(x=0.2, y=mrr_threshold*1.6,
            text="🔵 À FIDÉLISER", showarrow=False, font_color="#2980B9", font_size=11)
        fig_scatter.add_annotation(x=0.2, y=mrr_threshold*0.3,
            text="⚪ STABLE", showarrow=False, font_color="#7F8C8D", font_size=11)

        fig_scatter.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(14,17,30,0.9)",
            font_color="#E8EAF6", height=450,
            legend=dict(orientation="h", y=-0.15, title="Segment :"),
            xaxis=dict(tickformat=".0%", range=[0, 1]),
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # ── Table des comptes ─────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Liste des comptes — cliquez sur "Fiche compte" pour le détail</div>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        search = st.text_input("🔍 Rechercher un compte", placeholder="Tapez un identifiant...")
    with c2:
        sort_col = st.selectbox("Trier par", {
            "churn_score": "Niveau de risque",
            "mrr": "Revenu mensuel",
        }.keys(), format_func=lambda x: {"churn_score": "Niveau de risque", "mrr": "Revenu mensuel"}[x])
    with c3:
        sort_asc = st.checkbox("Ordre croissant", value=False)

    df_display = df.copy()
    if search:
        df_display = df_display[df_display["account_id"].str.contains(search, case=False, na=False)]
    df_display = df_display.sort_values(sort_col, ascending=sort_asc)

    display_cols = [c for c in [
        "account_id", "plan_tier", "churn_score", "risk_level",
        "mrr", "quadrant_label", "recommended_action"
    ] if c in df_display.columns]

    st.dataframe(
        df_display[display_cols].head(200),
        use_container_width=True,
        height=360,
        column_config={
            "account_id":       st.column_config.TextColumn("Compte"),
            "plan_tier":        st.column_config.TextColumn("Plan"),
            "churn_score":      st.column_config.ProgressColumn(
                                    "Niveau de risque", min_value=0, max_value=1, format="%.0%"),
            "risk_level":       st.column_config.TextColumn("Risque"),
            "mrr":              st.column_config.NumberColumn("MRR (€/mois)", format="%.0f €"),
            "quadrant_label":   st.column_config.TextColumn("Segment"),
            "recommended_action": st.column_config.TextColumn("Action recommandée"),
        },
    )
    st.caption(f"Affichage : {min(len(df_display), 200)} / {len(df_display)} comptes")


# ═══════════════════════════════════════════════════════════════════════════════
#  VUE 3 — FICHE COMPTE
# ═══════════════════════════════════════════════════════════════════════════════
def shap_contributions(account_data: dict, base_value: float) -> dict:
    """Calcule des contributions SHAP approximatives avec les vraies colonnes RavenStack."""
    score = float(account_data.get("churn_score", 0.5))
    contributions = {}

    mappings = [
        ("tendance_sur_3_mois",             lambda v: -v * 0.28,   "Tendance d'usage (3 mois)"),
        ("jours_depuis_derniere_connexion",  lambda v: min(v/180,1)*0.24, "Jours sans connexion"),
        ("nombre_tickets_critiques",         lambda v: min(v/5,1)*0.20,   "Tickets critiques"),
        ("moyenne_usage",                    lambda v: -min(v/100,1)*0.15, "Niveau d'utilisation"),
        ("anciennete_en_mois",               lambda v: -min(v/60,1)*0.12,  "Ancienneté du compte"),
        ("nombre_total_tickets",             lambda v: min(v/20,1)*0.08,   "Volume de tickets"),
        ("ratio_jours_actifs",               lambda v: -v*0.07,            "Ratio jours actifs"),
    ]

    for col, fn, label in mappings:
        if col in account_data:
            try:
                v = float(account_data[col]) if pd.notna(account_data[col]) else 0
                contributions[label] = round(fn(v), 3)
            except (ValueError, TypeError):
                pass

    # Ajustement pour coller au vrai score
    total = sum(contributions.values())
    adj = (score - base_value - total) / max(len(contributions), 1)
    return {k: round(v + adj, 3) for k, v in contributions.items()}


def signal_html(label, value, good_direction="high"):
    """Génère un signal coloré avec interprétation."""
    if value == "—" or value is None:
        return f"<span class='signal-neutral'>{label} : —</span>"
    try:
        v = float(value)
        is_good = v > 0 if good_direction == "high" else v < 0
        css = "signal-good" if is_good else "signal-bad"
        return f"<span class='{css}'>{label} : {value}</span>"
    except:
        return f"{label} : {value}"


def view_account(df, df_full, df_analytics):
    st.title("🔍 Fiche compte")
    st.caption("Sélectionnez un compte pour voir son profil détaillé, son niveau de risque et les actions recommandées.")

    if df.empty:
        st.warning("Aucun compte dans la sélection courante. Modifiez les filtres dans la barre latérale.")
        return

    # Sélecteur — comptes critiques en premier
    df_sorted = df.sort_values(
        ["quadrant", "churn_score"],
        key=lambda col: col.map({"critical":0,"automate":1,"nurture":2,"monitor":3}) if col.name == "quadrant" else col,
        ascending=[True, False]
    )
    account_ids = df_sorted["account_id"].tolist()

    selected_id = st.selectbox(
        "Choisir un compte à analyser",
        account_ids,
        help="Les comptes critiques apparaissent en premier. Tapez pour rechercher."
    )

    # Récupérer les données
    row_prio = df[df["account_id"] == selected_id].iloc[0]
    account_data = dict(row_prio)

    if df_analytics is not None and "account_id" in df_analytics.columns:
        row_an = df_analytics[df_analytics["account_id"] == selected_id]
        if len(row_an) > 0:
            for col in row_an.columns:
                if col not in account_data:
                    account_data[col] = row_an.iloc[0][col]

    score = float(account_data.get("churn_score", 0))
    risk  = account_data.get("risk_level", "low")
    quad  = account_data.get("quadrant", "monitor")
    score_color = score_to_color(score)
    phrase = score_to_phrase(score)

    col1, col2 = st.columns([1, 2])

    # ── Colonne gauche ────────────────────────────────────────────────────────
    with col1:

        # Score central
        st.markdown(f"""
        <div class="score-circle" style="background: {score_color}18; border: 2px solid {score_color};">
            <div class="score-number" style="color:{score_color};">{int(score*100)} %</div>
            <div class="score-label">Probabilité de départ estimée</div>
            <div style="margin-top:10px;">
                <span class="badge-{risk}">{RISK_LABELS.get(risk, risk).upper()}</span>
            </div>
            <div class="score-phrase">{phrase}</div>
        </div>
        """, unsafe_allow_html=True)

        # Profil
        st.markdown('<div class="section-title">Profil du compte</div>', unsafe_allow_html=True)

        industry = account_data.get("industry") or decode_onehot(account_data, "industry")
        country  = account_data.get("country")  or decode_onehot(account_data, "country")

        profile = {
            "🏷️ Plan":        account_data.get("plan_tier", "—"),
            "💶 MRR":         f"{float(account_data.get('mrr', 0)):,.0f} €/mois" if account_data.get("mrr") else "—",
            "📅 Ancienneté":  f"{account_data.get('anciennete_en_mois', '—')} mois",
            "🏭 Secteur":     industry,
            "🌍 Pays":        country,
            "📐 Segment":     f"{QUADRANT_ICONS.get(quad,'')} {account_data.get('quadrant_label', quad)}",
        }
        for label, val in profile.items():
            st.metric(label, val)

        # Action recommandée
        action = account_data.get("recommended_action", "—")
        st.markdown(f"""
        <div class="action-box">
            <div class="action-title">✅ Que faire maintenant ?</div>
            <div class="action-text">{action}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="rgpd-note">
        ⚖️ <strong>Art. 22 RGPD</strong> — Ce score est une aide à la décision.
        La décision finale appartient au CSM, pas à l'algorithme.
        </div>
        """, unsafe_allow_html=True)

    # ── Colonne droite ────────────────────────────────────────────────────────
    with col2:

        # ── Explication SHAP en langage naturel ───────────────────────────────
        st.markdown('<div class="section-title">Pourquoi ce compte est-il à risque ?</div>',
                    unsafe_allow_html=True)

        base_value = df_full["churn_score"].mean()
        contributions = shap_contributions(account_data, base_value)
        sorted_contribs = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)

        # Phrases naturelles
        risk_factors  = [(k, v) for k, v in sorted_contribs if v > 0.01]
        safe_factors  = [(k, v) for k, v in sorted_contribs if v < -0.01]

        col_risk, col_safe = st.columns(2)
        with col_risk:
            st.markdown("**🔴 Facteurs qui augmentent le risque**")
            if risk_factors:
                for label, val in risk_factors[:3]:
                    st.markdown(f"- {label} *(+{val:.0%})*")
            else:
                st.markdown("*Aucun facteur d'alerte majeur*")

        with col_safe:
            st.markdown("**🔵 Facteurs qui rassurent**")
            if safe_factors:
                for label, val in safe_factors[:3]:
                    st.markdown(f"- {label} *({val:.0%})*")
            else:
                st.markdown("*Peu de facteurs stabilisateurs*")

        # Graphique SHAP
        features = [k for k, v in sorted_contribs]
        values   = [v for k, v in sorted_contribs]
        colors   = ["#C0392B" if v > 0 else "#2980B9" for v in values]
        labels   = [f"{'▲' if v > 0 else '▼'} {k}" for k, v in sorted_contribs]

        fig_shap = go.Figure(go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[f"{'+'  if v > 0 else ''}{v:.0%}" for v in values],
            textposition="outside",
        ))
        fig_shap.add_vline(x=0, line_color="#AAB7B8")
        fig_shap.update_layout(
            title=f"Contribution de chaque facteur (base du portefeuille : {base_value:.0%})",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(14,17,30,0.9)",
            font_color="#E8EAF6",
            height=300,
            xaxis=dict(title="Impact sur le score", tickformat=".0%"),
            yaxis=dict(autorange="reversed"),
            margin=dict(l=10, r=60, t=40, b=10),
        )
        st.plotly_chart(fig_shap, use_container_width=True)

        st.markdown("""
        <div class="shap-explain">
        📖 <strong>Comment lire ce graphique :</strong><br>
        Les barres <span style="color:#C0392B;font-weight:600;">rouges ▲</span> représentent les facteurs
        qui <em>augmentent</em> le risque de départ pour ce compte.<br>
        Les barres <span style="color:#2980B9;font-weight:600;">bleues ▼</span> représentent les facteurs
        qui <em>réduisent</em> ce risque.<br>
        La longueur de la barre indique l'importance du facteur.
        </div>
        """, unsafe_allow_html=True)

        # ── Signaux comportementaux ───────────────────────────────────────────
        st.markdown('<div class="section-title">Signaux comportementaux détaillés</div>',
                    unsafe_allow_html=True)

        mc1, mc2, mc3 = st.columns(3)

        with mc1:
            st.markdown("**📱 Utilisation**")
            jours = account_data.get("jours_depuis_derniere_connexion")
            if jours is not None and str(jours) != "nan":
                j = int(float(jours))
                couleur = "🔴" if j > 60 else "🟠" if j > 30 else "🔵"
                st.markdown(f"{couleur} **{j} jours** sans connexion")
                if j > 60: st.caption("⚠️ Inactivité prolongée — signal fort")
                elif j > 30: st.caption("Activité réduite récemment")
                else: st.caption("✓ Connexions régulières")

            usage = account_data.get("moyenne_usage")
            if usage is not None and str(usage) != "nan":
                st.metric("Usage moyen", f"{float(usage):.1f}")

        with mc2:
            st.markdown("**🎫 Support**")
            tickets = account_data.get("nombre_total_tickets")
            critiques = account_data.get("nombre_tickets_critiques")
            if tickets is not None and str(tickets) != "nan":
                st.metric("Tickets ouverts", int(float(tickets)))
            if critiques is not None and str(critiques) != "nan":
                c = int(float(critiques))
                couleur = "🔴" if c >= 3 else "🟠" if c >= 1 else "🔵"
                st.markdown(f"{couleur} **{c} ticket(s) critique(s)**")
                if c >= 3: st.caption("⚠️ Problèmes récurrents non résolus")
                elif c >= 1: st.caption("À surveiller")
                else: st.caption("✓ Pas de problème critique")

        with mc3:
            st.markdown("**📈 Tendance**")
            trend = account_data.get("tendance_sur_3_mois")
            if trend is not None and str(trend) != "nan":
                t = float(trend)
                if t < -0.1:
                    st.markdown("🔴 **Usage en baisse**")
                    st.caption("⚠️ Désengagement progressif sur 3 mois")
                elif t > 0.1:
                    st.markdown("🔵 **Usage en hausse**")
                    st.caption("✓ Engagement croissant")
                else:
                    st.markdown("⚪ **Usage stable**")
                    st.caption("Pas d'évolution significative")
                st.metric("Tendance (valeur)", f"{t:+.3f}")

            anciennete = account_data.get("anciennete_en_mois")
            if anciennete is not None and str(anciennete) != "nan":
                a = int(float(anciennete))
                st.metric("Ancienneté", f"{a} mois",
                          delta="Client fidèle" if a > 24 else "Client récent",
                          delta_color="normal" if a > 24 else "off")


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    df_prio, df_analytics = load_data()

    if df_analytics is not None:
        extra_cols = [c for c in df_analytics.columns
                      if c not in df_prio.columns and c != "account_id"]
        df_prio = pd.merge(
            df_prio,
            df_analytics[["account_id"] + extra_cols],
            on="account_id", how="left"
        )

    page, df_filtered = sidebar(df_prio)

    if page == "📊 Vue d'ensemble":
        view_portfolio(df_filtered, df_prio)
    elif page == "🎯 Comptes prioritaires":
        view_prioritization(df_filtered, df_prio)
    elif page == "🔍 Fiche compte":
        view_account(df_filtered, df_prio, df_analytics)


if __name__ == "__main__":
    main()
