# ============================================================
# OBSERVATOIRE DE LA MOBILITÉ — CASABLANCA–SETTAT
# Application Streamlit | Période d'étude : 2021–2025
# ============================================================

from pathlib import Path
import html

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Mobilité Casablanca–Settat",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "mobilite_casa_settat_2021_2025_sources_reelles.csv"

MODE_NAMES = {
    "Tramway_Casa": "Tramway de Casablanca",
    "Busway_Casa": "Busway de Casablanca",
    "TNR_Casa_Settat": "Train Casa–Settat",
    "Autoroute_A3_A31": "Autoroutes A3–A31"
}

PALETTE = [
    "#246A83",  # bleu pétrole
    "#48A6A6",  # turquoise
    "#D69E36",  # doré
    "#6B7FA3",  # bleu gris
    "#9A789A",  # mauve
]

PLOT_TEMPLATE = "plotly_white"


# ============================================================
# 2. DESIGN CSS
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F4F7FA;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #17324D 0%, #214B65 100%);
}

section[data-testid="stSidebar"] * {
    color: #F7FAFC;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] span {
    color: #17324D !important;
}

section[data-testid="stSidebar"] input {
    color: #17324D !important;
}

h1, h2, h3 {
    color: #17324D !important;
    font-weight: 750 !important;
    letter-spacing: -0.35px;
}

h2 {
    border-left: 5px solid #48A6A6;
    padding-left: 13px;
    margin-top: 1.3rem;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E3EAF0;
    border-radius: 15px;
    padding: 17px 18px;
    box-shadow: 0 4px 14px rgba(23, 50, 77, 0.055);
}

div[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #17324D;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #E3EAF0;
    border-radius: 15px;
    padding: 8px;
    box-shadow: 0 4px 14px rgba(23, 50, 77, 0.04);
}

div[data-testid="stDataFrame"] {
    border: 1px solid #E3EAF0;
    border-radius: 12px;
    overflow: hidden;
}

.stDownloadButton button {
    background: #246A83;
    color: white;
    border: 0;
    border-radius: 9px;
    font-weight: 700;
}

.stDownloadButton button:hover {
    background: #17324D;
    color: white;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E3EAF0;
    border-radius: 12px;
}

hr {
    border-color: #DCE5EC;
    margin: 1.6rem 0;
}

.small-muted {
    color: #64748B;
    font-size: 0.91rem;
}

