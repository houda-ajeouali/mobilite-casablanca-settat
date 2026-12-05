# ============================================================
# MOBILITY INSIGHTS — CASABLANCA–SETTAT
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
    page_title="MOBILITY INSIGHTS | Casablanca–Settat",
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

MODE_COLORS = {
    "Tramway de Casablanca": "#168C83",
    "Busway de Casablanca": "#54A66B",
    "Train Casa–Settat": "#F2A541",
    "Autoroutes A3–A31": "#E4775C",
}
PALETTE = list(MODE_COLORS.values()) + ["#173B4D"]
PLOT_TEMPLATE = "plotly_white"


# ============================================================
# 2. DESIGN CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --navy:#173B4D;
  --teal:#168C83;
  --green:#54A66B;
  --amber:#F2A541;
  --coral:#E4775C;
  --ink:#294B57;
  --muted:#647C80;
  --line:#DCE8E5;
  --canvas:#F2F6F5;
}

/* GENERAL */
html, body, [class*="css"] {
  font-family:'DM Sans',Arial,sans-serif;
}

.stApp {
  background:var(--canvas)!important;
  color:var(--ink)!important;
}

.block-container {
  max-width:1520px;
  padding-top:1.8rem;
  padding-bottom:3rem;
}

[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] label,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stCaptionContainer"],
[data-testid="stText"],
.stMarkdown,.stText,.stCaption {
  color:var(--ink);
}

[data-testid="stCaptionContainer"],
.stCaption,.small-muted {
  color:var(--muted)!important;
}

/* TITLES */
h1,h2,h3,h4,h5,h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 {
  color:var(--navy)!important;
  font-weight:750!important;
  letter-spacing:-.35px;
}

h2 {
  border-left:5px solid var(--teal);
  padding-left:13px;
  margin-top:1.3rem;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#173B4D 0%,#102F3D 100%)!important;
  border-right:1px solid rgba(255,255,255,.08);
}

/* Sidebar text */
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stCaption {
  color:#F4FAF8!important;
}

/* SELECTED OBSERVATIONS METRIC */
section[data-testid="stSidebar"] div[data-testid="stMetric"] {
  background:rgba(255,255,255,.10)!important;
  border:1px solid rgba(255,255,255,.18)!important;
  border-radius:14px!important;
  padding:15px!important;
  box-shadow:0 4px 14px rgba(0,0,0,.10);
}

section[data-testid="stSidebar"] div[data-testid="stMetricLabel"],
section[data-testid="stSidebar"] div[data-testid="stMetricLabel"] * {
  color:#DCEAE8!important;
  font-weight:600!important;
}

section[data-testid="stSidebar"] div[data-testid="stMetricValue"],
section[data-testid="stSidebar"] div[data-testid="stMetricValue"] * {
  color:#FFFFFF!important;
  font-weight:800!important;
}

/* Sidebar inputs */
section[data-testid="stSidebar"] [data-baseweb="select"] input,
section[data-testid="stSidebar"] [data-baseweb="select"] span,
section[data-testid="stSidebar"] [data-baseweb="input"] input {
  color:var(--ink)!important;
}

[data-baseweb="popover"] [role="option"],
[data-baseweb="popover"] [role="option"] * {
  color:var(--ink)!important;
  background:#FFFFFF!important;
}

/* KPI CARDS */
div[data-testid="stMetric"] {
  position:relative;
  background:#FFFFFF!important;
  border:1px solid var(--line)!important;
  border-radius:16px;
  padding:18px 19px;
  box-shadow:0 5px 18px rgba(23,59,77,.055);
  overflow:hidden;
}

div[data-testid="stMetric"]:after {
  content:"";
  position:absolute;
  left:0;
  top:0;
  bottom:0;
  width:4px;
  background:var(--teal);
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
  color:var(--muted)!important;
  font-weight:600!important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
  color:var(--navy)!important;
  font-weight:800!important;
}

/* CHARTS */
div[data-testid="stPlotlyChart"] {
  background:#FFFFFF!important;
  border:1px solid var(--line);
  border-radius:16px;
  padding:8px;
  box-shadow:0 5px 18px rgba(23,59,77,.045);
}

/* TABLES */
div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
  background:#FFFFFF!important;
  border:1px solid var(--line);
  border-radius:13px;
  overflow:hidden;
}

