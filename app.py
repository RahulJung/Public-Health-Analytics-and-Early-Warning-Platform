import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# # 1. Resolve the project root so app.py can import local src modules.
# 2. Load environment variables such as OPENAI_API_KEY from .env.
# 3. Build the Streamlit dashboard from processed surveillance data.
ROOT = Path(__file__).resolve().parent
PAPER_PDF = ROOT / "docs/Public_Health_Analytics_Modernization_White_Paper.pdf"
ARCHITECTURE = ROOT / "docs/whitepaper_assets/source_architecture.png"
sys.path.append(str(ROOT))
load_dotenv(ROOT / ".env")

from src.config import ROOT_DIR, load_config
from src.refresh import refresh_if_due
from src.timekeeping import display_refresh, reporting_date
from src.visualization import plot_trend_with_anomalies, plot_national_overview, plot_forecast
from src.geospatial import STATE_CENTROIDS, latest_geospatial_risk, plot_geospatial_risk
from src.hl7_generator import generate_hl7_batch
from src.nlp_classifier import classify_chief_complaint


APP_TITLE = "Public Syndromic Surveillance Platform"
DISCLAIMER = (
    "This prototype is an independent research and portfolio project using public aggregate or synthetic data. "
    "It is not an official system of HHS, CDC, WHO, NSSP, BioSense, ESSENCE, or any government agency. "
    "It is not intended for clinical decision-making or operational public health response."
)
OFFICIAL_REFERENCES = {
    "HHS Emergency Preparedness & Response": "https://www.hhs.gov/programs/emergency-preparedness/index.html",
    "CDC National Syndromic Surveillance Program": "https://www.cdc.gov/nssp/",
    "CDC BioSense Platform": "https://www.cdc.gov/nssp/php/about/about-nssp-and-the-biosense-platform.html",
    "CDC ESSENCE": "https://www.cdc.gov/nssp/php/onboarding-toolkits/essence.html",
    "CDC Data Modernization": "https://www.cdc.gov/data-modernization/php/about/index.html",
    "WHO Public Health Surveillance": "https://www.who.int/westernpacific/menu/mega-menu/emergencies/surveillance",
    "WHO Epidemic Intelligence": "https://www.who.int/initiatives/eios",
    "USAGov Disasters and Emergencies": "https://www.usa.gov/disasters-and-emergencies",
    "CDC Public Health Efficiency": "https://www.cdc.gov/public-health-data-strategy/php/story/using-ai-to-improve-public-health-efficiency.html",
}


st.set_page_config(page_title=APP_TITLE, layout="wide")