.footer {
    text-align: center;
    color: #718096;
    font-size: 0.82rem;
    padding: 1.5rem 0 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. CHARGEMENT ET PRÉPARATION DES DONNÉES
# ============================================================

@st.cache_data
def load_data(file_path: str):
    data = pd.read_csv(file_path)

    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")

    numeric_columns = [
        "Annee", "Mois", "Trimestre", "Reseau_Km_Reel",
        "Capacite_Infra", "Usagers_ou_Vehicules_Jour_Estime",
        "Indice_Frequentation_Base100", "Temps_Trajet_Moyen_Min",
        "Taux_Saturation_Pct", "Tarif_Moyen_MAD",
        "Indicateur_Macro_Officiel"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    return data


if not DATA_FILE.exists():
    st.error(
        "Fichier CSV introuvable. Place le fichier "
        "'mobilite_casa_settat_2021_2025_sources_reelles.csv' "
        "dans le même dossier que app.py."
    )
    st.stop()

try:
    df = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Impossible de lire le fichier CSV : {error}")
    st.stop()

required_columns = [
    "Date", "Annee", "Segment", "Zone",
    "Usagers_ou_Vehicules_Jour_Estime",
    "Temps_Trajet_Moyen_Min", "Taux_Saturation_Pct"
]

missing_columns = [c for c in required_columns if c not in df.columns]

if missing_columns:
    st.error("Colonnes indispensables absentes : " + ", ".join(missing_columns))
    st.stop()

df["Mode"] = df["Segment"].map(MODE_NAMES).fillna(df["Segment"].astype(str))

if "Statut_Donnee" not in df.columns:
    df["Statut_Donnee"] = "Non renseigné"

if "Source_Reference" not in df.columns:
    df["Source_Reference"] = "Non renseignée"

if "Mois" not in df.columns and df["Date"].notna().any():
    df["Mois"] = df["Date"].dt.month

if "Trimestre" not in df.columns and df["Date"].notna().any():
    df["Trimestre"] = df["Date"].dt.quarter


# ============================================================
# 4. FONCTIONS UTILITAIRES
# ============================================================

def positive_mean(series):
    values = pd.to_numeric(series, errors="coerce").dropna()
    values = values[values > 0]
    return float(values.mean()) if not values.empty else None


def safe_pct_change(first, last):
    if first is None or last is None or first == 0:
        return None
    return ((last - first) / first) * 100


def format_number(value, decimals=1):
    if value is None or pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", " ")


def style_figure(fig, height=390):
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=height,
        colorway=PALETTE,
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=25, r=25, t=65, b=35),
        font=dict(family="DM Sans, Arial", size=12, color="#334155"),
        title=dict(font=dict(size=17, color="#17324D")),
        legend_title_text="Mode de transport",
        hovermode="x unified"
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE5EC")
    fig.update_yaxes(gridcolor="#E9EEF3", zeroline=False)
    return fig


def section_intro(text):
    st.markdown(
        f'<p class="small-muted">{html.escape(text)}</p>',
        unsafe_allow_html=True
    )


# ============================================================
# 5. EN-TÊTE
# ============================================================

st.html("""
<div style="
    background: linear-gradient(115deg, #17324D 0%, #246A83 68%, #48A6A6 100%);
    padding: 34px 36px;
    border-radius: 18px;
    color: white;
    margin-bottom: 18px;
    box-shadow: 0 8px 24px rgba(23,50,77,0.14);
">
    <div style="
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2.5px;
        color: #C9E8EC;
        margin-bottom: 12px;
    ">OBSERVATOIRE TERRITORIAL</div>

    <div style="
        font-size: clamp(25px, 3vw, 38px);
        font-weight: 800;
        line-height: 1.2;
        color: #FFFFFF;
        margin-bottom: 12px;
    ">🚆 MOBILITÉ CASABLANCA–SETTAT</div>

    <div style="
        font-size: 15px;
        color: #E8F2F5;
        max-width: 850px;
        line-height: 1.6;
    ">
        Analyse territoriale des infrastructures, des flux
        et de la performance des transports
    </div>

    <div style="
        margin-top: 19px;
        padding-top: 13px;
        border-top: 1px solid rgba(255,255,255,0.25);
        color: #E8F2F5;
        font-size: 13px;
    ">
        <b>Période d'étude :</b> 2021–2025
        &nbsp;&nbsp; | &nbsp;&nbsp;
        <b>Territoire :</b> Région Casablanca–Settat
    </div>
</div>
""")

st.markdown(
    "Une plateforme interactive pour explorer les tendances de mobilité, "
    "comparer les réseaux et examiner la qualité des données disponibles."
)


# ============================================================
# 6. FILTRES
# ============================================================

st.sidebar.markdown("## 🚆 Navigation")
st.sidebar.caption("OBSERVATOIRE DE LA MOBILITÉ")
st.sidebar.divider()
st.sidebar.markdown("### Filtres d'analyse")

years = sorted(df["Annee"].dropna().astype(int).unique().tolist())
modes = sorted(df["Mode"].dropna().unique().tolist())
zones = sorted(df["Zone"].dropna().astype(str).unique().tolist())
statuses = sorted(df["Statut_Donnee"].dropna().astype(str).unique().tolist())

selected_years = st.sidebar.multiselect(
    "Année",
    options=years,
    default=years,
    key="filter_years"
)

selected_modes = st.sidebar.multiselect(
    "Mode de transport",
    options=modes,
    default=modes,
    key="filter_modes"
)

selected_zones = st.sidebar.multiselect(
    "Zone géographique",
    options=zones,
    default=zones,
    key="filter_zones"
)

months_available = sorted(
    df["Mois"].dropna().astype(int).unique().tolist()
) if "Mois" in df.columns else []

month_labels = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

if months_available:
    selected_months = st.sidebar.multiselect(
        "Mois",
        options=months_available,
        default=months_available,
        format_func=lambda x: month_labels.get(x, str(x)),
        key="filter_months"
    )
else:
    selected_months = []

quarters_available = sorted(
    df["Trimestre"].dropna().astype(int).unique().tolist()
) if "Trimestre" in df.columns else []

if quarters_available:
    selected_quarters = st.sidebar.multiselect(
        "Trimestre",
        options=quarters_available,
        default=quarters_available,
        format_func=lambda x: f"T{x}",
        key="filter_quarters"
    )
else:
    selected_quarters = []

selected_statuses = st.sidebar.multiselect(
    "Statut des données",
    options=statuses,
    default=statuses,
    key="filter_status"
)

use_date_filter = False
date_range = None

valid_dates = df["Date"].dropna()

if not valid_dates.empty:
    with st.sidebar.expander("Période personnalisée", expanded=False):
        use_date_filter = st.checkbox(
            "Activer le filtre par dates",
            value=False,
            key="activate_date_filter"
        )
        date_range = st.date_input(
            "Du ... au ...",
            value=(valid_dates.min().date(), valid_dates.max().date()),
            min_value=valid_dates.min().date(),
            max_value=valid_dates.max().date(),
            key="custom_date_range"
        )

st.sidebar.divider()
st.sidebar.markdown("### Sélection actuelle")

# Application progressive des filtres
filtered_df = df.copy()

filtered_df = filtered_df[filtered_df["Annee"].isin(selected_years)]
filtered_df = filtered_df[filtered_df["Mode"].isin(selected_modes)]
filtered_df = filtered_df[filtered_df["Zone"].astype(str).isin(selected_zones)]
filtered_df = filtered_df[
    filtered_df["Statut_Donnee"].astype(str).isin(selected_statuses)
]

if "Mois" in filtered_df.columns and months_available:
    filtered_df = filtered_df[
        filtered_df["Mois"].isin(selected_months)
    ]

if "Trimestre" in filtered_df.columns and quarters_available:
    filtered_df = filtered_df[
        filtered_df["Trimestre"].isin(selected_quarters)
    ]

if use_date_filter and isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        filtered_df["Date"].dt.date.between(start_date, end_date)
    ]