/* FILTERS */
[data-baseweb="select"] *,
[data-baseweb="input"] *,
[data-baseweb="textarea"] *,
[data-testid="stDateInput"] *,
[data-testid="stMultiSelect"] * {
  color:var(--ink);
}

input,textarea {
  color:var(--ink)!important;
  background:#FFFFFF!important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
  background:#FFFFFF!important;
  border-color:#C9DAD5!important;
  border-radius:11px!important;
}

.stMultiSelect [data-baseweb="tag"] {
  background:#DDF1ED!important;
  border-radius:8px!important;
}

.stMultiSelect [data-baseweb="tag"] * {
  color:var(--navy)!important;
}

/* BUTTONS */
.stDownloadButton button,
.stButton button {
  background:linear-gradient(100deg,var(--teal),var(--green))!important;
  color:#FFFFFF!important;
  border:0!important;
  border-radius:11px;
  font-weight:700;
  padding:.55rem 1rem;
}

.stDownloadButton button *,
.stButton button * {
  color:#FFFFFF!important;
}

.stDownloadButton button:hover,
.stButton button:hover {
  background:var(--navy)!important;
}

/* ALERTS */
div[data-testid="stAlert"] {
  background:#EAF3F2!important;
  border:1px solid #C9DFD9;
  border-radius:12px;
}

div[data-testid="stAlert"] *,
div[data-testid="stAlert"] p {
  color:var(--ink)!important;
}

