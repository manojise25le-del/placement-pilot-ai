"""
PlacementPilot AI — Main Streamlit Application Entry Point.

Run with:
    streamlit run app.py
"""

import streamlit as st

import config
from agents.llm_provider import resolve_ai_config
from database.db import init_db
from database.seed_data import seed_database
from ui.auth_page import render_auth_page
from ui.dashboard_page import render_dashboard_page
from ui.interview_page import render_interview_page
from ui.performance_page import render_performance_page
from ui.results_page import render_results_page
from ui.styles import inject_custom_css


PAGES = ["Dashboard", "Mock Interview", "Interview Results", "Performance"]


def _bootstrap_database() -> None:
    """Create SQLite tables and seed default companies and questions once."""
    if not st.session_state.get("db_initialized"):
        init_db()
        seed_database(include_demo_student=False)
        st.session_state["db_initialized"] = True


def _render_navigation(student: dict):
    """Render a clean white top navigation bar with page tabs and settings popover."""
    current_page = st.session_state.get("current_page", "Dashboard")
    if current_page not in PAGES:
        current_page = "Dashboard"

    with st.container(key="pp_topbar"):
        col_title, col_nav, col_account = st.columns(
            [1.35, 2.75, 0.9], vertical_alignment="center"
        )

        with col_title:
            st.markdown(
                "<div style='font-size:1.15rem;font-weight:700;color:#1D4ED8;'>"
                "PlacementPilot AI</div>",
                unsafe_allow_html=True,
            )

        with col_nav:
            if st.session_state.get("_nav_synced_page") != current_page:
                st.session_state["nav_control"] = current_page
                st.session_state["_nav_synced_page"] = current_page

            selected = st.segmented_control(
                "Navigation",
                options=PAGES,
                key="nav_control",
                selection_mode="single",
                label_visibility="collapsed",
            )
            if not selected:
                st.session_state["nav_control"] = current_page
                selected = current_page
            if selected != current_page:
                st.session_state["current_page"] = selected
                st.session_state["_nav_synced_page"] = selected
                st.rerun()

        with col_account:
            with st.popover(student["name"].split()[0], width="stretch"):
                st.write(f"**{student['name']}**")
                st.caption(student["email"])
                st.divider()

                provider_choice = st.selectbox(
                    "AI Provider",
                    options=["auto", "gemini", "groq", "demo"],
                    index=["auto", "gemini", "groq", "demo"].index(
                        st.session_state.get(
                            "pref_provider",
                            config.AI_PROVIDER
                            if config.AI_PROVIDER in ["auto", "gemini", "groq", "demo"]
                            else "auto",
                        )
                    ),
                )
                st.session_state["pref_provider"] = provider_choice

                st.session_state["runtime_gemini_key"] = st.text_input(
                    "Gemini API Key (optional)",
                    type="password",
                    value=st.session_state.get("runtime_gemini_key", ""),
                    placeholder="Uses .env if empty",
                )
                st.session_state["runtime_groq_key"] = st.text_input(
                    "Groq API Key (optional)",
                    type="password",
                    value=st.session_state.get("runtime_groq_key", ""),
                    placeholder="Uses .env if empty",
                )

                active_preview = resolve_ai_config(
                    preferred_provider=st.session_state.get("pref_provider"),
                    runtime_gemini_key=st.session_state.get("runtime_gemini_key"),
                    runtime_groq_key=st.session_state.get("runtime_groq_key"),
                )
                st.caption(f"Active engine: **{active_preview.mode_label}**")

                st.divider()
                if st.button("Sign Out", type="secondary", width="stretch"):
                    st.session_state.pop("student", None)
                    st.session_state.pop("active_interview", None)
                    st.session_state["current_page"] = "Dashboard"
                    st.rerun()

    ai_config = resolve_ai_config(
        preferred_provider=st.session_state.get("pref_provider"),
        runtime_gemini_key=st.session_state.get("runtime_gemini_key"),
        runtime_groq_key=st.session_state.get("runtime_groq_key"),
    )
    return selected, ai_config


def main() -> None:
    """Configure Streamlit and render the active page."""
    st.set_page_config(
        page_title=f"{config.APP_NAME} — Mock Interview Prep",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_custom_css()
    _bootstrap_database()

    student = st.session_state.get("student")
    if not student:
        render_auth_page()
        return

    page, ai_config = _render_navigation(student)

    if page == "Dashboard":
        render_dashboard_page(student, ai_config.mode_label)
    elif page == "Mock Interview":
        render_interview_page(student, ai_config)
    elif page == "Interview Results":
        render_results_page(student)
    elif page == "Performance":
        render_performance_page(student)


if __name__ == "__main__":
    main()