st.sidebar.metric("Observations sélectionnées", f"{len(filtered_df):,}")
st.sidebar.caption(
    f"{len(selected_years)} année(s) · "
    f"{len(selected_modes)} réseau(x) · "
    f"{len(selected_zones)} zone(s)"
)
st.sidebar.caption("Projet d'analyse de données · 2021–2025")

if filtered_df.empty:
    st.warning(
        "Aucune observation ne correspond à cette combinaison de filtres. "
        "Réactivez certaines années, zones, périodes ou réseaux."
    )
    st.stop()


# ============================================================
# 7. TABLEAU DE BORD STRATÉGIQUE
# ============================================================

st.divider()
st.header("01 — Tableau de bord stratégique")
section_intro(
    "Vue synthétique des observations et des indicateurs disponibles "
    "après application des filtres."
)

total_obs = len(filtered_df)
number_modes = filtered_df["Mode"].nunique()
number_years = filtered_df["Annee"].nunique()

# Distinguer les trois statuts sans compter les observations mixtes deux fois.
status_series = filtered_df["Statut_Donnee"].fillna("").astype(str).str.strip()

official_only = int(
    (status_series == "Reelle_Officielle").sum()
)
ai_only = int(
    (status_series == "Modelisee_IA_sur_Reperes_Reels").sum()
)
mixed = int(
    (status_series == "Reelle_Officielle_et_Modelisee_IA").sum()
)

ia_count = ai_only + mixed
ia_percentage = (ia_count / total_obs * 100) if total_obs else 0
official_count = official_only + mixed

k1, k2, k3, k4 = st.columns(4)
k1.metric("Observations", f"{total_obs:,}")
k2.metric("Réseaux analysés", number_modes)
k3.metric("Années couvertes", number_years)
k4.metric("Observations avec modélisation IA", f"{ia_percentage:.1f}%")

st.caption(
    f"Officielles uniquement : {official_only:,} | "
    f"Modélisées IA uniquement : {ai_only:,} | "
    f"Mixtes : {mixed:,}."
)

st.info(
    "Les volumes d'usagers et de véhicules ne sont pas additionnés "
    "dans un indicateur global : leurs unités et leurs significations "
    "diffèrent selon le réseau."
)


# ============================================================
# 8. DYNAMIQUE TEMPORELLE
# ============================================================

st.divider()
st.header("02 — Dynamique temporelle des déplacements")
section_intro(
    "Évolution mensuelle des flux estimés, du temps de trajet "
    "et du taux de saturation."
)

plot_df = filtered_df.dropna(subset=["Date"]).sort_values("Date")

tab1, tab2, tab3 = st.tabs([
    "Flux de mobilité",
    "Temps de trajet",
    "Taux de saturation"
])

with tab1:
    volume_col = "Usagers_ou_Vehicules_Jour_Estime"
    data = plot_df.dropna(subset=[volume_col])
    fig = px.line(
        data,
        x="Date",
        y=volume_col,
        color="Mode",
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={
            "Date": "Date",
            volume_col: "Usagers ou véhicules / jour (estimés)",
            "Mode": "Réseau"
        },
        title="Évolution mensuelle des flux estimés"
    )
    st.plotly_chart(style_figure(fig), use_container_width=True)
    st.caption(
        "Les flux représentent des usagers pour certains réseaux "
        "et des véhicules pour d'autres. Les niveaux ne sont donc "
        "pas directement comparables."
    )

