"""
Clean, balanced CSS theme for PlacementPilot AI.

Uses a straightforward Blue (#1D4ED8), White (#FFFFFF), and Light Grey (#F8FAFC)
palette with clean borders, subtle card accents, and readable typography.
"""

from html import escape
import streamlit as st


def inject_custom_css() -> None:
    """Apply clean SaaS styling and hide default Streamlit toolbar chrome."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: 1120px;
        }

        /* Hide noisy default Streamlit chrome & overlapping form enter hints */
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
        [data-testid="stToolbar"] { visibility: hidden; }
        [data-testid="InputInstructions"] { display: none !important; }
        header[data-testid="stHeader"] {
            background: transparent;
            height: 0.4rem;
        }

        /* Top Navigation Card */
        .st-key-pp_topbar {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.5rem 0.9rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }

        /* Welcome Banner Card */
        .st-key-pp_welcome_card {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
            border-radius: 12px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 1rem;
            color: #FFFFFF;
            box-shadow: 0 4px 12px rgba(29, 78, 216, 0.14);
        }
        .st-key-pp_welcome_card h2,
        .st-key-pp_welcome_card > div > div > div > div p {
            color: #FFFFFF;
        }
        .st-key-pp_welcome_card button {
            background-color: #FFFFFF !important;
            color: #1D4ED8 !important;
            border: none !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
        }
        .st-key-pp_welcome_card button *,
        .st-key-pp_welcome_card button p,
        .st-key-pp_welcome_card button span,
        .st-key-pp_welcome_card button div {
            color: #1D4ED8 !important;
            background-color: transparent !important;
        }
        .st-key-pp_welcome_card button:hover {
            background-color: #EFF6FF !important;
        }

        /* Native bordered containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.65rem 0.85rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
            margin-bottom: 0.75rem;
        }

        /* Clean KPI Cards with subtle top accent border */
        .pp-kpi {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #1D4ED8;
            border-radius: 10px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
        }
        .pp-kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .pp-kpi-value {
            font-size: 1.6rem;
            font-weight: 700;
            color: #0F172A;
            margin-top: 0.25rem;
        }
        .pp-kpi-sub {
            font-size: 0.8rem;
            color: #64748B;
            margin-top: 0.15rem;
        }

        /* Clean skill / topic tags */
        .pp-tag {
            display: inline-block;
            background-color: #EFF6FF;
            color: #1D4ED8;
            border: 1px solid #DBEAFE;
            border-radius: 999px;
            padding: 0.18rem 0.62rem;
            font-size: 0.78rem;
            font-weight: 600;
            margin: 0 0.3rem 0.3rem 0;
        }
        .pp-tag-green {
            background-color: #ECFDF5;
            color: #059669;
            border-color: #A7F3D0;
        }
        .pp-tag-slate {
            background-color: #F1F5F9;
            color: #334155;
            border-color: #E2E8F0;
        }

        /* Question Card with clean blue left accent */
        .pp-question-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #1D4ED8;
            border-radius: 10px;
            padding: 1.2rem 1.35rem;
            margin: 0.6rem 0 1rem 0;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        }

        /* Primary & secondary buttons */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 600;
        }
        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {
            background-color: #1D4ED8;
            border-color: #1D4ED8;
            color: #FFFFFF;
        }
        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {
            background-color: #1E40AF;
            border-color: #1E40AF;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = "#1D4ED8",
    value_color: str = "#0F172A",
) -> None:
    """Render a clean KPI card with a top accent border."""
    st.markdown(
        f"""
        <div class="pp-kpi" style="border-top-color:{accent};">
            <div class="pp-kpi-label">{escape(label)}</div>
            <div class="pp-kpi-value" style="color:{value_color};">{escape(value)}</div>
            <div class="pp-kpi-sub">{escape(subtext)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