# Define one global visual system for the surveillance product UI.
st.markdown(
    """
    <style>
    .stApp {background: #f4f7f6;}
    [data-testid="stSidebar"] [data-testid="stMetricValue"] {
        font-size: 1.2rem;
        line-height: 1.5;
    }
    .block-container {padding-top: 4rem; max-width: 1240px;}
    h1, h2, h3, h4 {color: #1f2933;}
    .masthead {
        padding: 0.5rem 0 0.25rem;
    }
    .masthead h1 {
        font-size: clamp(1.55rem, 3vw, 2.15rem);
        line-height: 1.18;
        padding: 0;
        margin: 0;
        color: #143e3b;
    }
    .masthead p {
        margin: 0.4rem 0 0;
        color: #48615f;
    }
    .section-heading {
        color: #1f2933;
        border-left: 5px solid #0f766e;
        padding-left: 10px;
        margin: 18px 0 10px 0;
        font-size: 1.2rem;
        font-weight: 750;
    }
    .summary-card {
        background: #ffffff;
        border: 1px solid #d8dfdd;
        border-radius: 8px;
        padding: 16px;
        min-height: 128px;
        box-shadow: 0 1px 2px rgba(31, 41, 51, 0.06);
    }
    .summary-card h4 {
        margin: 0 0 8px 0;
        color: #1f2933;
        font-size: 1rem;
    }
    .summary-card p, .small-note {
        color: #52605c;
        font-size: 0.94rem;
        line-height: 1.45;
        margin: 0;
    }
    .reference-box {
        background: #ffffff;
        border: 1px solid #d8dfdd;
        border-radius: 8px;
        padding: 14px 16px;
        margin-top: 12px;
    }
    /* Keep every destination visible, including when the sidebar is open. */
    .stTabs [role="tablist"] {
        display: grid !important;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 0.45rem;
        height: auto;
        padding: 0.25rem 0.15rem 0.85rem;
        overflow: visible;
        border-bottom: 1px solid #c9d9d6;
    }
    .stTabs .stTabs [role="tablist"] {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {display: none;}
    .stTabs button[role="tab"] {
        width: 100%;
        min-width: 0;
        height: auto;
        min-height: 3.15rem;
        padding: 0.65rem 0.35rem;
        justify-content: center;
        background: #fff;
        border: 1px solid #a9c5c0;
        border-radius: 0.6rem;
        color: #204c48;
        cursor: pointer;
    }
    .stTabs button[role="tab"] p {
        font-size: 1rem;
        line-height: 1.25;
        font-weight: 650;
        color: inherit;
        white-space: normal;
        text-align: center;
    }
    .stTabs button[role="tab"]:hover {
        background: #dff3ee;
        border-color: #0f766e;
    }
    .stTabs button[role="tab"]:focus-visible {
        outline: 3px solid #2563eb;
        outline-offset: 2px;
    }
    @media (max-width: 850px) {
        .stTabs [role="tablist"], .stTabs .stTabs [role="tablist"] {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    /* Streamlit's newer radio control uses React Aria containers. */
    :is(.st-key-analysis_view, .st-key-dashboard_page),
    :is(.st-key-analysis_view, .st-key-dashboard_page) :is(.stRadio, [role="radiogroup"], [data-testid="stRadioOption"]) {
        width: 100%;
        max-width: 100%;
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) [data-testid="stRadioOption"] > div {
        width: 100%;
        justify-content: center;
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) [data-testid="stRadioOption"] > div > div:first-child:not([data-testid="stMarkdownContainer"]) {
        display: none;
    }
    /* Selectable navigation reports the active page back to Python. */
    :is(.st-key-analysis_view, .st-key-dashboard_page) [role="radiogroup"] {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: .45rem;
    }
    .st-key-dashboard_page [role="radiogroup"] {
        grid-template-columns: repeat(5, minmax(0, 1fr));
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]) {
        margin: 0;
        min-height: 3rem;
        padding: .55rem .3rem;
        justify-content: center;
        text-align: center;
        background: white;
        border: 1px solid #a9c5c0;
        border-radius: .6rem;
        color: #204c48;
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]) p {
        color: inherit;
        font-size: 1rem;
        font-weight: 650;
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]) > div:first-child {
        position: absolute;
        opacity: 0;
    }
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]):hover {
        border-color: #08645e;
        background: #dff3ee;
    }
    .stTabs button[role="tab"][aria-selected="true"],
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]):has(input:checked) {
        --active-ink: #10534e;
        background: #d9f3ed;
        border-color: #32988a;
        box-shadow: inset 0 -3px #238478;
        color: var(--active-ink);
    }
    .st-key-analysis_view label:is([data-baseweb="radio"], [data-testid="stRadioOption"]):has(input:checked) {
        --active-ink: #174a78;
        background: #e1efff;
        border-color: #6398cb;
        box-shadow: inset 0 -3px #447fb7;
    }
    .stTabs button[role="tab"][aria-selected="true"] p,
    :is(.st-key-analysis_view, .st-key-dashboard_page) label:is([data-baseweb="radio"], [data-testid="stRadioOption"]):has(input:checked) p {
        color: var(--active-ink);
    }
    label:is([data-baseweb="radio"], [data-testid="stRadioOption"]):has(input:focus-visible) {outline: 3px solid #2563eb;}
    @media (max-width: 850px) {
        .st-key-dashboard_page [role="radiogroup"] {grid-template-columns: repeat(2, minmax(0, 1fr));}
        .st-key-analysis_view [role="radiogroup"] {grid-template-columns: 1fr;}
    }
    /* Base Web renders empty multiselect prompts as text beside the search input. */
    [data-baseweb="select"]:has(input:enabled) > div:first-child {
        background: #fff;
        border: 1px solid #789590;
        color: #203e3c;
    }
    [data-baseweb="select"]:has(input:enabled):hover > div:first-child {
        border-color: #27786f;
    }
    [data-baseweb="select"]:focus-within > div:first-child {
        border-color: #116c64;
        box-shadow: 0 0 0 2px #bce3de;
    }
    .stMultiSelect [data-baseweb="select"]:has(input:enabled) > div:first-child > div:first-child > div:not(:has(input)):not([data-baseweb="tag"]),
    [data-baseweb="select"] input:enabled::placeholder {
        color: #344d52;
        opacity: 1;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


cfg = load_config()
processed_path = ROOT_DIR / cfg["data"]["processed_path"]


# Sidebar: data source controls.
with st.sidebar:
    st.header("Surveillance Controls")
    st.caption("Refresh updates both views.")
    refresh = st.button("Fetch / Refresh CDC Data")
    controls = st.container()


# Share one read-only snapshot. View-specific transformations create their own frames.
@st.cache_resource(max_entries=1)
def load_data(version):
    return pd.read_csv(processed_path, parse_dates=["date"])


try:
    refresh_status = refresh_if_due(force=refresh)
    version = processed_path.stat().st_mtime_ns
    df = load_data(version)
except Exception as exc:
    st.error("Unable to load surveillance data.")
    st.exception(exc)
    st.stop()

if df.empty:
    st.warning("No data available.")
    st.stop()

@st.fragment(run_every="5m")
def check_refresh():
    status = refresh_if_due()
    if processed_path.stat().st_mtime_ns != version or status != refresh_status:
        st.rerun()


check_refresh()
SOURCE_LABELS = {"cdc_public": "CDC data", "synthetic": "Synthetic data", "sample": "Sample data"}
source_dates = df.groupby("source")["date"].max() if "source" in df else {}
cdc_date = source_dates.get("cdc_public")
synthetic_date = source_dates.get("synthetic")
with st.sidebar:
    st.subheader("Data Freshness")
    st.caption("All records, independent of dashboard filters")
    st.metric("Latest CDC Data", str(cdc_date.date()) if pd.notna(cdc_date) else "Unavailable")
    st.metric("Latest Synthetic Data", str(synthetic_date.date()) if pd.notna(synthetic_date) else "Unavailable")
    success = refresh_status.get("success")
    st.metric("Last Successful Refresh", display_refresh(success) if success else "Unknown")
    st.caption("Eastern Time · Daily refresh after local midnight.")

if not refresh_status["ok"]:
    st.warning("CDC refresh failed. Showing cached or sample data. Automatic retries run hourly.")
if pd.isna(cdc_date):
    st.warning("No verified CDC observation date is available.")
else:
    age = (reporting_date() - cdc_date.date()).days
    if age > cfg["data"].get("cdc_stale_days", 14):
        st.warning(f"CDC data is stale. The latest observation is {cdc_date.date()} ({age} days old).")


def completeness_score(data: pd.DataFrame) -> float:
    """Measure populated cells across every processed analytic field."""
    total_cells = data.size
    if total_cells == 0:
        return 0.0
    return 1 - (data.isna().sum().sum() / total_cells)


def action_for_risk(risk_level: str) -> str:
    # Convert a model risk label into analyst-facing review guidance.
    mapping = {
        "Critical": "Immediate epidemiologist review recommended.",
        "High": "Validate signal and monitor nearby regions.",
        "Moderate": "Continue trend monitoring.",
        "Low": "No immediate action.",
    }
    return mapping.get(risk_level, "Continue routine monitoring.")


def style_geography_table(table: pd.DataFrame):
    # Highlight risk rows and make geography ranking tables easier to scan.
    risk_colors = {
        "Critical": "background-color: #fee2e2; color: #7f1d1d; font-weight: 700;",
        "High": "background-color: #ffedd5; color: #7c2d12; font-weight: 700;",
        "Moderate": "background-color: #fef3c7; color: #713f12; font-weight: 700;",
        "Low": "background-color: #dcfce7; color: #14532d; font-weight: 700;",
    }

    def highlight_row(row: pd.Series) -> list[str]:
        row_style = risk_colors.get(row.get("Risk Level", ""), "")
        return [
            row_style if column in {"Risk Level", "Risk Score", "Primary Risk Driver"} else ""
            for column in row.index
        ]

    return (
        table.style
        .format({"Observed Value": "{:.3f}", "Risk Score": "{:.1f}"})
        .apply(highlight_row, axis=1)
        .set_properties(**{
            "border-color": "#d8dfdd",
            "font-size": "0.92rem",
        })
        .set_table_styles([
            {
                "selector": "thead th",
                "props": [
                    ("background-color", "#0f766e"),
                    ("color", "#ffffff"),
                    ("font-weight", "800"),
                    ("border-color", "#0f766e"),
                ],
            },
            {
                "selector": "tbody td",
                "props": [
                    ("border-color", "#e5e7eb"),
                    ("padding", "8px 10px"),
                ],
            },
        ])
    )


def style_signal_table(table: pd.DataFrame):
    # Apply the same public-health severity palette to signal review tables.
    risk_colors = {
        "Critical": "background-color: #fee2e2; color: #7f1d1d; font-weight: 700;",
        "High": "background-color: #ffedd5; color: #7c2d12; font-weight: 700;",
        "Moderate": "background-color: #fef3c7; color: #713f12; font-weight: 700;",
        "Low": "background-color: #dcfce7; color: #14532d; font-weight: 700;",
    }

    def highlight_row(row: pd.Series) -> list[str]:
        row_style = risk_colors.get(row.get("Risk Level", ""), "")
        return [
            row_style if column in {"Risk Level", "Risk Score", "Syndrome / Category"} else ""
            for column in row.index
        ]

    return (
        table.style
        .format({
            "Observed Value": "{:.3f}",
            "Baseline": "{:.3f}",
            "Deviation": "{:.1f}%",
            "Risk Score": "{:.1f}",
            "Z-score": "{:.2f}",
        }, na_rep="N/A")
        .apply(highlight_row, axis=1)
        .set_properties(**{
            "border-color": "#d8dfdd",
            "font-size": "0.92rem",
        })
        .set_table_styles([
            {
                "selector": "thead th",
                "props": [
                    ("background-color", "#0f766e"),
                    ("color", "#ffffff"),
                    ("font-weight", "800"),
                    ("border-color", "#0f766e"),
                ],
            },
            {
                "selector": "tbody td",
                "props": [
                    ("border-color", "#e5e7eb"),
                    ("padding", "8px 10px"),
                ],
            },
        ])
    )


def style_model_output_table(table: pd.DataFrame):
    # Style model diagnostics so technical reviewers can scan risk and deviation quickly.
    risk_colors = {
        "Critical": "background-color: #fee2e2; color: #7f1d1d; font-weight: 700;",
        "High": "background-color: #ffedd5; color: #7c2d12; font-weight: 700;",
        "Moderate": "background-color: #fef3c7; color: #713f12; font-weight: 700;",
        "Low": "background-color: #dcfce7; color: #14532d; font-weight: 700;",
    }

    def highlight_row(row: pd.Series) -> list[str]:
        row_style = risk_colors.get(row.get("Risk Level", ""), "")
        return [
            row_style if column in {"Risk Level", "Risk Score", "Syndrome / Category"} else ""
            for column in row.index
        ]

    return (
        table.style
        .format({
            "Anomaly Score": "{:.2f}",
            "Baseline": "{:.3f}",
            "Observed Value": "{:.3f}",
            "Percent Deviation": "{:.1f}%",
            "Risk Score": "{:.1f}",
        }, na_rep="N/A")
        .apply(highlight_row, axis=1)
        .set_properties(**{
            "border-color": "#d8dfdd",
            "font-size": "0.92rem",
        })
        .set_table_styles([
            {
                "selector": "thead th",
                "props": [
                    ("background-color", "#0f766e"),
                    ("color", "#ffffff"),
                    ("font-weight", "800"),
                    ("border-color", "#0f766e"),
                ],
            },
            {
                "selector": "tbody td",
                "props": [
                    ("border-color", "#e5e7eb"),
                    ("padding", "8px 10px"),
                ],
            },
        ])
    )


def show_forecast_source(data, region, category):
    series = data[(data["state"] == region) & (data["syndrome"] == category)]
    labels = series["source"].map(SOURCE_LABELS).dropna().unique() if "source" in series else []
    label = ", ".join(labels) or "Unknown source"
    st.markdown(f"**Forecast input** · {label} · {len(series):,} observations")


def signal_table(rows: pd.DataFrame) -> pd.DataFrame:
    """Build the same review columns for the visible page and full CSV."""
    table = rows[["date", "state", "syndrome", "risk_level", "risk_score",
                  "any_anomaly", "visit_percentage", "rolling_mean", "source"]].copy()
    table.columns = ["Date", "Region", "Syndrome / Category", "Risk Level", "Risk Score",
                     "Flagged", "Observed Value", "Baseline", "Source"]
    table["Date"] = table["Date"].dt.strftime("%Y-%m-%d")
    table["Source"] = table["Source"].map(SOURCE_LABELS)
    table["Flagged"] = table["Flagged"].map({True: "Yes", False: "No"})
    baseline = rows["rolling_mean"].replace(0, float("nan"))
    table.insert(8, "Deviation", ((rows["visit_percentage"] / baseline - 1) * 100).round(1))
    table.insert(9, "Detector", (rows["zscore_anomaly"].astype(int)
                                + 2 * rows["isolation_anomaly"].astype(int)).map({
        0: "None", 1: "Z-score", 2: "Isolation Forest", 3: "Both",
    }))
    table["Z-score"] = rows["z_score"].round(2)
    table["Review Note"] = rows["risk_level"].map(action_for_risk)
    return table


def model_output_table(data: pd.DataFrame) -> pd.DataFrame:
    #     # 1. Summarize latest model outputs per state/syndrome.
    # 2. Derive interpretable values for anomaly score, baseline, observed value, and deviation.
    # 3. Sort by risk so analysts see highest-priority rows first.
    latest = data.sort_values("date").groupby(["state", "syndrome"], as_index=False).tail(1).copy()
    latest["anomaly_score"] = latest[["zscore_severity", "isolation_score"]].fillna(0).max(axis=1).round(2)
    latest["baseline_visits"] = latest["rolling_mean"].round(2)
    latest["observed_visits"] = latest["visit_percentage"].round(2)
    latest["percent_deviation"] = (
        ((latest["visit_percentage"] - latest["rolling_mean"]) / latest["rolling_mean"].replace(0, pd.NA)) * 100
    ).round(1)
    latest["confidence_priority_score"] = latest["risk_score"].round(1)
    return latest.sort_values("risk_score", ascending=False).rename(columns={
        "state": "Region / State",
        "syndrome": "Syndrome / Category",
        "risk_level": "Risk Level",
        "anomaly_score": "Anomaly Score",
        "baseline_visits": "Baseline",
        "observed_visits": "Observed Value",
        "percent_deviation": "Percent Deviation",
        "confidence_priority_score": "Risk Score",
    })[
        [
            "Region / State",
            "Syndrome / Category",
            "Anomaly Score",
            "Baseline",
            "Observed Value",
            "Percent Deviation",
            "Risk Level",
            "Risk Score",
        ]
    ]


def expected_forecast_direction(forecast_data: pd.DataFrame) -> str:
    # Compare the first and last future forecast values to label short-term direction.
    future = forecast_data[forecast_data["type"] == "future_forecast"].dropna(subset=["forecast"])
    if len(future) < 2:
        return "Insufficient forecast horizon"
    delta = future["forecast"].iloc[-1] - future["forecast"].iloc[0]
    if delta > 0.05:
        return "Increasing"
    if delta < -0.05:
        return "Decreasing"
    return "Stable"


def local_query_assistant(question: str, data: pd.DataFrame) -> str:
    #     # 1. Use simple intent matching for the Analytics Engine quick assistant.
    # 2. Refuse medical advice questions.
    # 3. Answer from current model output tables only.
    normalized = question.lower()
    outputs = model_output_table(data)
    top = outputs.head(5)

    if any(term in normalized for term in ["medical advice", "diagnosis", "treatment", "should i"]):
        return "The assistant summarizes app data and model outputs only. It does not provide medical advice, diagnosis, or official public health guidance."
    if "georgia" in normalized and "flag" in normalized:
        georgia = outputs[outputs["region/state"].str.lower() == "georgia"].head(3)
        if georgia.empty:
            return "Georgia is not among the highest-priority latest model outputs in the selected data window."
        return "Georgia signal summary:\n" + georgia.to_string(index=False)
    if any(term in normalized for term in ["highest", "anomaly score", "regions", "states"]):
        return "Highest current anomaly or risk outputs:\n" + top.to_string(index=False)
    if any(term in normalized for term in ["unusual", "respiratory", "signals", "summarize"]):
        signal_rows = outputs[outputs["risk level"].isin(["Critical", "High", "Moderate"])].head(8)
        if signal_rows.empty:
            return "No moderate, high, or critical latest signals are present in the selected data window."
        return "Current signals for public health review:\n" + signal_rows.to_string(index=False)
    if "overdose" in normalized:
        return "The current public dataset loaded in this app tracks COVID-like illness, influenza-like illness, and RSV-like illness. Overdose-related visits are a future extension and are not available in the current model outputs."
    return "I can summarize current signals, highest anomaly scores, state risk rankings, data quality, and methodology using the app's public/synthetic dataset and generated model outputs."


def data_quality_table(data: pd.DataFrame) -> pd.DataFrame:
    #     # 1. Measure missingness, duplicate keys, geography validity, and timeliness.
    # 2. Return a dashboard-ready quality table for analyst interpretation.
    missing_rate = 1 - completeness_score(data)
    duplicate_count = int(data.duplicated(subset=["date", "state", "syndrome"]).sum())
    invalid_geography_count = int((~data["state"].isin(STATE_CENTROIDS.keys())).sum())
    latest = pd.to_datetime(data["date"]).max()
    days_since_latest = (reporting_date() - latest.date()).days
    completeness = completeness_score(data)
    timeliness = "Current" if days_since_latest <= 14 else "Historical / stale public extract"
    return pd.DataFrame({
        "Quality Measure": [
            "All-field missing value rate",
            "Duplicate count",
            "Date range",
            "Invalid geography count",
            "All-field completeness score",
            "Timeliness indicator",
        ],
        "Value": [
            f"{missing_rate:.2%}",
            str(duplicate_count),
            f"{data['date'].min().date()} to {data['date'].max().date()}",
            str(invalid_geography_count),
            f"{completeness:.2%}",
            f"{timeliness} ({days_since_latest} days since latest record)",
        ],
    })


def render_references():
    # Render official public health reference links in one reusable footer component.
    links = " | ".join(f'<a href="{url}" target="_blank">{label}</a>' for label, url in OFFICIAL_REFERENCES.items())
    st.markdown(f'<div class="reference-box">{links}</div>', unsafe_allow_html=True)


def rag_doc_paths() -> list[Path]:
    return [
        ROOT_DIR / "README.md",
        ROOT_DIR / "reports" / "model_summary.md",
        ROOT_DIR / "reports" / "data_dictionary.md",
        ROOT_DIR / "reports" / "public_health_use_cases.md",
    ]


st.markdown(
    f'<div class="masthead"><h1>{APP_TITLE}</h1>'
    '<p>Explore emergency department visit trends and review unusual activity.</p></div>',
    unsafe_allow_html=True,
)

views = {
    "CDC ED Surveillance": "cdc_public",
    "Synthetic ED Simulation": "synthetic",
    "Comparative Analysis": None,
}
view = st.radio("Analysis view", list(views), horizontal=True, key="analysis_view")
source = views[view]
descriptions = {
    "cdc_public": (
        "Explore weekly emergency department (ED) visit percentages for COVID-19, influenza and RSV "
        "from CDC’s National Syndromic Surveillance Program (NSSP). Look for unusual changes and emerging respiratory illness trends."
    ),
    "synthetic": (
        "Use simulated emergency department (ED) visits across eight additional syndrome categories to test "
        "anomaly detection, forecasting and early warning. These scenarios do not represent reported events."
    ),
    None: (
        "Compare data coverage, signal detection patterns and model behavior across observed and simulated "
        "emergency department (ED) datasets over the same period. Each source has its own independently trained model."
    ),
}
st.write(descriptions[source])
comparing = source is None
if comparing:
    page = "Comparison"
    if not {"cdc_public", "synthetic"}.issubset(source_dates.keys()):
        st.info("Comparison requires both CDC and synthetic records.")
        st.stop()
else:
    pages = ["Overview", "Signals", "Geography", "Forecasts", "Data Quality",
             "Ask a Question", "Policy Brief", "Models", "Methods", "Whitepaper"]
    page = st.radio("Dashboard section", pages, horizontal=True, key="dashboard_page",
                    label_visibility="collapsed")
    if source not in source_dates:
        st.warning(f"No {SOURCE_LABELS[source]} available. Select another view or refresh the data.")
        st.stop()

# Limit the rows before building widgets, model inputs, maps or assistant context.
data = df[df["source"].isin(["cdc_public", "synthetic"])] if comparing else df[df["source"] == source]
with controls:
    if comparing:
        regions = [set(group["state"]) for _, group in data.groupby("source")]
        region = st.selectbox("Shared region", ["All regions", *sorted(set.intersection(*regions))])
        if region != "All regions":
            data = data[data["state"] == region]
        bounds = data.groupby("source")["date"].agg(["min", "max"])
        first, last = bounds["min"].max(), bounds["max"].min()
    else:
        first, last = data["date"].min(), data["date"].max()
    if first > last:
        st.info("No overlapping dates for these sources.")
        st.stop()
    start_date, end_date = first, last
    if page not in {"Methods", "Whitepaper"}:
        period = st.date_input("Date Range", value=(first.date(), last.date()),
                               min_value=first.date(), max_value=last.date(), key=f"dates_{view}")
        if len(period) != 2:
            st.info("Choose an end date to complete the range.")
            st.stop()
        start_date, end_date = map(pd.Timestamp, period)
    if not comparing and start_date == first and end_date == last:
        filtered_df = data
    else:
        filtered_df = data[data["date"].between(start_date, end_date)]
    if filtered_df.empty:
        st.info("No observations in this period. Widen the date range.")
        st.stop()
    if page in {"Forecasts", "Models"}:
        counts = filtered_df.groupby(["state", "syndrome"]).size()
        states = sorted(filtered_df["state"].unique())
        state = st.selectbox("State / Region", states, index=states.index(counts.idxmax()[0]), key=f"region_{source}")
        syndrome = st.selectbox("Syndrome / Condition", counts.loc[state].sort_values(ascending=False).index.tolist(),
                                key=f"condition_{source}")
        if counts.loc[(state, syndrome)] >= 20:
            models = ["Auto (Best Backtest)", "ARIMA", "Prophet", "Exponential Smoothing", "Moving Average"]
            default = cfg["model"].get("forecast_model")
            forecast_model = st.selectbox("Forecast Model", models, index=models.index(default) if default in models else 0)
        else:
            forecast_model = "Auto (Best Backtest)"
    if page in {"Geography", "Models"}:
        top_n = st.slider("Rows to Show", 5, 25, 10)


def comparison_panel(rows, label):
    st.subheader(label)
    if rows.empty:
        st.info("No observations for this source in the selected period.")
        return
    st.caption(f"{rows.date.min():%b %d, %Y} – {rows.date.max():%b %d, %Y} · {rows.date.nunique()} observation dates")
    volume, share = st.columns(2)
    volume.metric("Records", f"{len(rows):,}")
    share.metric("Flagged records", f"{rows.any_anomaly.mean():.1%}")
    st.caption(f"{rows.state.nunique()} regions · {rows.syndrome.nunique()} syndromes · {rows.any_anomaly.sum():,} flags")
    weekly = rows.set_index("date")["any_anomaly"].resample("W-SAT").mean().mul(100)
    st.line_chart(weekly.rename("Flagged records (%)"), height=200)
    summary = rows.groupby("syndrome").agg(Records=("date", "size"), Flags=("any_anomaly", "sum"))
    st.dataframe(summary.rename_axis("Syndrome"), use_container_width=True)


if comparing:
    st.subheader("Coverage and signal detection")
    st.caption("Weekly share of records flagged through Saturday. CDC reports weekly and the simulation runs daily. "
               "Different syndromes, reporting frequencies and region coverage limit direct comparisons. "
               "Flag rates measure model behavior, not disease prevalence or accuracy.")
    for panel, key in zip(st.columns(2), ["cdc_public", "synthetic"]):
        with panel:
            comparison_panel(filtered_df[filtered_df["source"] == key], SOURCE_LABELS[key])


if page in {"Forecasts", "Models"}:
    from src.forecasting import forecast_series
if page in {"Ask a Question", "Policy Brief", "Methods"}:
    from src.rag_assistant import answer_rag_question

if page == "Overview":
    st.subheader("What this platform does")
    st.write(
        "The platform compares emergency department visit trends with recent patterns to flag unusual changes. "
        "Analysts can use CDC data to review respiratory illness trends across regions, or use simulated "
        "scenarios such as heat illness to practice investigating alerts and testing forecasts."
    )
    available = [key for key in SOURCE_LABELS if key in source_dates]
    totals = st.columns(1 + len(available))
    totals[0].metric("Total records", f"{len(df):,}")
    for column, key in zip(totals[1:], available):
        column.metric(SOURCE_LABELS[key].replace(" data", " records"), f"{(df['source'] == key).sum():,}")
    st.caption(
        "All dates · Each record represents one region, syndrome and date."
    )
    st.subheader("Signal snapshot")
    snapshot = filtered_df
    st.caption(f"{len(snapshot):,} records in the selected period · {view}")
    with st.container():
        observed = snapshot["date"].max()
        current = snapshot[snapshot["date"] == observed]
        flags = current[current["any_anomaly"]].sort_values("risk_score", ascending=False)
        st.caption(f"Latest observation in the selected period · {observed:%B %d, %Y} · All regions")
        with st.container(border=True):
            metrics = st.columns(3)
            metrics[0].metric("Flagged signals", f"{len(flags):,}")
            metrics[1].metric("Regions covered", current["state"].nunique())
            metrics[2].metric("Syndromes tracked", current["syndrome"].nunique())

        if flags.empty:
            st.info("No signals were flagged on this date.")
        else:
            st.markdown("#### Signals to review")
            st.caption("Up to five flagged patterns, ranked by risk score. Open Signals for the full review tools.")
            preview = flags.head(5)[["state", "syndrome", "visit_percentage", "risk_level", "risk_score"]].copy()
            preview.columns = ["Region", "Syndrome", "Visits (%)", "Risk level", "Risk score"]
            st.dataframe(preview, hide_index=True, use_container_width=True, column_config={
                "Visits (%)": st.column_config.NumberColumn(format="%.2f"),
                "Risk score": st.column_config.NumberColumn(format="%.1f"),
            })


if page == "Signals":
    st.subheader("Signal review")
    st.write(
        "Use this table to find unusual changes in emergency department visits and check whether they persist. "
        "A flag identifies a pattern for review. It does not confirm an outbreak."
    )
    st.markdown(
        "1. **Find a pattern.** Start with the latest observation for each region and syndrome. "
        "Select **Flagged only** to see records identified by either detector.\n"
        "2. **Check the direction.** Compare the observed share of visits with its baseline. "
        "A change from 2% to 3% is a rise of 1 percentage point, or a 50% relative increase.\n"
        "3. **Check persistence.** Choose a region and syndrome, switch to **Full history**, "
        "clear the risk filter and turn off **Flagged only**. Sort by newest date to see the surrounding observations."
    )
    with st.expander("How to interpret flags, scores and missing values"):
        st.markdown(
            f"""
            - **Observed Value and Baseline** are percentages of emergency department visits. The baseline averages
              up to {cfg['model']['rolling_window']} observations for that region and syndrome, including the current observation.
              It needs at least three observations. The date filter selects already scored records.
            - **Deviation** measures relative change from baseline. Negative values indicate a decline.
              A missing or zero baseline leaves this field blank or marked N/A.
            - **Detector** identifies the model that flagged the record. The Z-score measures distance from the
              rolling average in standard deviations. Isolation Forest looks for unusual combinations of features
              within the selected source. Both increases and decreases can trigger a flag.
            - **Risk Score** combines deviation, positive growth, Isolation Forest flags and recent flag frequency.
              Low is below 31, Moderate starts at 31, High at 61 and Critical at 81.
              A flagged record can still have a low score. The score is a review priority, not a probability.
            - **Dates** can differ between series. Overview counts flags on the single latest date.
              This table can also include series whose last observation was earlier.
            """
        )
    scope = st.radio("Records to review", ["Latest per region and syndrome", "Full history"], horizontal=True)
    filters = st.columns(3)
    regions = filters[0].multiselect("Region", sorted(filtered_df["state"].unique()), placeholder="All regions")
    categories = filters[1].multiselect("Syndrome", sorted(filtered_df["syndrome"].unique()), placeholder="All syndromes")
    risks = filters[2].multiselect("Risk level", ["Critical", "High", "Moderate", "Low"], placeholder="All levels")
    options = st.columns([1, 1, 1])
    flagged = options[0].checkbox("Flagged only")
    order = options[1].selectbox("Sort by", ["Highest risk", "Newest date", "Oldest date"])
    size = options[2].selectbox("Rows per page", [25, 50, 100, 250], index=1)
    rows = filtered_df
    if regions:
        rows = rows[rows["state"].isin(regions)]
    if categories:
        rows = rows[rows["syndrome"].isin(categories)]
    if scope != "Full history":
        rows = rows.sort_values("date").drop_duplicates(["state", "syndrome"], keep="last")
    if risks:
        rows = rows[rows["risk_level"].isin(risks)]
    if flagged:
        rows = rows[rows["any_anomaly"]]
    st.caption(f"{view} · {start_date:%b %d, %Y} – {end_date:%b %d, %Y} · "
               f"{len(rows):,} matching records · {rows['any_anomaly'].sum():,} flagged")
    if rows.empty:
        st.info("No matches. Clear a filter, widen the date range or switch to Full history.")
    else:
        sort_cols = ["risk_score", "date"] if order == "Highest risk" else ["date", "risk_score"]
        rows = rows.sort_values(sort_cols + ["state", "syndrome"], ascending=[order == "Oldest date", False, True, True])
        pages = (len(rows) + size - 1) // size
        selection = (source, start_date, end_date, scope, regions, categories, risks, flagged, order, size)
        if st.session_state.get("signal_selection") != selection:
            st.session_state.signal_selection = selection
            st.session_state.signal_page = 1
        nav, export = st.columns([1, 2])
        number = nav.number_input(f"Page of {pages:,}", min_value=1, max_value=pages, step=1,
                                  key="signal_page", disabled=pages == 1)
        start = (number - 1) * size
        end = min(start + size, len(rows))
        export.download_button(
            f"Download all {len(rows):,} matches as CSV",
            signal_table(rows).to_csv(index=False).encode("utf-8"),
            file_name=f"signals_{source}_{start_date.date()}_{end_date.date()}.csv", mime="text/csv",
        )
        st.caption(f"Showing {start + 1:,}–{end:,} of {len(rows):,}. Use Sort by to reorder all pages. "
                   "Scroll horizontally for detector details and review notes.")
        st.dataframe(style_signal_table(signal_table(rows.iloc[start:end])), use_container_width=True,
                     hide_index=True, height=min(600, 38 + 35 * (end - start)))


if page == "Models":
    # Show model components, latest model outputs, forecast context, and assistant workflows.
    st.markdown('<div class="section-heading">Signal Detection Models</div>', unsafe_allow_html=True)
    st.write(
        "This tab explains the analytics stack behind the platform. It shows how raw surveillance-style values are "
        "converted into baselines, anomaly indicators, risk scores, and short-term trend projections that support "
        "analyst review."
    )
    st.info(
        "How to use this tab: review the model components first, then inspect Latest Model Outputs to see which "
        "state/syndrome pairs have the strongest deviation, anomaly, and risk-scoring evidence. Use Forecasting Models "
        "as short-term context, not as a standalone decision rule."
    )

    e1, e2, e3 = st.columns(3)
    with e1:
        st.markdown(
            '<div class="summary-card"><h4>Baseline First</h4><p>The system compares current activity with recent expected behavior before assigning priority.</p></div>',
            unsafe_allow_html=True,
        )
    with e2:
        st.markdown(
            '<div class="summary-card"><h4>Multiple Signals</h4><p>Z-scores, growth, Isolation Forest flags, and persistence are reviewed together rather than in isolation.</p></div>',
            unsafe_allow_html=True,
        )
    with e3:
        st.markdown(
            '<div class="summary-card"><h4>Explainable Outputs</h4><p>Every score is surfaced as a review aid with visible baseline, deviation, and risk-level context.</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### **Analytics Workflow**")
    st.markdown(
        """
        1. **Rolling baseline** estimates recent expected behavior for each state/syndrome pair.
        2. **Z-score detection** measures how far the latest value is from that baseline.
        3. **Isolation Forest** checks whether the multivariate pattern looks unusual across engineered features.
        4. **Risk scoring** combines severity, growth, model flags, and persistence into a 0-100 priority score.
        5. **Forecasting** provides short-term directional context when enough history is available.
        """
    )

    a1, a2, a3, a4, a5 = st.columns(5)
    with a1:
        st.markdown('<div class="summary-card"><h4>Rolling Baseline</h4><p>Compares observed visit percentage against recent state/syndrome rolling averages.</p></div>', unsafe_allow_html=True)
    with a2:
        st.markdown('<div class="summary-card"><h4>Z-Score Detection</h4><p>Flags observations that deviate materially from the rolling baseline.</p></div>', unsafe_allow_html=True)
    with a3:
        st.markdown('<div class="summary-card"><h4>Isolation Forest</h4><p>Uses multiple engineered features to identify unusual multivariate patterns.</p></div>', unsafe_allow_html=True)
    with a4:
        st.markdown('<div class="summary-card"><h4>Percent Change</h4><p>Measures recent movement from historical baseline using lagged comparisons.</p></div>', unsafe_allow_html=True)
    with a5:
        st.markdown('<div class="summary-card"><h4>Risk Scoring</h4><p>Combines severity, growth, anomaly flags, and persistence into a priority score.</p></div>', unsafe_allow_html=True)

    model_outputs = model_output_table(filtered_df).head(top_n)
    st.markdown("### **Column Guide and Model Output Interpretation**")
    st.markdown(
        """
        - **Region / State**: state or region for the latest evaluated syndrome record.
        - **Syndrome / Category**: surveillance category being scored.
        - **Anomaly Score**: combined model diagnostic using z-score severity and unsupervised anomaly scoring.
        - **Baseline**: recent rolling expected value for that same state/syndrome pair.
        - **Observed Value**: latest observed surveillance value.
        - **Percent Deviation**: how far the observed value is above or below baseline.
        - **Risk Level**: Low, Moderate, High, or Critical label derived from the 0-100 risk score.
        - **Risk Score**: model-derived priority score used to sort review candidates.

        **Interpretation:** high-risk rows with large positive deviation and high anomaly score should be reviewed first.
        Low scores do not prove absence of risk; they only indicate lower priority under the current model and data window.
        """
    )

    st.markdown("#### Latest Model Outputs")
    st.dataframe(
        style_model_output_table(model_outputs),
        use_container_width=True,
        hide_index=True,
        height=430,
    )

    st.info(
        "This prototype uses interpretable model outputs such as anomaly score, baseline deviation, percent change, "
        "and risk level to support analyst review. The system does not replace epidemiological judgment or operational "
        "public health decision-making."
    )

    st.markdown('<div class="section-heading">Forecasting Models</div>', unsafe_allow_html=True)
    forecast_df, metrics = forecast_series(filtered_df, state=state, syndrome=syndrome, periods=7, model_name=forecast_model)
    if forecast_df.empty:
        st.warning(metrics.get("error", "Forecast unavailable."))
    else:
        forecast_state = metrics.get("state", state)
        forecast_syndrome = metrics.get("syndrome", syndrome)
        show_forecast_source(filtered_df, forecast_state, forecast_syndrome)
        if forecast_state != state or forecast_syndrome != syndrome:
            st.info(f"Selected series has limited history. Showing forecast for {forecast_state} - {forecast_syndrome}.")
        st.plotly_chart(
            plot_forecast(forecast_df, f"Observed and Forecasted Trend: {forecast_state} - {forecast_syndrome}"),
            use_container_width=True,
            key="analytics_forecast",
        )
        fm1, fm2, fm3 = st.columns(3)
        fm1.metric("Short-Term Model", metrics.get("model", "N/A"))
        fm2.metric("7-period direction", expected_forecast_direction(forecast_df))
        fm3.metric("Confidence Interval", "Not available")
        st.markdown(
            """
            **Forecast interpretation:** this chart provides directional context for the selected state and syndrome. The
            forecast model may be automatically selected from candidate statistical baselines using holdout performance.
            Forecast outputs should be compared with anomaly status, data quality, and subject-matter review before use.
            """
        )

    st.markdown('<div class="section-heading">RAG / NLP Design</div>', unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    with r1:
        st.markdown(
            '<div class="summary-card"><h4>Grounded Retrieval</h4><p>The assistant retrieves local documentation, live surveillance snapshots, and methodology context before drafting answers.</p></div>',
            unsafe_allow_html=True,
        )
    with r2:
        st.markdown(
            '<div class="summary-card"><h4>Human-Readable Summaries</h4><p>Responses are structured for analysts and reviewers with caveats, evidence, and next-review steps.</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-heading">Synthetic Data Generation</div>', unsafe_allow_html=True)
    st.markdown(
        """
        Synthetic data expands the prototype beyond the limited public respiratory dataset so the analytics workflow can
        be stress-tested across overdose, injury, heat, gastrointestinal, mental health, and other public health use cases.
        GAN-style generation could be explored later, but the current implementation favors transparent simulation so
        reviewers can understand what was added and why.
        """
    )


if page == "Ask a Question":
    st.markdown('<div class="section-heading">Public Health Query Assistant</div>', unsafe_allow_html=True)
    st.write(
        "Purpose: this assistant helps reviewers ask plain-language questions about surveillance trends, signal flags, "
        "charts, syndrome categories, data quality, model methods, and limitations. It retrieves project documentation "
        "and the live surveillance snapshot, then explains the answer in human-readable terms."
    )
    st.info(
        "How to use it: ask one focused question at a time. Good questions include: "
        "'What should I review first?', 'Why is this state high risk?', 'Explain the map', "
        "'What does the risk score mean?', or 'Are there data quality concerns?'"
    )

    query_examples = [
        "Summarize the highest-priority current signals in plain language.",
        "Explain the geographic risk map and what a reviewer should look for.",
        "What data quality issues should I check before interpreting signals?",
    ]
    if "public_health_query_text" not in st.session_state:
        st.session_state["public_health_query_text"] = query_examples[0]
    qcols = st.columns(3)
    for col, example in zip(qcols, query_examples):
        if col.button(example, use_container_width=True):
            st.session_state["public_health_query_text"] = example

    with st.form("public_health_query_form"):
        public_health_query = st.text_area(
            "Ask a public health surveillance question",
            key="public_health_query_text",
            height=110,
        )
        query_submitted = st.form_submit_button("Generate Answer", use_container_width=True)

    if query_submitted and public_health_query.strip():
        answer, sources, rag_meta = answer_rag_question(
            public_health_query,
            rag_doc_paths(),
            surveillance_df=filtered_df,
            use_llm=True,
            model=cfg["model"].get("rag_model", "gpt-4.1-mini"),
            response_mode="query",
        )
        if rag_meta["mode"] == "llm_rag":
            st.success(f"Generated with {rag_meta['model']} using retrieved platform context.")
        elif rag_meta.get("llm_error"):
            st.warning(f"LLM generation unavailable: {rag_meta['llm_error']}")
        st.markdown(answer)
        if not sources.empty:
            with st.expander("Retrieved context used for grounding", expanded=False):
                source_view = sources[["source", "chunk_id", "score", "text"]].copy()
                source_view["score"] = source_view["score"].round(3)
                source_view["text"] = source_view["text"].str.slice(0, 500)
                st.dataframe(source_view, use_container_width=True, hide_index=True)


if page == "Policy Brief":
    st.markdown('<div class="section-heading">Policy Briefing Assistant</div>', unsafe_allow_html=True)
    st.write(
        "Purpose: this assistant turns surveillance outputs into a leadership-ready briefing format. It is designed for "
        "planning conversations, program review, preparedness context, and governance discussion. It does not issue "
        "official guidance or response instructions."
    )
    st.info(
        "How to use it: ask for a short briefing, review priorities, policy planning considerations, resource planning "
        "questions, or governance caveats. The answer should be treated as a draft analytic summary for human review."
    )

    policy_examples = [
        "Create a policy briefing on current surveillance signals and review priorities.",
        "Which regions or syndrome categories should leadership monitor more closely?",
        "What governance, validation, and responsible-use caveats should accompany this analysis?",
    ]
    if "policy_briefing_query_text" not in st.session_state:
        st.session_state["policy_briefing_query_text"] = policy_examples[0]
    pcols = st.columns(3)
    for col, example in zip(pcols, policy_examples):
        if col.button(example, use_container_width=True):
            st.session_state["policy_briefing_query_text"] = example

    with st.form("policy_briefing_form"):
        policy_query = st.text_area(
            "Ask for a policy or leadership briefing",
            key="policy_briefing_query_text",
            height=110,
        )
        policy_submitted = st.form_submit_button("Generate Briefing", use_container_width=True)

    if policy_submitted and policy_query.strip():
        answer, sources, rag_meta = answer_rag_question(
            policy_query,
            rag_doc_paths(),
            surveillance_df=filtered_df,
            use_llm=True,
            model=cfg["model"].get("rag_model", "gpt-4.1-mini"),
            response_mode="policy",
        )
        if rag_meta["mode"] == "llm_rag":
            st.success(f"Generated with {rag_meta['model']} using retrieved platform context.")
        elif rag_meta.get("llm_error"):
            st.warning(f"LLM generation unavailable: {rag_meta['llm_error']}")
        st.markdown(answer)
        if not sources.empty:
            with st.expander("Retrieved context used for grounding", expanded=False):
                source_view = sources[["source", "chunk_id", "score", "text"]].copy()
                source_view["score"] = source_view["score"].round(3)
                source_view["text"] = source_view["text"].str.slice(0, 500)
                st.dataframe(source_view, use_container_width=True, hide_index=True)


if page == "Geography":
    # Pair the geospatial risk map with state/region risk rankings.
    st.markdown('<div class="section-heading">Geographic Risk</div>', unsafe_allow_html=True)
    st.write(
        "This view helps reviewers understand where elevated surveillance signals are concentrated across states or "
        "regions. It is designed for geographic prioritization and situational awareness, not diagnosis, outbreak "
        "confirmation, or official response guidance."
    )
    st.info(
        "How to read this tab: the map and rankings use all syndrome categories available in the selected date range. "
        "For each state, the displayed risk score is the highest latest risk score across its syndrome categories. "
        "The table identifies the primary syndrome driving that state-level score."
    )

    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown(
            '<div class="summary-card"><h4>What Is Ranked?</h4><p>Each row summarizes the latest available state-level signal profile within the selected date range.</p></div>',
            unsafe_allow_html=True,
        )
    with g2:
        st.markdown(
            '<div class="summary-card"><h4>What Drives Risk?</h4><p>Risk combines baseline deviation, recent growth, unsupervised anomaly flags, and repeated recent anomalies.</p></div>',
            unsafe_allow_html=True,
        )
    with g3:
        st.markdown(
            '<div class="summary-card"><h4>What Syndrome?</h4><p>Primary Risk Driver shows which syndrome category has the highest current risk score for the state.</p></div>',
            unsafe_allow_html=True,
        )

    st.plotly_chart(plot_geospatial_risk(filtered_df), use_container_width=True, key="geography_geospatial_risk")
    ranking = latest_geospatial_risk(filtered_df).sort_values("max_risk_score", ascending=False)
    ranking_view = ranking[[
        "state",
        "latest_date",
        "primary_syndrome",
        "primary_observed_value",
        "max_risk_score",
        "primary_risk_level",
        "high_risk_count",
        "anomaly_count",
    ]].rename(columns={
        "state": "Region / State",
        "latest_date": "Latest Date",
        "primary_syndrome": "Primary Risk Driver",
        "primary_observed_value": "Observed Value",
        "max_risk_score": "Risk Score",
        "primary_risk_level": "Risk Level",
        "high_risk_count": "High / Critical Syndrome Count",
        "anomaly_count": "Anomaly Count",
    })
    ranking_view["Observed Value"] = ranking_view["Observed Value"].round(3)
    ranking_view["Risk Score"] = ranking_view["Risk Score"].round(1)

    st.markdown("### **Column Guide and Risk Interpretation**")
    st.markdown(
        """
        - **Region / State**: geography represented by the map marker and ranking row.
        - **Latest Date**: most recent record used for that state within the selected date range.
        - **Primary Risk Driver**: syndrome category with the highest latest risk score for that state.
        - **Observed Value**: latest visit percentage or surveillance value for the primary risk driver.
        - **Risk Score**: 0-100 prioritization score based on statistical deviation, growth, model anomaly flag, and persistence.
        - **Risk Level**: Low, Moderate, High, or Critical label derived from the score range.
        - **High / Critical Syndrome Count**: number of syndrome categories in that state currently labeled High or Critical.
        - **Anomaly Count**: number of syndrome categories in that state with a latest anomaly flag.

        **Interpretation:** a higher score means the state has at least one syndrome category that looks unusual relative
        to its recent baseline and model-derived features. It does not mean a confirmed outbreak, diagnosis, or response action.
        """
    )

    st.markdown("#### Top 5 Geographic Review Priorities")
    st.dataframe(
        style_geography_table(ranking_view.head(5)),
        use_container_width=True,
        hide_index=True,
        height=250,
    )

    st.markdown("#### State / Region Risk Ranking")
    st.dataframe(
        style_geography_table(ranking_view.head(top_n)),
        use_container_width=True,
        hide_index=True,
        height=430,
    )


if page == "Forecasts":
    # Plot observed trend, anomaly markers, and the selected short-term forecast model.
    st.markdown('<div class="section-heading">Trend Forecast</div>', unsafe_allow_html=True)
    st.write(
        "This tab helps reviewers understand the recent direction of a selected syndrome trend and compare observed "
        "activity with a short-term prototype forecast. It is meant for planning and analyst review, not authoritative "
        "prediction or operational decision-making."
    )
    st.info(
        f"Current selection: **{state}** and **{syndrome}** for records dated **{start_date.date()}** through "
        f"**{end_date.date()}**. The first chart shows observed trend behavior and anomaly markers. The second chart "
        "shows a seven-period forward projection when enough history is available."
    )

    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        st.markdown(
            '<div class="summary-card"><h4>Observed Trend</h4><p>Shows how the selected syndrome has moved over time within the selected region and date range.</p></div>',
            unsafe_allow_html=True,
        )
    with fc2:
        st.markdown(
            '<div class="summary-card"><h4>Anomaly Context</h4><p>Highlights points where recent activity appears unusual relative to baseline or model-derived features.</p></div>',
            unsafe_allow_html=True,
        )
    with fc3:
        st.markdown(
            '<div class="summary-card"><h4>Short-Term Projection</h4><p>Extends the recent pattern forward for seven periods as a directional planning aid.</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### **How to Interpret the Forecasting Outputs**")
    st.markdown(
        """
        - **Observed line**: historical surveillance value for the selected state and syndrome.
        - **Anomaly markers**: records flagged by statistical or unsupervised anomaly detection.
        - **Forecast line**: short-term projection generated from available historical values.
        - **Forecast horizon**: seven forward periods, based on the cadence of the source time series.
        - **Model metrics**: error measures calculated from available fitted or back-tested values when supported.

        **Interpretation:** an upward projection suggests the selected syndrome may warrant closer monitoring. A flat or
        downward projection suggests lower near-term growth pressure. Forecasts should always be checked against anomaly
        status, data completeness, recent reporting changes, and public health context.
        """
    )

    st.plotly_chart(
        plot_trend_with_anomalies(filtered_df, state, syndrome),
        use_container_width=True,
        key="forecasting_trend_with_anomalies",
    )
    forecast_df, metrics = forecast_series(filtered_df, state=state, syndrome=syndrome, periods=7, model_name=forecast_model)
    if forecast_df.empty:
        st.warning(metrics.get("error", "Forecast unavailable."))
    else:
        forecast_state = metrics.get("state", state)
        forecast_syndrome = metrics.get("syndrome", syndrome)
        show_forecast_source(filtered_df, forecast_state, forecast_syndrome)
        if forecast_state != state or forecast_syndrome != syndrome:
            st.info(f"Selected series has limited history. Showing forecast for {forecast_state} - {forecast_syndrome}.")
        st.plotly_chart(
            plot_forecast(forecast_df, f"7-period forecast: {forecast_state} - {forecast_syndrome}"),
            use_container_width=True,
            key="forecasting_forecast",
        )
        f1, f2, f3, f4, f5 = st.columns(5)
        f1.metric("Forecast Model", metrics.get("model", "N/A"))
        f2.metric("MAE", f"{metrics.get('mae', 0):.4f}" if metrics.get("mae") is not None else "N/A")
        f3.metric("RMSE", f"{metrics.get('rmse', 0):.4f}" if metrics.get("rmse") is not None else "N/A")
        f4.metric("sMAPE", f"{metrics.get('smape', 0):.2f}%" if metrics.get("smape") is not None else "N/A")
        f5.metric("WMAPE", f"{metrics.get('wmape', 0):.2f}%" if metrics.get("wmape") is not None else "N/A")
        model_details = []
        if metrics.get("requested_model"):
            model_details.append(f"Requested: {metrics['requested_model']}")
        if metrics.get("arima_order"):
            model_details.append(f"ARIMA order: {metrics['arima_order']}")
        if metrics.get("window"):
            model_details.append(f"Moving average window: {metrics['window']}")
        if metrics.get("selection_method"):
            model_details.append(f"Selection: {metrics['selection_method']}")
        if metrics.get("fallback_reason"):
            model_details.append("Fallback was used because the requested model could not complete.")
        if model_details:
            st.caption(" | ".join(model_details))
        st.markdown("### **Model Metrics and Limitations**")
        st.markdown(
            """
            - **MAE**: average absolute difference between observed and estimated values. Lower is better.
            - **RMSE**: error measure that penalizes larger misses more heavily. Lower is better.
            - **sMAPE**: symmetric percentage error. It is more stable than standard MAPE when values are small.
            - **WMAPE**: weighted percentage error across the holdout period. It is often easier to interpret for surveillance percentages.
            - **Auto model selection**: compares candidate ARIMA, exponential smoothing, moving average, naive, and drift baselines against the same holdout window, then chooses the lowest-error option.
            - **Minimum history** requires 20 observations for the selected region and syndrome.
              If a model fails, simpler models can use the same series.

            **Limitation:** forecasts are short-term analytic projections based on available historical patterns. They are
            directional planning aids, not confirmed future events, clinical predictions, or official public health guidance.
            """
        )


if page == "Data Quality":
    # Surface data quality checks before analysts interpret model outputs.
    st.markdown('<div class="section-heading">Data Quality</div>', unsafe_allow_html=True)
    st.dataframe(data_quality_table(filtered_df), use_container_width=True, hide_index=True)
    st.markdown("#### Processed Dataset Coverage")
    coverage = pd.DataFrame({
        "Metric": ["Records", "States / Regions", "Syndromes", "Start Date", "End Date"],
        "Value": [
            f"{len(filtered_df):,}",
            f"{filtered_df['state'].nunique():,}",
            f"{filtered_df['syndrome'].nunique():,}",
            str(filtered_df["date"].min().date()),
            str(filtered_df["date"].max().date()),
        ],
    })
    st.dataframe(coverage, use_container_width=True, hide_index=True)


if page == "Methods":
    st.subheader("How to interpret the analysis")
    st.write(
        "Use this guide to trace a visit percentage from its source to a flag, score or forecast. "
        "The Whitepaper includes the full methodology, model inventory and downloadable technical report."
    )
    st.caption(f"Selected view · {view} · Full source history for the demonstration tools below")
    with st.expander("1. Identify the source and observation unit", expanded=True):
        st.markdown("""
**CDC ED Surveillance** reads weekly COVID-19, influenza and RSV visit percentages from the
[CDC NSSP dataset](https://data.cdc.gov/api/views/rdmq-nq56). Each plotted regional value is the simple
mean of available reporting rows. It can differ from a statewide estimate weighted by visit volume.

**Synthetic ED Simulation** generates daily scenarios for eight additional syndromes. The generator varies
visit volumes, seasonality, missing values and event timing. Its default seed is 42.

One processed record represents a source, region, syndrome and date. Use Data Quality to inspect coverage
and Signals → Full history to check gaps. A missing observation is different from a reported zero.
""")
    with st.expander("2. Follow the independent analytical paths"):
        st.image(str(ARCHITECTURE), use_container_width=True)
        st.write(
            "Source labels survive cleaning. Each source has separate features, detector fitting, flags and "
            "risk history. The two sets of scored rows share a file. A date filter selects existing scores "
            "without retraining the detector. Forecasts use the filtered history."
        )
    with st.expander("3. Read the baseline and detector flags"):
        st.markdown("""
The baseline uses up to seven observations of the same region and syndrome, including the current row.
It requires at least three observations. The signed Z-score divides the difference from the mean by
the sample standard deviation. Missing or constant history can leave it undefined.

**Default threshold limitation.** The absolute Z-score can reach at most 6 / √7, about 2.27.
It cannot cross the configured 2.5 threshold. Z-score magnitude still contributes points.

Each source has a 200-tree Isolation Forest. It uses the observed share, rolling mean, signed Z-score,
seven-observation growth and first difference. Missing model inputs become zero. The 3% contamination
setting influences the share of rows flagged. This percentage does not measure accuracy.
""")
    with st.expander("4. Reconstruct a risk score and review a signal"):
        st.markdown("""
| Component | Points |
| --- | --- |
| Deviation | 7 × absolute Z-score, capped at 35 |
| Positive growth | 0.25 × percentage growth from seven observations earlier, limited to 0–25 |
| Isolation Forest | 25 for a flag, otherwise 0 |
| Persistence | 15 × number of flags in the latest seven observations divided by 7 |

Scores round to one decimal. Moderate starts at 31, High at 61 and Critical at 81.
The default inclusive baseline caps the theoretical total at **80.9**, below Critical.
A score ranks review priority. It does not estimate event probability.

Overview uses one latest date. Signals can use the latest date for each series or all matching records.
Choose Full history, clear risk filters and inspect nearby observations. The CSV contains all matching pages.
Geography uses the highest latest syndrome score within each region.
""")
    with st.expander("5. Choose a forecast and read the backtest"):
        st.markdown("""
Choose one source, region and syndrome, then select at least 20 observed dates. The projection spans
seven periods, generally weeks for CDC and days for simulations. A short selection produces a warning.
The model never borrows another series.

Automatic selection compares ARIMA, smoothing, moving averages, last-value and drift baselines.
It minimizes holdout MAE and breaks ties with sMAPE. Prophet is available separately. Failed fits may
use simpler models on the same series.

Read errors alongside the plot. Interpolation precedes the split, and the same holdout is used for
selection and reporting. The displayed projection can extend a fit made before the holdout.
Check the last training date before interpreting a gap between observations and the forecast.
""")
    with st.expander("6. Compare coverage and flag rates"):
        st.write(
            "Comparative Analysis uses overlapping dates and optionally a shared region. Each weekly point "
            "divides the number of flags by available records for that source in the week ending Saturday. "
            "Different conditions and observation frequencies limit comparisons. Use the panels to study "
            "coverage and model behavior. They cannot establish disease prevalence or detector accuracy."
        )
    with st.expander("7. Check freshness and reproduce results"):
        st.write(
            f"The daily Eastern Time check requests up to {cfg['data']['max_records']:,} public rows. An open dashboard "
            "or a running background worker checks every five minutes. A failed request can use cached data "
            "and normally retries hourly. The last successful refresh records a completed fresh CDC fetch and "
            f"processing run. A warning appears after {cfg['data']['cdc_stale_days']} days without a newer CDC observation."
        )
        st.write(
            "Record the source, filter dates, selected region and syndrome, model, refresh time and code version. "
            "Preserve the input extract and output CSV. A later refresh can revise historical scores. "
            "Automated checks cover source isolation, series selection and refresh behavior. "
            "Real-world event detection still requires independently reviewed labels."
        )
    st.caption("Use public or fabricated inputs only. Optional LLM generation sends the question and retrieved context to an external service.")
    with st.expander("NLP, search, and synthetic HL7 modules"):
        tool_tab1, tool_tab2, tool_tab3 = st.tabs(["Chief Complaint NLP", "RAG Search", "Synthetic HL7"])
        with tool_tab1:
            # Demonstrate transparent chief complaint syndrome classification.
            complaint = st.text_area("Chief Complaint", value="fever cough shortness of breath for three days")
            result = classify_chief_complaint(complaint)
            n1, n2 = st.columns(2)
            n1.metric("Predicted Syndrome", result["predicted_syndrome"])
            n2.metric("Confidence", f"{result['confidence']:.0%}")
            st.dataframe(
                pd.DataFrame({
                    "syndrome": list(result["scores"].keys()),
                    "score": list(result["scores"].values()),
                    "matched_terms": [", ".join(result["matched_terms"][key]) for key in result["scores"]],
                }),
                use_container_width=True,
                hide_index=True,
            )
        with tool_tab2:
            # Run retrieval over local docs and optional LLM generation for grounded answers.
            suggestions = [
                "Which states have the highest latest risk scores?",
                "What data quality issues are present in the current dataset?",
                "How does the risk score work?",
            ]
            if "rag_query" not in st.session_state:
                st.session_state["rag_query"] = suggestions[0]
            cols = st.columns(3)
            for col, suggestion in zip(cols, suggestions):
                if col.button(suggestion, use_container_width=True):
                    st.session_state["rag_query"] = suggestion
            use_llm = st.toggle("Generate answer with LLM", value=True)
            llm_model = st.text_input("LLM Model", value=cfg["model"].get("rag_model", "gpt-4.1-mini"))
            doc_paths = [
                ROOT_DIR / "README.md",
                ROOT_DIR / "reports" / "model_summary.md",
                ROOT_DIR / "reports" / "data_dictionary.md",
                ROOT_DIR / "reports" / "public_health_use_cases.md",
            ]
            with st.form("rag_search_form"):
                query = st.text_area("Ask a public health surveillance question", key="rag_query", height=80)
                submitted = st.form_submit_button("Search and Generate Answer", use_container_width=True)
            if submitted and query.strip():
                answer, sources, rag_meta = answer_rag_question(query, doc_paths, surveillance_df=filtered_df, use_llm=use_llm, model=llm_model)
                if rag_meta["mode"] == "llm_rag":
                    st.success(f"Generated with {rag_meta['model']} using retrieved local context.")
                elif rag_meta.get("llm_error"):
                    st.warning(f"LLM generation unavailable: {rag_meta['llm_error']}")
                st.write(answer)
                if not sources.empty:
                    source_view = sources[["source", "chunk_id", "score", "text"]].copy()
                    source_view["score"] = source_view["score"].round(3)
                    source_view["text"] = source_view["text"].str.slice(0, 400)
                    st.dataframe(source_view, use_container_width=True, hide_index=True)
        with tool_tab3:
            # Generate synthetic HL7-style messages for selected surveillance rows.
            state = st.selectbox("HL7 region", sorted(filtered_df["state"].unique()))
            syndrome = st.selectbox("HL7 syndrome", sorted(filtered_df.loc[filtered_df["state"] == state, "syndrome"].unique()))
            hl7_count = st.slider("Messages", min_value=1, max_value=20, value=5)
            hl7_df = generate_hl7_batch(filtered_df, state=state, syndrome=syndrome, count=hl7_count)
            if hl7_df.empty:
                st.warning("No records available for the selected state and syndrome.")
            else:
                st.dataframe(hl7_df[["patient_id", "date", "state", "syndrome", "chief_complaint"]], use_container_width=True, hide_index=True)
                selected_message = st.selectbox("HL7 Message", hl7_df["patient_id"].tolist())
                message = hl7_df.loc[hl7_df["patient_id"] == selected_message, "hl7_message"].iloc[0]
                st.code(message.replace("\r", "\n"), language="text")


if page == "Whitepaper":
    # Present the project as a research-style technical whitepaper for reviewers.
    st.markdown('<div class="section-heading">Technical Whitepaper</div>', unsafe_allow_html=True)
    st.download_button(
        "Download the technical whitepaper (PDF)",
        data=PAPER_PDF.read_bytes(), file_name=PAPER_PDF.name, mime="application/pdf",
    )
    st.markdown(
        """
        # Public Syndromic Surveillance Platform
        **Explainable Public Health Signal Intelligence Using Public Aggregate and Synthetic Data**

        ## Abstract
        The Public Syndromic Surveillance Platform is an applied public health informatics prototype that demonstrates
        how surveillance-style emergency department trend data can be transformed into explainable signal intelligence
        for analyst review. The system combines data ingestion, cleaning, feature engineering, statistical anomaly
        detection, unsupervised machine learning, risk scoring, geospatial review, short-term forecasting, data quality
        assessment, and retrieval-augmented natural-language assistance.

        The purpose of the platform is not to make clinical determinations or issue official response guidance. Its
        purpose is to show how modern surveillance analytics can support earlier review of unusual patterns, transparent
        prioritization, and responsible interpretation using public aggregate and synthetic data boundaries.
        """
    )

    w1, w2, w3, w4 = st.columns(4)
    with w1:
        st.markdown('<div class="summary-card"><h4>Research Problem</h4><p>Public health teams need earlier awareness of unusual visit patterns before final confirmed case data are available.</p></div>', unsafe_allow_html=True)
    with w2:
        st.markdown('<div class="summary-card"><h4>Technical Contribution</h4><p>The platform connects ETL, explainable models, maps, forecasts, quality checks, and RAG assistance in one workflow.</p></div>', unsafe_allow_html=True)
    with w3:
        st.markdown('<div class="summary-card"><h4>Responsible Use</h4><p>Outputs are framed as prioritization aids for human analyst review, with explicit limitations and data boundaries.</p></div>', unsafe_allow_html=True)
    with w4:
        st.markdown('<div class="summary-card"><h4>Repository Evidence</h4><p>The implementation is backed by modular source files for ingestion, cleaning, features, models, scoring, maps, and RAG.</p></div>', unsafe_allow_html=True)

    st.markdown("## 1. Public Health Problem and Motivation")
    st.markdown(
        """
        Syndromic surveillance is valuable because it can surface unusual symptom or visit patterns before traditional
        confirmed diagnosis workflows are complete. Emergency department visit trends, chief complaint concepts, and
        syndrome groupings can provide earlier situational awareness for respiratory illness, overdose-related harms,
        heat illness, gastrointestinal illness, injury patterns, mental health presentations, and other emerging concerns.

        A practical surveillance analytics system must do more than display a chart. It needs to help analysts answer:

        - Which state, region, or syndrome should be reviewed first?
        - Is the current value unusual relative to its own recent baseline?
        - Is the signal isolated, persistent, growing, or geographically concentrated?
        - Are model outputs explainable enough for review?
        - Is the data complete enough to support interpretation?
        - Can non-technical reviewers understand what the system does and what it does not do?

        This prototype addresses those questions by organizing the surveillance workflow into reviewable analytic layers
        rather than presenting a single opaque model output.
        """
    )

    st.markdown("## 2. System Architecture")
    st.markdown(
        """
        The platform follows a modular public health informatics pipeline:

        **Data ingestion -> ETL and quality checks -> feature engineering -> anomaly detection -> risk scoring -> geospatial review -> forecasting -> analyst-facing presentation -> RAG-assisted explanation**

        Each stage produces an interpretable artifact. Raw records are converted into standardized analytic records.
        Features are derived separately for each source, state, syndrome and date. Model signals are calculated
        from those features. Risk scoring converts model outputs into a bounded prioritization score. The user interface
        exposes each stage through tables, charts, maps, explanations, and assistant workflows.
        """
    )

    architecture_evidence = pd.DataFrame({
        "Pipeline Stage": [
            "Data ingestion",
            "Cleaning and standardization",
            "Feature engineering",
            "Anomaly detection",
            "Risk scoring",
            "Geospatial review",
            "Forecasting",
            "RAG assistance",
            "Presentation layer",
        ],
        "Implementation Evidence": [
            "src/refresh.py coordinates daily refreshes on Eastern Time and hourly retries. src/data_ingestion.py loads CDC records, cached data and synthetic scenarios.",
            "src/data_cleaning.py standardizes dates, geography, syndrome categories, and visit percentage fields.",
            "src/feature_engineering.py creates lag, rolling baseline, z-score, percent change, and acceleration features.",
            "src/pipeline.py separates sources before src/anomaly_detection.py fits a distinct Isolation Forest to each.",
            "src/risk_scoring.py converts model signals into a 0-100 score and Low/Moderate/High/Critical levels.",
            "src/geospatial.py aggregates state-level risk and identifies the primary syndrome risk driver.",
            "src/forecasting.py compares ARIMA, exponential smoothing, moving-average, naive, and drift candidates.",
            "src/rag_assistant.py retrieves documentation and live surveillance snapshots for grounded answers.",
            "app.py displays source-specific controls, data dates, the last successful refresh and a warning when CDC observations exceed 14 days of age.",
        ],
    })
    st.dataframe(architecture_evidence, use_container_width=True, hide_index=True)

    st.markdown("## 3. Data Boundary and Dataset Strategy")
    st.markdown(
        """
        The application uses public aggregate data and synthetic validation data only. It does not use live operational
        surveillance feeds, patient-level records, protected health information, or clinical records.

        **CDC ED Surveillance** uses weekly CDC NSSP visit percentages for COVID-19, influenza and RSV.
        The platform averages available rows by region without weighting by visit volume.
        **Synthetic ED Simulation** generates daily observations through the current Eastern date.
        **Comparative Analysis** aligns overlapping dates and optionally a shared region, then displays
        separate coverage and weekly flag rates. The models and risk histories remain independent.

        Public aggregate data provides realism for respiratory surveillance-style trends, but it can be limited in
        syndrome breadth and historical depth. Synthetic data is therefore used to expand evaluation coverage across
        additional applied surveillance use cases. The synthetic records are not intended to represent real patients or
        real events. They provide controlled patterns that allow the pipeline to be tested for overdose, heat illness,
        gastrointestinal illness, mental health crisis, suicide-related behavior, firearm injury, rash/fever, and
        neurological symptom workflows.

        This design choice improves prototype evaluation because the system can be assessed across multiple public
        health scenarios without crossing privacy boundaries or implying access to operational feeds.
        """
    )

    st.markdown("## 4. Model Selection and Rationale")
    st.markdown(
        """
        The platform uses a layered modeling strategy rather than relying on a single black-box model. This is intentional.
        Public health surveillance review requires transparency, robustness, and interpretability. Analysts need to know
        why a signal was prioritized, what baseline it was compared against, and whether the signal is persistent or
        potentially model-driven noise.

        ### Rolling Baseline
        The rolling baseline estimates recent expected behavior for each state/syndrome pair. It is used because
        surveillance trends are local to geography, syndrome, seasonality, and reporting behavior. Comparing a value to
        a national average would be less useful than comparing it to its own recent history.

        ### Z-Score Detection
        Z-score detection measures how far the observed value is from the recent rolling baseline in standard deviation
        units. It is included because it is transparent, easy to explain, and useful for identifying large deviations.
        A reviewer can understand that a high z-score means the current value is unusually far from recent expected
        behavior. The default seven-observation window includes the current value. The resulting absolute
        Z-score cannot exceed 6 / √7, about 2.27, below the 2.5 flag threshold. The magnitude still adds risk points.

        ### Isolation Forest
        Isolation Forest is used as an unsupervised anomaly detection model because public health surveillance often lacks
        labeled examples of every event type. It can identify unusual multivariate patterns across engineered features
        such as observed value, rolling baseline, z-score, percent change, and trend acceleration. It is not treated as
        a definitive event detector. It is treated as one model signal among several.

        ### Risk Scoring
        Risk scoring combines statistical severity, positive growth, unsupervised anomaly flags, and recent persistence
        into a bounded 0-100 score. This makes model output easier to prioritize and compare. The score is converted into
        Low, Moderate, High, and Critical labels so non-technical reviewers can understand the triage level while still
        seeing the underlying numeric value. With the current rolling window and weights, the rounded score
        cannot exceed 80.9. The Critical threshold of 81 is therefore unreachable under the defaults.

        ### Forecasting
        Forecasting is used for short-term directional context. The platform now supports automatic backtest-based model
        selection across ARIMA candidates, exponential smoothing variants, moving-average baselines, naive baseline, and
        drift baseline. This improves reliability because noisy surveillance series do not always fit one model family.
        Selection minimizes holdout MAE with sMAPE as the tie-breaker. Each forecast requires at least 20
        observed dates for the chosen source, region and syndrome. The seven forecast periods generally
        represent weeks for CDC and days for simulations. A short history never triggers a series substitution.

        Forecasting remains a planning aid. It does not predict confirmed events or replace analyst judgment.
        """
    )

    model_rationale = pd.DataFrame({
        "Model / Method": [
            "Rolling baseline",
            "Z-score",
            "Isolation Forest",
            "Risk score",
            "Auto forecasting",
            "Geospatial aggregation",
        ],
        "Why It Is Used": [
            "Provides a recent expected value for each state/syndrome pair.",
            "Offers a transparent measure of deviation from baseline.",
            "Detects unusual multivariate patterns without requiring labeled outbreak data.",
            "Combines several model signals into one prioritization measure for review.",
            "Chooses the best short-term statistical option based on holdout performance.",
            "Shows where elevated scores are concentrated and which syndrome is driving the state-level risk.",
        ],
        "Responsible Interpretation": [
            "Baseline is context, not proof of normal or abnormal conditions.",
            "Large deviations require review for reporting changes, artifacts, and public health context.",
            "Unsupervised flags are screening signals, not confirmations.",
            "Risk levels prioritize review; they do not mandate response.",
            "Forecasts are directional and short-term only.",
            "Geographic concentration supports situational awareness, not diagnosis.",
        ],
    })
    st.dataframe(model_rationale, use_container_width=True, hide_index=True)

    st.markdown("## 5. Model and LLM Inventory")
    st.markdown(
        """
        The platform uses multiple model types because public health surveillance requires different analytic functions:
        baseline estimation, anomaly screening, prioritization, short-term projection, retrieval, and natural-language
        explanation. A single model would be less transparent and less appropriate for this workflow.

        The current default LLM-backed assistant model is **gpt-4.1-mini**, configured through `config.yaml` as
        `model.rag_model`. If an `OPENAI_API_KEY` is not available, the assistant automatically falls back to a
        retrieval-only answer built from local documentation and the live surveillance snapshot. This fallback behavior
        keeps the application usable without requiring an external LLM call.
        """
    )

    model_inventory = pd.DataFrame({
        "Component": [
            "Rolling baseline",
            "Z-score anomaly detection",
            "Isolation Forest",
            "Risk scoring model",
            "Auto forecasting selector",
            "ARIMA",
            "Exponential Smoothing",
            "Moving Average / Naive / Drift baselines",
            "TF-IDF retrieval",
            "LLM response generation",
            "Retrieval-only fallback",
            "Synthetic data simulation",
        ],
        "Model / Method Used": [
            "Seven-period rolling mean and rolling standard deviation by state/syndrome.",
            "Absolute z-score thresholding using configurable threshold from config.yaml.",
            "scikit-learn IsolationForest with standardized engineered features and configurable contamination.",
            "Weighted deterministic score combining z-score severity, growth, Isolation Forest flag, and persistence.",
            "Backtest-based selector comparing candidate forecasting methods on the holdout window.",
            "statsmodels ARIMA with multiple candidate orders, selected by holdout error.",
            "statsmodels ExponentialSmoothing with level/trend/damped trend variants.",
            "Simple statistical baselines used when noisy or short series outperform complex models.",
            "scikit-learn TfidfVectorizer with cosine similarity over local documentation and runtime context.",
            "OpenAI Responses API using gpt-4.1-mini by default for grounded natural-language summaries.",
            "Formatted extractive/summary response from top retrieved local context chunks.",
            "Transparent rule-based synthetic syndrome time-series generation for validation coverage.",
        ],
        "Reason For Use": [
            "Provides an interpretable recent expected value for each local surveillance series.",
            "Gives reviewers a transparent measure of how unusual the current value is.",
            "Finds unusual multivariate patterns when labeled event examples are unavailable.",
            "Turns multiple model signals into a reviewable priority score without hiding the inputs.",
            "Avoids assuming one forecasting model is best across all syndromes and geographies.",
            "Useful for short-term time-series projection when autoregressive structure is present.",
            "Works well for smoothed level/trend behavior and provides a stable statistical fallback.",
            "Often competitive for noisy surveillance percentages and easier to interpret.",
            "Grounds assistant answers in repository evidence and live app context before generation.",
            "Improves readability, synthesis, and briefing quality for mixed technical/non-technical reviewers.",
            "Preserves transparency and usability when an LLM is unavailable or disabled.",
            "Expands testing across applied surveillance use cases without using patient-level data.",
        ],
        "Output Interpretation": [
            "Baseline context only; not proof that current activity is normal or abnormal.",
            "Screening flag for unusually large deviation; requires review for artifacts and context.",
            "Unsupervised signal; not confirmation of an outbreak or public health event.",
            "Prioritization aid for analyst review; not an automated decision rule.",
            "Chooses the lowest-error candidate for the available history, not a universal best model.",
            "Directional forecast only; sensitive to series length, volatility, and recent changes.",
            "Directional forecast only; may understate sharp changes or sudden outbreaks.",
            "Benchmark and fallback forecasts that support robustness and interpretability.",
            "Evidence retrieval step; quality depends on available documentation and indexed context.",
            "Draft explanation only; answer must remain grounded and human-reviewed.",
            "Context summary only; less fluent but more directly traceable.",
            "Validation support only; synthetic patterns do not prove real-world performance.",
        ],
    })
    st.dataframe(model_inventory, use_container_width=True, hide_index=True)

    st.markdown("### LLM Prompting and Grounding Design")
    st.markdown(
        """
        The RAG assistant prompt is intentionally constrained. It instructs the LLM to use only retrieved project context
        and the live surveillance snapshot. It asks for clear headings, short paragraphs, concrete bullets, and explicit
        caveats. It also instructs the model not to provide medical advice, diagnosis, treatment guidance, official
        directives, or autonomous response instructions.

        The prompt structure asks for:

        1. **Short answer**
        2. **What the platform data or documentation supports**
        3. **What an analyst or reviewer should check next**
        4. **Caveats and responsible-use boundary**

        This design makes the assistant useful for explanation and briefing while keeping the output aligned with
        analyst-reviewed public health surveillance practice.
        """
    )

    st.markdown("## 6. Why Retrieval-Augmented Generation Is Included")
    st.markdown(
        """
        Retrieval-augmented generation is included because surveillance platforms often contain more context than a
        reviewer can absorb from charts alone. A reviewer may ask: why was a region flagged, how is risk calculated,
        what data quality issues matter, what limitations apply, or how should a briefing summarize current signals?

        The assistant does not generate answers from memory alone. It retrieves project documentation, model summaries,
        data dictionaries, use case descriptions, and a live surveillance snapshot before drafting a response. This
        grounding design is important for three reasons:

        - **Traceability:** answers can be connected to local project evidence and current dashboard context.
        - **Usability:** non-technical reviewers can ask questions in plain language instead of interpreting every table manually.
        - **Governance:** responses are constrained to analyst review, data quality, methodology, limitations, and planning context.

        The RAG assistant is split into two workflows. The Public Health Query Assistant explains data, charts, methods,
        and limitations. The Policy Briefing Assistant summarizes review priorities and governance considerations in a
        leadership-ready format. Both assistants are designed to avoid medical advice, diagnosis, official directives,
        and autonomous response recommendations.
        """
    )

    st.markdown("## 7. Applied Surveillance Use Cases")
    use_case_evidence = pd.DataFrame({
        "Use Case": [
            "Opioid overdose spike detection",
            "Respiratory illness surveillance",
            "Mental health and suicide-related surveillance",
            "Firearm injury and violence surveillance",
            "Heat illness and environmental health",
            "Gastrointestinal illness monitoring",
        ],
        "How the Prototype Supports Review": [
            "Synthetic overdose-related syndrome trends can be scored for unusual increases by geography and time.",
            "Public aggregate respiratory indicators support trend review, anomaly flags, and short-term forecasting.",
            "Synthetic mental health and suicide-related categories test whether the workflow can surface regional changes.",
            "Synthetic injury categories demonstrate how nonfatal injury signals could be prioritized for review.",
            "Synthetic heat-related illness patterns test seasonal and event-like increases across regions.",
            "Synthetic gastrointestinal illness patterns test outbreak-style increases and persistence logic.",
        ],
        "Analyst-Reviewed Output": [
            "Signal table, risk level, deviation, geospatial rank, and briefing summary.",
            "Observed trend, anomaly markers, forecast direction, and state-level ranking.",
            "Priority table, geographic concentration, and responsible-use caveats.",
            "Regional signal triage and data quality checks before interpretation.",
            "Map concentration, rolling baseline deviation, and short-term monitoring context.",
            "Anomaly persistence and deviation from recent baseline.",
        ],
    })
    st.dataframe(use_case_evidence, use_container_width=True, hide_index=True)

    st.markdown("## 8. Evaluation Approach")
    st.markdown(
        """
        The evaluation approach focuses on whether the prototype produces interpretable, reviewable outputs rather than
        claiming operational validation. The current repository supports:

        - **Data coverage checks:** records analyzed, date range, states/regions, syndrome count, missingness, duplicates.
        - **Model output checks:** anomaly flags, risk levels, baseline deviation, persistence, and geographic ranking.
        - **Forecast checks:** holdout MAE, RMSE, sMAPE, WMAPE, selected model, and fallback behavior.
        - **Interface checks:** Overview uses the latest date. Signals supports latest rows per series, full history, filters, paging and export of all matches.
        - **Unit tests:** tests for simulation, cleaning, source isolation, forecast selection, risk scoring, geography and refresh recovery.

        The local run on 21 December 2026 ET yielded 4,953 CDC records and 208,120 synthetic records.
        Isolation Forest flagged 149 CDC and 6,244 synthetic observations. The 3% contamination setting
        influences both rates. These counts describe model behavior and do not measure accuracy.

        A production-grade evaluation would require jurisdiction-specific validation, threshold calibration, analyst
        feedback loops, drift monitoring, prospective testing, and documented governance review.
        """
    )

    st.markdown("## 9. Responsible AI and Governance")
    st.markdown(
        """
        Responsible surveillance analytics requires more than model accuracy. The platform is designed around human
        review, explainable outputs, and explicit boundaries.

        Governance principles demonstrated in the prototype include:

        - **Human review:** model outputs prioritize analyst attention but do not automate decisions.
        - **Explainability:** baseline, observed value, deviation, anomaly score, risk score, and risk driver are visible.
        - **Threshold calibration:** the detector threshold is configurable. Risk cutoffs are defined in code and require validation.
        - **Model versioning:** model choices and parameters should be tracked as the system evolves.
        - **Drift monitoring:** changes in reporting behavior or syndrome distribution should be monitored over time.
        - **Auditability:** retrieved context, source files, and generated outputs should be reviewable.
        - **Privacy boundary:** the prototype uses public aggregate and synthetic data only.
        - **No autonomous response:** outputs do not provide clinical diagnosis, medical advice, or official response instructions.
        """
    )

    st.markdown("## 10. Limitations")
    st.markdown(
        """
        This application is a research prototype. Important limitations include:

        - Public aggregate data can be delayed, transformed, limited in syndrome breadth, and unsuitable for fine-grained local inference.
        - Synthetic data improves testing breadth but does not prove real-world performance.
        - Anomaly detection can flag reporting artifacts, noise, or expected seasonal changes.
        - Forecasting performance varies by syndrome, geography, history length, and volatility.
        - Risk scores are prioritization aids and require calibration before operational use.
        - RAG responses depend on the quality of retrieved documentation and should be reviewed by humans.
        - The platform is not connected to live operational feeds or official response workflows.
        """
    )

    st.markdown("## 11. Repository Evidence Map")
    repository_evidence = pd.DataFrame({
        "File": [
            "src/data_ingestion.py",
            "src/data_cleaning.py",
            "src/feature_engineering.py",
            "src/anomaly_detection.py",
            "src/risk_scoring.py",
            "src/forecasting.py",
            "src/geospatial.py",
            "src/rag_assistant.py",
            "src/synthetic_data.py",
            "src/hl7_generator.py",
            "app.py",
        ],
        "Evidence Provided": [
            "Demonstrates public/cached/synthetic data loading and reproducible ingestion boundaries.",
            "Demonstrates transformation of raw surveillance-style records into standardized analytic structure.",
            "Demonstrates creation of temporal features used by anomaly detection and risk scoring.",
            "Demonstrates transparent statistical detection and unsupervised anomaly detection.",
            "Demonstrates interpretable risk prioritization logic and level assignment.",
            "Demonstrates short-term forecasting with backtest-based model selection and fallback handling.",
            "Demonstrates state-level geographic aggregation and syndrome risk-driver identification.",
            "Demonstrates grounded retrieval and response generation for analyst-facing questions.",
            "Demonstrates synthetic syndrome expansion for controlled validation and broader use-case testing.",
            "Demonstrates interoperability-oriented synthetic message generation concepts.",
            "Demonstrates the analyst-facing Streamlit application and workflow design.",
        ],
    })
    st.dataframe(repository_evidence, use_container_width=True, hide_index=True)

    st.markdown("## 12. Conclusion")
    st.markdown(
        """
        The Public Syndromic Surveillance Platform demonstrates a practical architecture for modern surveillance-style
        analytics: public and synthetic data boundaries, transparent feature engineering, layered anomaly detection,
        interpretable risk scoring, geospatial prioritization, short-term forecasting, data quality review, and grounded
        natural-language assistance.

        The central contribution is not a claim that any single model can identify public health events on its own. The
        contribution is an explainable workflow that helps reviewers move from raw surveillance-style data to structured
        signal intelligence while preserving human judgment, methodological transparency, and responsible-use boundaries.
        """
    )


st.divider()
st.caption(DISCLAIMER)
with st.expander("Sources and references"):
    render_references()