with tab2:
    time_col = "Temps_Trajet_Moyen_Min"
    data = plot_df.dropna(subset=[time_col])
    fig = px.line(
        data,
        x="Date",
        y=time_col,
        color="Mode",
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={
            "Date": "Date",
            time_col: "Temps moyen (minutes)",
            "Mode": "Réseau"
        },
        title="Évolution mensuelle du temps moyen de trajet"
    )
    st.plotly_chart(style_figure(fig), use_container_width=True)

with tab3:
    sat_col = "Taux_Saturation_Pct"
    data = plot_df.dropna(subset=[sat_col])
    fig = px.line(
        data,
        x="Date",
        y=sat_col,
        color="Mode",
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={
            "Date": "Date",
            sat_col: "Taux de saturation (%)",
            "Mode": "Réseau"
        },
        title="Évolution mensuelle du taux de saturation"
    )
    st.plotly_chart(style_figure(fig), use_container_width=True)


# ============================================================
# 9. COMPARAISON DES RÉSEAUX
# ============================================================

st.divider()
st.header("03 — Analyse comparative de la performance des réseaux")
section_intro(
    "Comparaison des indicateurs moyens. Les valeurs nulles et "
    "manquantes sont exclues des moyennes."
)

comparison_rows = []

for mode in sorted(filtered_df["Mode"].dropna().unique()):
    part = filtered_df[filtered_df["Mode"] == mode]
    comparison_rows.append({
        "Mode de transport": mode,
        "Temps moyen (min)": positive_mean(part["Temps_Trajet_Moyen_Min"]),
        "Saturation moyenne (%)": positive_mean(part["Taux_Saturation_Pct"]),
        "Flux moyen estimé": positive_mean(
            part["Usagers_ou_Vehicules_Jour_Estime"]
        ),
        "Réseau moyen (km)": positive_mean(part["Reseau_Km_Reel"])
        if "Reseau_Km_Reel" in part.columns else None
    })

comparison_df = pd.DataFrame(comparison_rows)

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        comparison_df,
        x="Mode de transport",
        y="Temps moyen (min)",
        color="Mode de transport",
        color_discrete_sequence=PALETTE,
        text_auto=".1f",
        title="Temps moyen de trajet par réseau"
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_figure(fig), use_container_width=True)

with c2:
    fig = px.bar(
        comparison_df,
        x="Mode de transport",
        y="Saturation moyenne (%)",
        color="Mode de transport",
        color_discrete_sequence=PALETTE,
        text_auto=".1f",
        title="Saturation moyenne par réseau"
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_figure(fig), use_container_width=True)

st.subheader("Tableau comparatif")
st.dataframe(
    comparison_df.round(2),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Les indicateurs de flux ne sont pas directement comparables "
    "entre réseaux, car ils peuvent mesurer des usagers ou des véhicules."
)



# ============================================================
# 09 BIS. COMPARATEUR INTERACTIF DE DEUX RÉSEAUX
# ============================================================

st.divider()
st.header("03 bis — Comparateur interactif de deux réseaux")
section_intro(
    "Sélectionnez deux réseaux pour comparer leurs temps de trajet "
    "et leurs taux de saturation. Le comparateur respecte les filtres "
    "de période, de zone et de statut, mais ignore le filtre "
    "« Mode de transport » afin de permettre la comparaison."
)

# Reconstituer le périmètre filtré sans appliquer le filtre des modes.
comparison_scope = df.copy()
comparison_scope = comparison_scope[
    comparison_scope["Annee"].isin(selected_years)
]
comparison_scope = comparison_scope[
    comparison_scope["Zone"].astype(str).isin(selected_zones)
]
comparison_scope = comparison_scope[
    comparison_scope["Statut_Donnee"].astype(str).isin(selected_statuses)
]

if "Mois" in comparison_scope.columns and months_available:
    comparison_scope = comparison_scope[
        comparison_scope["Mois"].isin(selected_months)
    ]

if "Trimestre" in comparison_scope.columns and quarters_available:
    comparison_scope = comparison_scope[
        comparison_scope["Trimestre"].isin(selected_quarters)
    ]

if (
    use_date_filter
    and isinstance(date_range, (tuple, list))
    and len(date_range) == 2
):
    start_date, end_date = date_range
    comparison_scope = comparison_scope[
        comparison_scope["Date"].dt.date.between(start_date, end_date)
    ]

comparison_modes = sorted(
    comparison_scope["Mode"].dropna().unique().tolist()
)

if len(comparison_modes) < 2:
    st.info(
        "Il faut au moins deux réseaux avec des observations dans "
        "les filtres de période, de zone et de statut sélectionnés."
    )
