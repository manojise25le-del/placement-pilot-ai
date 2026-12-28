"""
Simple, clean CSS styling for PlacementPilot AI.

Keeps styling lightweight and easy to understand while applying a consistent
corporate blue (#1D4ED8), white (#FFFFFF), and light grey (#F8FAFC) theme.
"""

import streamlit as st


def inject_custom_css() -> None:
    """Apply clean spacing, card borders, and blue/white/light-grey theme."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        .block-container {
            padding-top: 3.1rem;
            padding-bottom: 2.5rem;
            max-width: 1100px;
        }

        /* Clean white bordered cards and metric tiles */
        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border-radius: 10px;
            border-color: #E2E8F0;
        }

        /* Primary blue buttons */
        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {
            background-color: #1D4ED8;
            border-color: #1D4ED8;
            color: #FFFFFF;
            border-radius: 8px;
        }
        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {
            background-color: #1E40AF;
            border-color: #1E40AF;
        }
        .stButton > button[kind="secondary"] {
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