/* EXPANDERS */
div[data-testid="stExpander"] {
  background:#FFFFFF!important;
  border:1px solid var(--line);
  border-radius:13px;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary * {
  color:var(--navy)!important;
  font-weight:650;
}

/* TABS */
button[data-baseweb="tab"] {
  color:var(--muted)!important;
  font-weight:650;
}

button[data-baseweb="tab"][aria-selected="true"] {
  color:var(--teal)!important;
  border-bottom-color:var(--teal)!important;
}

/* SEPARATORS */
hr {
  border-color:var(--line);
  margin:1.6rem 0;
}

/* TEXT */
.small-muted {
  color:var(--muted)!important;
  font-size:.91rem;
}

.footer {
  text-align:center;
  color:var(--muted)!important;
  font-size:.82rem;
  padding:1.5rem 0 .5rem;
}

/* METHODOLOGY */
.methodology-section {
  background:#FFFFFF;
  border:1px solid var(--line);
  border-left:5px solid var(--teal);
  border-radius:12px;
  padding:18px 22px;
  color:var(--ink)!important;
}

.methodology-section p,
.methodology-section li,
.methodology-section ul,
.methodology-section strong {
  color:var(--ink)!important;
}

.methodology-section strong,
.methodology-section h3 {
  color:var(--navy)!important;
  font-weight:700!important;
}

.methodology-section li {
  margin-bottom:8px;
  line-height:1.6;
}

.methodology-section ul {
  padding-left:25px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. CHARGEMENT ET PRÉPARATION DES DONNÉES
# ============================================================

@st.cache_data
def load_data(file_path: str):

    data = pd.read_csv(file_path, encoding="utf-8-sig")

    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

    # Colonnes réellement numériques : les colonnes descriptives telles que
    # Capacite_Infra et Indicateur_Macro_Officiel restent textuelles.
    numeric_columns = [
        "Annee",
        "Mois",
        "Reseau_Km_Reel",
        "Usagers_ou_Vehicules_Jour_Estime",
        "Indice_Frequentation_Base100",
        "Temps_Trajet_Moyen_Min",
        "Taux_Saturation_Pct",
        "Tarif_Moyen_MAD",
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    # Le CSV source utilise T1, T2, T3, T4. On les normalise en 1..4
    # car le filtre trimestriel de l'interface attend des entiers.
    if "Trimestre" in data.columns:
        trimestre_num = pd.to_numeric(data["Trimestre"], errors="coerce")
        trimestre_text = (
            data["Trimestre"].astype(str).str.extract(r"([1-4])", expand=False)
        )
        data["Trimestre"] = trimestre_num.fillna(
            pd.to_numeric(trimestre_text, errors="coerce")
        )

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
    "Date",
    "Annee",
    "Segment",
    "Zone",
    "Usagers_ou_Vehicules_Jour_Estime",
    "Temps_Trajet_Moyen_Min",
    "Taux_Saturation_Pct"
]

missing_columns = [
    c for c in required_columns
    if c not in df.columns
]

if missing_columns:

    st.error(
        "Colonnes indispensables absentes : "
        + ", ".join(missing_columns)
    )

    st.stop()


df["Mode"] = (
    df["Segment"]
    .map(MODE_NAMES)
    .fillna(df["Segment"].astype(str))
)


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

    values = pd.to_numeric(
        series,
        errors="coerce"
    ).dropna()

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
    """Applique une base visuelle cohérente sans remplacer les réglages propres au graphique."""
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=height,
        colorway=PALETTE,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=65, r=35, t=78, b=75),
        font=dict(family="DM Sans, Arial, sans-serif", size=13, color="#294B57"),
        title=dict(font=dict(family="DM Sans, Arial, sans-serif", size=19, color="#173B4D")),
        legend=dict(
            font=dict(size=12, color="#294B57"),
            title=dict(font=dict(size=12, color="#173B4D")),
            bgcolor="rgba(255,255,255,0.96)",
            bordercolor="#DCE8E5",
            borderwidth=1,
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#DCE8E5",
            font=dict(family="DM Sans, Arial, sans-serif", color="#173B4D", size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E7EFEC",
        gridwidth=1,
        zeroline=False,
        showline=True,
        linecolor="#C9DAD5",
        tickfont=dict(color="#647C80", size=11),
        title_font=dict(color="#173B4D", size=13),
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E7EFEC",
        gridwidth=1,
        zeroline=False,
        showline=True,
        linecolor="#C9DAD5",
        tickfont=dict(color="#647C80", size=11),
        title_font=dict(color="#173B4D", size=13),
        automargin=True,
    )
    # Text labels, annotations and pie labels must remain legible on white surfaces.
    fig.update_annotations(font=dict(color="#26344D"))
    return fig


def section_intro(text):

    st.markdown(
        f'<p class="small-muted">{html.escape(text)}</p>',
        unsafe_allow_html=True
    )


def styled_table(dataframe):
    """En-tête bleu pétrole et lignes alternées pour les tableaux Pandas."""
    if dataframe is None or dataframe.empty:
        return dataframe
    return dataframe.style.set_table_styles([
        {"selector": "th", "props": [
            ("background-color", "#173B4D"), ("color", "#FFFFFF"),
            ("font-weight", "700"), ("border", "0")
        ]},
        {"selector": "td", "props": [
            ("color", "#294B57"), ("border-bottom", "1px solid #E4ECE9")
        ]},
        {"selector": "tbody tr:nth-child(even)", "props": [
            ("background-color", "#F0F6F4")
        ]},
        {"selector": "tbody tr:nth-child(odd)", "props": [
            ("background-color", "#FFFFFF")
        ]}
    ])


# ============================================================
# 5. EN-TÊTE
# ============================================================

st.html("""
<div style="position:relative;overflow:hidden;background:linear-gradient(112deg,#173B4D 0%,#1D5963 58%,#168C83 100%);
padding:38px 40px;border-radius:20px;color:#FFFFFF;margin-bottom:20px;
box-shadow:0 12px 30px rgba(23,59,77,.16);">
  <div style="position:absolute;right:4%;top:-55px;width:280px;height:280px;border:1px solid rgba(255,255,255,.15);border-radius:50%;"></div>
  <div style="position:absolute;right:10%;top:12px;width:170px;height:170px;border:1px solid rgba(255,255,255,.12);border-radius:50%;"></div>
  <div style="font-size:12px;font-weight:800;letter-spacing:3px;color:#BCE6DE;margin-bottom:13px;">
    CASABLANCA – SETTAT · ANALYTICS DASHBOARD
  </div>
  <div style="font-size:clamp(30px,4vw,46px);font-weight:800;line-height:1.12;letter-spacing:-1px;color:#FFFFFF;margin-bottom:13px;">
    MOBILITY <span style="color:#8ED7C7;">INSIGHTS</span>
  </div>
  <div style="font-size:15px;color:#E8F5F2;max-width:760px;line-height:1.7;">
    Comprendre les flux, comparer les réseaux et suivre la performance de la mobilité dans la région Casablanca–Settat.
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:9px;margin-top:22px;">
    <span style="background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.18);padding:7px 12px;border-radius:30px;font-size:12px;color:#FFFFFF;">2021–2025</span>
    <span style="background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.18);padding:7px 12px;border-radius:30px;font-size:12px;color:#FFFFFF;">4 réseaux étudiés</span>
    <span style="background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.18);padding:7px 12px;border-radius:30px;font-size:12px;color:#FFFFFF;">Data &amp; territoires</span>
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

st.sidebar.markdown("## MOBILITY INSIGHTS")
st.sidebar.caption("CASABLANCA – SETTAT")
st.sidebar.divider()
st.sidebar.markdown("### Filtres d'analyse")


years = sorted(
    df["Annee"].dropna().astype(int).unique().tolist()
)

modes = sorted(
    df["Mode"].dropna().unique().tolist()
)

zones = sorted(
    df["Zone"].dropna().astype(str).unique().tolist()
)

statuses = sorted(
    df["Statut_Donnee"].dropna().astype(str).unique().tolist()
)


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
    1: "Janvier",
    2: "Février",
    3: "Mars",
    4: "Avril",
    5: "Mai",
    6: "Juin",
    7: "Juillet",
    8: "Août",
    9: "Septembre",
    10: "Octobre",
    11: "Novembre",
    12: "Décembre"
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

    with st.sidebar.expander(
        "Période personnalisée",
        expanded=False
    ):

        use_date_filter = st.checkbox(
            "Activer le filtre par dates",
            value=False,
            key="activate_date_filter"
        )

        date_range = st.date_input(
            "Du ... au ...",
            value=(
                valid_dates.min().date(),
                valid_dates.max().date()
            ),
            min_value=valid_dates.min().date(),
            max_value=valid_dates.max().date(),
            key="custom_date_range"
        )


st.sidebar.divider()
st.sidebar.markdown("### Sélection actuelle")


# Application progressive des filtres

filtered_df = df.copy()

filtered_df = filtered_df[
    filtered_df["Annee"].isin(selected_years)
]

filtered_df = filtered_df[
    filtered_df["Mode"].isin(selected_modes)
]

filtered_df = filtered_df[
    filtered_df["Zone"].astype(str).isin(selected_zones)
]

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


if (
    use_date_filter
    and isinstance(date_range, (tuple, list))
    and len(date_range) == 2
):

    start_date, end_date = date_range

    filtered_df = filtered_df[
        filtered_df["Date"].dt.date.between(
            start_date,
            end_date
        )
    ]


st.sidebar.metric(
    "Observations sélectionnées",
    f"{len(filtered_df):,}"
)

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


status_series = (
    filtered_df["Statut_Donnee"]
    .fillna("")
    .astype(str)
    .str.strip()
)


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

ia_percentage = (
    ia_count / total_obs * 100
) if total_obs else 0


k1, k2, k3, k4 = st.columns(4)

k1.metric("Observations", f"{total_obs:,}")

k2.metric("Réseaux analysés", number_modes)

k3.metric("Années couvertes", number_years)

k4.metric(
    "Observations avec modélisation IA",
    f"{ia_percentage:.1f}%"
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


plot_df = (
    filtered_df
    .dropna(subset=["Date"])
    .sort_values("Date")
)


tab1, tab2, tab3 = st.tabs([
    "Flux de mobilité",
    "Temps de trajet",
    "Taux de saturation"
])


with tab1:

    volume_col = "Usagers_ou_Vehicules_Jour_Estime"

    data = plot_df.dropna(subset=[volume_col])

    if data.empty:
        st.info("Aucune donnée de flux disponible pour les filtres sélectionnés.")
    else:
        fig = px.line(
                data,
            x="Date",
            y=volume_col,
            color="Mode",
            markers=True,
            color_discrete_map=MODE_COLORS,
            labels={
                "Date": "Date",
                volume_col: "Usagers ou véhicules / jour (estimés)",
                "Mode": "Réseau"
            },
            title="Évolution mensuelle des flux estimés"
        )

        st.plotly_chart(
            style_figure(fig),
            use_container_width=True
        )

    st.caption(
        "Les flux représentent des usagers pour certains réseaux "
        "et des véhicules pour d'autres. Les niveaux ne sont donc "
        "pas directement comparables."
    )


with tab2:

    time_col = "Temps_Trajet_Moyen_Min"
    data = plot_df.dropna(subset=[time_col])

    if data.empty:
        st.info("Aucune donnée de temps de trajet disponible pour les filtres sélectionnés.")
    else:
        fig = px.line(
            data,
            x="Date",
            y=time_col,
            color="Mode",
            markers=True,
            color_discrete_map=MODE_COLORS,
            labels={
                "Date": "Date",
                time_col: "Temps moyen (minutes)",
                "Mode": "Réseau"
            },
            title="Évolution mensuelle du temps moyen de trajet"
        )
        st.plotly_chart(
            style_figure(fig),
            use_container_width=True
        )


with tab3:

    sat_col = "Taux_Saturation_Pct"
    data = plot_df.dropna(subset=[sat_col])

    if data.empty:
        st.info("Aucune donnée de saturation disponible pour les filtres sélectionnés.")
    else:
        fig = px.line(
            data,
            x="Date",
            y=sat_col,
            color="Mode",
            markers=True,
            color_discrete_map=MODE_COLORS,
            labels={
                "Date": "Date",
                sat_col: "Taux de saturation (%)",
                "Mode": "Réseau"
            },
            title="Évolution mensuelle du taux de saturation"
        )
        st.plotly_chart(
            style_figure(fig),
            use_container_width=True
        )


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

    part = filtered_df[
        filtered_df["Mode"] == mode
    ]

    comparison_rows.append({

        "Mode de transport": mode,

        "Temps moyen (min)": positive_mean(
            part["Temps_Trajet_Moyen_Min"]
        ),

        "Saturation moyenne (%)": positive_mean(
            part["Taux_Saturation_Pct"]
        ),

        "Flux moyen estimé": positive_mean(
            part["Usagers_ou_Vehicules_Jour_Estime"]
        ),

        "Réseau moyen (km)": positive_mean(
            part["Reseau_Km_Reel"]
        ) if "Reseau_Km_Reel" in part.columns else None

    })


comparison_df = pd.DataFrame(comparison_rows)


c1, c2 = st.columns(2)


with c1:

    fig = px.bar(
        comparison_df,
        x="Mode de transport",
        y="Temps moyen (min)",
        color="Mode de transport",
        color_discrete_map=MODE_COLORS,
        text_auto=".1f",
        title="Temps moyen de trajet par réseau"
    )

    fig.update_layout(showlegend=False)
    fig.update_traces(textfont=dict(color="#173B4D", size=12))

    st.plotly_chart(
        style_figure(fig),
        use_container_width=True
    )


with c2:

    fig = px.bar(
        comparison_df,
        x="Mode de transport",
        y="Saturation moyenne (%)",
        color="Mode de transport",
        color_discrete_map=MODE_COLORS,
        text_auto=".1f",
        title="Saturation moyenne par réseau"
    )

    fig.update_layout(showlegend=False)
    fig.update_traces(textfont=dict(color="#173B4D", size=12))

    st.plotly_chart(
        style_figure(fig),
        use_container_width=True
    )


st.subheader("Tableau comparatif")

st.dataframe(
    styled_table(comparison_df.round(2)),
    use_container_width=True,
    hide_index=True
)


st.caption(
    "Les indicateurs de flux ne sont pas directement comparables "
    "entre réseaux, car ils peuvent mesurer des usagers ou des véhicules."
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

annual_base = annual_base[
    annual_base["Annee"].notna()
]


annual_time = (

    annual_base[
        annual_base["Temps_Trajet_Moyen_Min"] > 0
    ]

    .groupby(
        ["Annee", "Mode"],
        as_index=False
    )

    ["Temps_Trajet_Moyen_Min"].mean()

)


annual_sat = (

    annual_base[
        annual_base["Taux_Saturation_Pct"] > 0
    ]

    .groupby(
        ["Annee", "Mode"],
        as_index=False
    )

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
        color_discrete_map=MODE_COLORS,
        labels={
            "Annee": "Année",
            "Temps_Trajet_Moyen_Min": "Minutes",
            "Mode": "Réseau"
        },
        title="Temps moyen annuel par réseau"
    )

    st.plotly_chart(
        style_figure(fig),
        use_container_width=True
    )


with c2:

    fig = px.line(
        annual_sat,
        x="Annee",
        y="Taux_Saturation_Pct",
        color="Mode",
        markers=True,
        color_discrete_map=MODE_COLORS,
        labels={
            "Annee": "Année",
            "Taux_Saturation_Pct": "Saturation (%)",
            "Mode": "Réseau"
        },
        title="Saturation annuelle par réseau"
    )

    st.plotly_chart(
        style_figure(fig),
        use_container_width=True
    )


with st.expander("Consulter les tableaux annuels"):

    st.markdown("**Temps moyen annuel**")

    st.dataframe(
        styled_table(annual_time.round(2)),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Saturation annuelle**")

    st.dataframe(
        styled_table(annual_sat.round(2)),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 11. INDICATEURS ET INSIGHTS AUTOMATIQUES
# ============================================================

st.divider()

st.header("05 — Synthèse analytique et principaux constats")

section_intro(
    "Constats descriptifs calculés automatiquement à partir "
    "des données actuellement filtrées."
)


valid_time = comparison_df.dropna(
    subset=["Temps moyen (min)"]
)

valid_sat = comparison_df.dropna(
    subset=["Saturation moyenne (%)"]
)


ins1, ins2 = st.columns(2)


with ins1:

    st.markdown("#### ⏱️ Temps de trajet")

    if not valid_time.empty:

        high = valid_time.loc[
            valid_time["Temps moyen (min)"].idxmax()
        ]

        low = valid_time.loc[
            valid_time["Temps moyen (min)"].idxmin()
        ]

        st.write(
            f"**Moyenne la plus élevée :** "
            f"{high['Mode de transport']} "
            f"({high['Temps moyen (min)']:.1f} min)."
        )

        st.write(
            f"**Moyenne la plus faible :** "
            f"{low['Mode de transport']} "
            f"({low['Temps moyen (min)']:.1f} min)."
        )

    else:

        st.caption(
            "Pas assez de données pour calculer cet indicateur."
        )


with ins2:

    st.markdown("#### 📊 Saturation des réseaux")

    if not valid_sat.empty:

        high = valid_sat.loc[
            valid_sat["Saturation moyenne (%)"].idxmax()
        ]

        low = valid_sat.loc[
            valid_sat["Saturation moyenne (%)"].idxmin()
        ]

        st.write(
            f"**Moyenne la plus élevée :** "
            f"{high['Mode de transport']} "
            f"({high['Saturation moyenne (%)']:.1f} %)."
        )

        st.write(
            f"**Moyenne la plus faible :** "
            f"{low['Mode de transport']} "
            f"({low['Saturation moyenne (%)']:.1f} %)."
        )

    else:

        st.caption(
            "Pas assez de données pour calculer cet indicateur."
        )


st.html("""
<div style="
    background: #F0E8F6;
    border-left: 4px solid #9273AD;
    padding: 16px 18px;
    border-radius: 10px;
    color: #303B5B;
    margin-top: 12px;
">

<b>Précaution d'interprétation</b><br>

Les écarts entre réseaux doivent être interprétés selon leur fonction,
leur capacité, leur couverture et les caractéristiques des déplacements.
Une moyenne isolée ne permet pas de conclure à elle seule sur la
performance globale d'un mode de transport.

</div>
""")


st.subheader(
    "Évolution entre la première et la dernière année disponible"
)


change_rows = []


for mode in sorted(filtered_df["Mode"].dropna().unique()):

    mode_data = filtered_df[
        filtered_df["Mode"] == mode
    ].copy()

    annual_mode = (

        mode_data[
            mode_data["Temps_Trajet_Moyen_Min"] > 0
        ]

        .groupby("Annee")[
            "Temps_Trajet_Moyen_Min"
        ]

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

    st.dataframe(
        styled_table(change_df.round(2)),
        use_container_width=True,
        hide_index=True
    )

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
        color_discrete_map=MODE_COLORS,
        title="Répartition des statuts des données"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(color="#FFFFFF", size=12)
    )

    st.plotly_chart(
        style_figure(fig, 410),
        use_container_width=True
    )


with q2:

    st.markdown("#### Répartition détaillée")

    st.dataframe(
        status_data.style.format({
            "Pourcentage": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )


    source_count = (

        filtered_df["Source_Reference"].dropna().nunique()

        if "Source_Reference" in filtered_df.columns

        else 0

    )

    st.metric(
        "Références distinctes renseignées",
        source_count
    )


st.subheader("Contrôle des valeurs manquantes et nulles")


quality_columns = [
    "Usagers_ou_Vehicules_Jour_Estime",
    "Temps_Trajet_Moyen_Min",
    "Taux_Saturation_Pct"
]


quality_rows = []


for col in quality_columns:

    values = pd.to_numeric(
        filtered_df[col],
        errors="coerce"
    )

    quality_rows.append({

        "Indicateur": col,

        "Valeurs manquantes": int(values.isna().sum()),

        "Valeurs égales à zéro": int((values == 0).sum()),

        "Valeurs positives": int((values > 0).sum())

    })


quality_df = pd.DataFrame(quality_rows)


st.dataframe(
    quality_df,
    use_container_width=True,
    hide_index=True
)


st.subheader("Références et sources")


source_cols = [
    c for c in [
        "Mode",
        "Source_Reference",
        "Statut_Donnee"
    ]
    if c in filtered_df.columns
]


sources_df = (

    filtered_df[source_cols]

    .drop_duplicates()

    .sort_values(source_cols)

    if source_cols

    else pd.DataFrame()

)


st.dataframe(
    styled_table(sources_df),
    use_container_width=True,
    hide_index=True
)


# ============================================================
# 13. ESPACES RÉSERVÉS AUX CONTRIBUTIONS DES AUTRES MEMBRES
# ============================================================

st.divider()

st.header(
    "07 — Cartographie territoriale et contributions du groupe"
)

section_intro(
    "Espaces prévus pour intégrer les productions des autres membres "
    "du projet. Ces sections seront complétées lorsque leurs résultats "
    "seront disponibles."
)


with st.expander(
    "🗺️ Cartographie des infrastructures — contribution du membre 4"
):

    st.info(
        "Espace réservé à la carte interactive. "
        "À intégrer ici : code de la carte, coordonnées géographiques "
        "et données validées par le membre responsable."
    )


with st.expander(
    "📈 Analyses complémentaires — contributions des membres"
):

    st.info(
        "Espace réservé aux analyses complémentaires : graphiques, "
        "résultats statistiques, interprétations et conclusions "
        "transmis par les autres membres."
    )


with st.expander(
    "📚 Sources complémentaires et documentation du groupe"
):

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

        st.success(
            f"{len(uploaded_files)} document(s) importé(s)."
        )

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
        styled_table(filtered_df),
        use_container_width=True,
        hide_index=True
    )


csv_bytes = filtered_df.to_csv(
    index=False
).encode("utf-8-sig")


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

st.header(
    "09 — Cadre méthodologique et périmètre de l'étude"
)


with st.expander("Méthodologie et précautions d'interprétation"):

    st.html("""
    <div class="methodology-section">

        <h3>Méthodologie et précautions d'interprétation</h3>

        <p>
            <strong>Périmètre géographique :</strong>
            Région Casablanca–Settat.
        </p>

        <p>
            <strong>Période d'étude :</strong>
            2021–2025.
        </p>

        <p><strong>Réseaux étudiés :</strong></p>

        <ul>
            <li>Tramway de Casablanca</li>
            <li>Busway de Casablanca</li>
            <li>Train Casa–Settat</li>
            <li>Autoroutes A3–A31</li>
        </ul>

        <p><strong>Approche analytique :</strong></p>

        <ul>
            <li>Analyse descriptive des indicateurs.</li>
            <li>Étude des évolutions mensuelles et annuelles.</li>
            <li>Comparaison des réseaux.</li>
            <li>Analyse des temps de trajet et de la saturation.</li>
            <li>Contrôle des statuts, des valeurs manquantes et des références.</li>
        </ul>

        <p><strong>Précautions :</strong></p>

        <ul>
            <li>Les observations officielles et les observations modélisées ne sont pas équivalentes.</li>
            <li>Les indicateurs de flux peuvent représenter des usagers ou des véhicules.</li>
            <li>Les moyennes excluent les valeurs manquantes et les valeurs égales à zéro.</li>
            <li>Les comparaisons doivent tenir compte des différences de fonction et de couverture des réseaux.</li>
            <li>Les résultats décrivent les données disponibles et ne démontrent pas automatiquement une relation causale.</li>
        </ul>

    </div>
    """)


# ============================================================
# 16. PIED DE PAGE
# ============================================================

st.divider()

st.html("""
<div class="footer">

    <b>MOBILITY INSIGHTS — CASABLANCA–SETTAT</b>

    <br><br>

    Projet d'analyse de données · 2021–2025

    <br>

    Développé avec Python, Streamlit, Pandas et Plotly

</div>
""")