else:
    compare_col1, compare_col2 = st.columns(2)

    with compare_col1:
        compare_mode_1 = st.selectbox(
            "Premier réseau à comparer",
            options=comparison_modes,
            index=0,
            key="interactive_compare_mode_1"
        )

    second_mode_options = [
        mode for mode in comparison_modes if mode != compare_mode_1
    ]

    # Garder une deuxième sélection valide si le premier réseau change.
    default_second_index = 0
    if len(second_mode_options) > 1 and comparison_modes[1] in second_mode_options:
        default_second_index = second_mode_options.index(comparison_modes[1])

    with compare_col2:
        compare_mode_2 = st.selectbox(
            "Deuxième réseau à comparer",
            options=second_mode_options,
            index=default_second_index,
            key="interactive_compare_mode_2"
        )

    compare_data_1 = comparison_scope[
        comparison_scope["Mode"] == compare_mode_1
    ].copy()

    compare_data_2 = comparison_scope[
        comparison_scope["Mode"] == compare_mode_2
    ].copy()

    # Les moyennes excluent les valeurs manquantes et égales à zéro.
    compare_time_1 = positive_mean(
        compare_data_1["Temps_Trajet_Moyen_Min"]
    )
    compare_time_2 = positive_mean(
        compare_data_2["Temps_Trajet_Moyen_Min"]
    )
    compare_sat_1 = positive_mean(
        compare_data_1["Taux_Saturation_Pct"]
    )
    compare_sat_2 = positive_mean(
        compare_data_2["Taux_Saturation_Pct"]
    )

    st.markdown("#### Indicateurs moyens sur la sélection")

    metric_col1, metric_col2 = st.columns(2)

    with metric_col1:
        st.markdown(f"**{compare_mode_1}**")
        st.metric(
            "Temps moyen de trajet",
            f"{compare_time_1:.1f} min"
            if compare_time_1 is not None else "Non disponible"
        )
        st.metric(
            "Taux moyen de saturation",
            f"{compare_sat_1:.1f} %"
            if compare_sat_1 is not None else "Non disponible"
        )
        st.caption(f"{len(compare_data_1):,} observations")

    with metric_col2:
        st.markdown(f"**{compare_mode_2}**")
        st.metric(
            "Temps moyen de trajet",
            f"{compare_time_2:.1f} min"
            if compare_time_2 is not None else "Non disponible"
        )
        st.metric(
            "Taux moyen de saturation",
            f"{compare_sat_2:.1f} %"
            if compare_sat_2 is not None else "Non disponible"
        )
        st.caption(f"{len(compare_data_2):,} observations")

    # Construire les séries annuelles en excluant les valeurs non positives.
    annual_compare_frames = []

    for selected_mode, selected_data in [
        (compare_mode_1, compare_data_1),
        (compare_mode_2, compare_data_2)
    ]:
        annual_selected = selected_data.copy()
        annual_selected["Temps_Trajet_Moyen_Min"] = pd.to_numeric(
            annual_selected["Temps_Trajet_Moyen_Min"],
            errors="coerce"
        )
        annual_selected["Taux_Saturation_Pct"] = pd.to_numeric(
            annual_selected["Taux_Saturation_Pct"],
            errors="coerce"
        )

        annual_time_selected = (
            annual_selected[
                annual_selected["Temps_Trajet_Moyen_Min"] > 0
            ]
            .groupby("Annee")["Temps_Trajet_Moyen_Min"]
            .mean()
        )

        annual_sat_selected = (
            annual_selected[
                annual_selected["Taux_Saturation_Pct"] > 0
            ]
            .groupby("Annee")["Taux_Saturation_Pct"]
            .mean()
        )

        annual_selected_summary = pd.concat(
            [
                annual_time_selected.rename("Temps moyen (min)"),
                annual_sat_selected.rename("Saturation moyenne (%)")
            ],
            axis=1
        ).reset_index()

        annual_selected_summary["Réseau"] = selected_mode
        annual_compare_frames.append(annual_selected_summary)

    annual_compare_df = pd.concat(
        annual_compare_frames,
        ignore_index=True
    )

    st.markdown("#### Évolution annuelle du temps de trajet")

    annual_time_compare = annual_compare_df.dropna(
        subset=["Temps moyen (min)"]
    )

    if not annual_time_compare.empty:
        fig_compare_time = px.line(
            annual_time_compare,
            x="Annee",
            y="Temps moyen (min)",
            color="Réseau",
            markers=True,
            color_discrete_sequence=PALETTE,
            labels={
                "Annee": "Année",
                "Temps moyen (min)": "Temps moyen (minutes)",
                "Réseau": "Réseau"
            },
            title="Comparaison annuelle du temps moyen de trajet"
        )
        st.plotly_chart(
            style_figure(fig_compare_time),
            use_container_width=True
        )
    else:
        st.caption("Aucune donnée positive disponible pour le temps de trajet.")

    st.markdown("#### Évolution annuelle du taux de saturation")

    annual_sat_compare = annual_compare_df.dropna(
        subset=["Saturation moyenne (%)"]
    )

    if not annual_sat_compare.empty:
        fig_compare_sat = px.line(
            annual_sat_compare,
            x="Annee",
            y="Saturation moyenne (%)",
            color="Réseau",
            markers=True,
            color_discrete_sequence=PALETTE,
            labels={
                "Annee": "Année",
                "Saturation moyenne (%)": "Saturation moyenne (%)",
                "Réseau": "Réseau"
            },
            title="Comparaison annuelle du taux moyen de saturation"
        )
        st.plotly_chart(
            style_figure(fig_compare_sat),
            use_container_width=True
        )
    else:
        st.caption("Aucune donnée positive disponible pour la saturation.")

    with st.expander("Afficher les données annuelles du comparateur"):
        st.dataframe(
            annual_compare_df.round(2),
            use_container_width=True,
            hide_index=True
        )

    st.info(
        "Précaution méthodologique : ces résultats sont descriptifs. "
        "Les réseaux ont des fonctions, des capacités et des unités "
        "différentes. Les moyennes ne suffisent pas à établir une "
        "relation de causalité ni à désigner un réseau comme meilleur "
        "dans l'ensemble."
    )


# ============================================================
# 10. TENDANCES ANNUELLES
# ============================================================

st.divider()
st.header("04 — Tendances et trajectoires annuelles")
section_intro(
    "Agrégation annuelle des indicateurs pour observer les tendances "
    "de moyen terme."
)

annual_base = filtered_df.copy()
annual_base = annual_base[annual_base["Annee"].notna()]

annual_time = (
    annual_base[annual_base["Temps_Trajet_Moyen_Min"] > 0]
    .groupby(["Annee", "Mode"], as_index=False)
    ["Temps_Trajet_Moyen_Min"].mean()
)

annual_sat = (
    annual_base[annual_base["Taux_Saturation_Pct"] > 0]
    .groupby(["Annee", "Mode"], as_index=False)
    ["Taux_Saturation_Pct"].mean()
)

c1, c2 = st.columns(2)

with c1:
    fig = px.line(
        annual_time,
        x="Annee",
        y="Temps_Trajet_Moyen_Min",
        color="Mode",
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={
            "Annee": "Année",
            "Temps_Trajet_Moyen_Min": "Minutes",
            "Mode": "Réseau"
        },
        title="Temps moyen annuel par réseau"
    )
    st.plotly_chart(style_figure(fig), use_container_width=True)

with c2:
    fig = px.line(
        annual_sat,
        x="Annee",
        y="Taux_Saturation_Pct",
        color="Mode",
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={
            "Annee": "Année",
            "Taux_Saturation_Pct": "Saturation (%)",
            "Mode": "Réseau"
        },
        title="Saturation annuelle par réseau"
    )
    st.plotly_chart(style_figure(fig), use_container_width=True)

with st.expander("Consulter les tableaux annuels"):
    st.markdown("**Temps moyen annuel**")
    st.dataframe(annual_time.round(2), use_container_width=True, hide_index=True)
    st.markdown("**Saturation annuelle**")
    st.dataframe(annual_sat.round(2), use_container_width=True, hide_index=True)


# ============================================================
# 11. INDICATEURS ET INSIGHTS AUTOMATIQUES
# ============================================================

st.divider()
st.header("05 — Synthèse analytique et principaux constats")
section_intro(
    "Constats descriptifs calculés automatiquement à partir "
    "des données actuellement filtrées."
)

valid_time = comparison_df.dropna(subset=["Temps moyen (min)"])
valid_sat = comparison_df.dropna(subset=["Saturation moyenne (%)"])

ins1, ins2 = st.columns(2)

with ins1:
    st.markdown("#### ⏱️ Temps de trajet")
    if not valid_time.empty:
        high = valid_time.loc[valid_time["Temps moyen (min)"].idxmax()]
        low = valid_time.loc[valid_time["Temps moyen (min)"].idxmin()]
        st.write(
            f"**Moyenne la plus élevée :** {high['Mode de transport']} "
            f"({high['Temps moyen (min)']:.1f} min)."
        )
        st.write(
            f"**Moyenne la plus faible :** {low['Mode de transport']} "
            f"({low['Temps moyen (min)']:.1f} min)."
        )
    else:
        st.caption("Pas assez de données pour calculer cet indicateur.")

with ins2:
    st.markdown("#### 📊 Saturation des réseaux")
    if not valid_sat.empty:
        high = valid_sat.loc[valid_sat["Saturation moyenne (%)"].idxmax()]
        low = valid_sat.loc[valid_sat["Saturation moyenne (%)"].idxmin()]
        st.write(
            f"**Moyenne la plus élevée :** {high['Mode de transport']} "
            f"({high['Saturation moyenne (%)']:.1f} %)."
        )
        st.write(
            f"**Moyenne la plus faible :** {low['Mode de transport']} "
            f"({low['Saturation moyenne (%)']:.1f} %)."
        )
    else:
        st.caption("Pas assez de données pour calculer cet indicateur.")

st.markdown("""
<div style="
    background: #EAF3F6;
    border-left: 4px solid #48A6A6;
    padding: 16px 18px;
    border-radius: 10px;
    color: #29465A;
    margin-top: 12px;
">
<b>Précaution d'interprétation</b><br>
Les écarts entre réseaux doivent être interprétés selon leur fonction,
leur capacité, leur couverture et les caractéristiques des déplacements.
Une moyenne isolée ne permet pas de conclure à elle seule sur la
performance globale d'un mode de transport.
</div>
""", unsafe_allow_html=True)

# Evolution entre première et dernière année disponible pour chaque mode
st.subheader("Évolution entre la première et la dernière année disponible")

change_rows = []

for mode in sorted(filtered_df["Mode"].dropna().unique()):
    mode_data = filtered_df[filtered_df["Mode"] == mode].copy()
    annual_mode = (
        mode_data[mode_data["Temps_Trajet_Moyen_Min"] > 0]
        .groupby("Annee")["Temps_Trajet_Moyen_Min"]
        .mean()
        .dropna()
        .sort_index()
    )

    if len(annual_mode) >= 2:
        first_year = int(annual_mode.index[0])
        last_year = int(annual_mode.index[-1])
        change = safe_pct_change(
            float(annual_mode.iloc[0]),
            float(annual_mode.iloc[-1])
        )
        change_rows.append({
            "Mode": mode,
            "Première année": first_year,
            "Dernière année": last_year,
            "Variation du temps moyen (%)": change
        })

if change_rows:
    change_df = pd.DataFrame(change_rows)
    st.dataframe(change_df.round(2), use_container_width=True, hide_index=True)
    st.caption(
        "Variation calculée entre les première et dernière années "
        "disponibles dans la sélection courante. Elle ne prouve pas "
        "une relation de cause à effet."
    )
else:
    st.caption(
        "Sélectionnez au moins deux années avec des données positives "
        "pour afficher les variations."
    )


# ============================================================
# 12. QUALITÉ ET TRAÇABILITÉ DES DONNÉES
# ============================================================

st.divider()
st.header("06 — Fiabilité, traçabilité et qualité des données")
section_intro(
    "Examen de la provenance, du statut et de la complétude "
    "des observations."
)

q1, q2 = st.columns([1.1, 1])

status_data = (
    filtered_df["Statut_Donnee"]
    .fillna("Non renseigné")
    .replace("", "Non renseigné")
    .value_counts()
    .rename_axis("Statut")
    .reset_index(name="Nombre")
)

status_total = status_data["Nombre"].sum()
status_data["Pourcentage"] = (
    status_data["Nombre"] / status_total * 100
    if status_total else 0
)

with q1:
    fig = px.pie(
        status_data,
        names="Statut",
        values="Nombre",
        hole=0.52,
        color_discrete_sequence=PALETTE,
        title="Répartition des statuts des données"
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(style_figure(fig, 410), use_container_width=True)

with q2:
    st.markdown("#### Répartition détaillée")
    st.dataframe(
        status_data.style.format({"Pourcentage": "{:.1f}%"}),
        use_container_width=True,
        hide_index=True
    )

    source_count = (
        filtered_df["Source_Reference"].dropna().nunique()
        if "Source_Reference" in filtered_df.columns else 0
    )
    st.metric("Références distinctes renseignées", source_count)

st.subheader("Contrôle des valeurs manquantes et nulles")

quality_columns = [
    "Usagers_ou_Vehicules_Jour_Estime",
    "Temps_Trajet_Moyen_Min",
    "Taux_Saturation_Pct"
]

quality_rows = []

for col in quality_columns:
    values = pd.to_numeric(filtered_df[col], errors="coerce")
    quality_rows.append({
        "Indicateur": col,
        "Valeurs manquantes": int(values.isna().sum()),
        "Valeurs égales à zéro": int((values == 0).sum()),
        "Valeurs positives": int((values > 0).sum())
    })

quality_df = pd.DataFrame(quality_rows)
st.dataframe(quality_df, use_container_width=True, hide_index=True)

st.subheader("Références et sources")

source_cols = [
    c for c in ["Mode", "Source_Reference", "Statut_Donnee"]
    if c in filtered_df.columns
]
sources_df = (
    filtered_df[source_cols]
    .drop_duplicates()
    .sort_values(source_cols)
    if source_cols else pd.DataFrame()
)

st.dataframe(sources_df, use_container_width=True, hide_index=True)


# ============================================================
# 13. ESPACES RÉSERVÉS AUX CONTRIBUTIONS DES AUTRES MEMBRES
# ============================================================

st.divider()
st.header("07 — Cartographie territoriale et contributions du groupe")
section_intro(
    "Espaces prévus pour intégrer les productions des autres membres "
    "du projet. Ces sections seront complétées lorsque leurs résultats "
    "seront disponibles."
)

with st.expander("🗺️ Cartographie des infrastructures — contribution du membre 4"):
    st.info(
        "Espace réservé à la carte interactive. "
        "À intégrer ici : code de la carte, coordonnées géographiques "
        "et données validées par le membre responsable."
    )

with st.expander("📈 Analyses complémentaires — contributions des membres"):
    st.info(
        "Espace réservé aux analyses complémentaires : graphiques, "
        "résultats statistiques, interprétations et conclusions "
        "transmis par les autres membres."
    )

with st.expander("📚 Sources complémentaires et documentation du groupe"):
    st.markdown("#### Documents du projet")

    st.markdown("""
    Cet espace permet de centraliser les documents transmis
    par les différents membres du groupe :

    - Rapports et analyses des membres.
    - Sources officielles et références statistiques.
    - Documentation technique et méthodologique.
    - Présentations et livrables finaux.
    """)

    st.markdown("#### Ajouter des documents")

    uploaded_files = st.file_uploader(
        "Importer des documents (PDF, Word, PowerPoint, Excel)",
        type=["pdf", "docx", "pptx", "xlsx"],
        accept_multiple_files=True,
        key="group_documents"
    )

    if uploaded_files:
        st.success(f"{len(uploaded_files)} document(s) importé(s).")

        for file in uploaded_files:
            st.write(f"📄 {file.name}")
            st.download_button(
                label=f"Télécharger {file.name}",
                data=file.getvalue(),
                file_name=file.name,
                key=f"download_{file.name}"
            )

    st.caption(
        "Les fichiers importés sont disponibles pendant la session "
        "en cours. Pour les conserver durablement, un stockage externe "
        "ou une sauvegarde serveur devra être configuré."
    )


# ============================================================
# 14. EXPLORATION ET EXPORTATION
# ============================================================

st.divider()
st.header("08 — Exploration et exportation des données")
section_intro(
    "Consultez les observations correspondant aux filtres actifs "
    "et exportez le sous-ensemble sélectionné."
)

with st.expander("Afficher les données filtrées"):
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

csv_bytes = filtered_df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="⬇️ Télécharger les données filtrées (CSV)",
    data=csv_bytes,
    file_name="mobilite_casa_settat_donnees_filtrees.csv",
    mime="text/csv"
)


# ============================================================
# 15. MÉTHODOLOGIE
# ============================================================

st.divider()
st.header("09 — Cadre méthodologique et périmètre de l'étude")

with st.expander("Méthodologie et précautions d'interprétation"):
    st.markdown("""
**Périmètre géographique :** Région Casablanca–Settat.

**Période d'étude :** 2021–2025.

**Réseaux étudiés :**
- Tramway de Casablanca
- Busway de Casablanca
- Train Casa–Settat
- Autoroutes A3–A31

**Approche analytique :**
- Analyse descriptive des indicateurs.
- Étude des évolutions mensuelles et annuelles.
- Comparaison des réseaux.
- Analyse des temps de trajet et de la saturation.
- Contrôle des statuts, des valeurs manquantes et des références.

**Précautions :**
- Les observations officielles et les observations modélisées ne sont pas équivalentes.
- Les indicateurs de flux peuvent représenter des usagers ou des véhicules.
- Les moyennes excluent les valeurs manquantes et les valeurs égales à zéro.
- Les comparaisons doivent tenir compte des différences de fonction et de couverture des réseaux.
- Les résultats décrivent les données disponibles et ne démontrent pas automatiquement une relation causale.
""")


# ============================================================
# 16. PIED DE PAGE
# ============================================================

st.divider()
st.markdown("""
<div class="footer">
    <b>OBSERVATOIRE DE LA MOBILITÉ — CASABLANCA–SETTAT</b><br><br>
    Projet d'analyse de données · 2021–2025<br>
    Développé avec Python, Streamlit, Pandas et Plotly
</div>
""", unsafe_allow_html=True)
