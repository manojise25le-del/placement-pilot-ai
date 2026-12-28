"""
Performance Analytics Dashboard UI for PlacementPilot AI.
"""

import pandas as pd
import streamlit as st

from database.repository import get_student_performance_stats
from ui.styles import render_kpi_card
from utils.analytics import (
    build_company_comparison_chart,
    build_score_trend_chart,
    build_skill_dimensions_chart,
    build_topic_performance_chart,
)
from utils.pdf_report import generate_overall_progress_pdf


def render_performance_page(student: dict) -> None:
    """Render student performance metrics, Plotly charts, history table, and PDF report."""
    stats = get_student_performance_stats(student["id"])

    h_left, h_right = st.columns([2.4, 1.0], vertical_alignment="center")
    with h_left:
        st.subheader("Performance Analytics")
        st.caption("Track score improvements over time, weak topics, and interview history.")
    with h_right:
        if stats["total_interviews"] > 0:
            progress_pdf = generate_overall_progress_pdf(student, stats)
            st.download_button(
                label="Download Progress PDF",
                data=progress_pdf,
                file_name=f"PlacementPilot_Progress_{student['name'].replace(' ', '_')}.pdf",
                mime="application/pdf",
                type="primary",
                width="stretch",
            )

    if stats["total_interviews"] == 0:
        st.info("Complete at least one mock interview to view analytics and score trends.")
        if st.button("Start Mock Interview", type="primary"):
            st.session_state["current_page"] = "Mock Interview"
            st.rerun()
        return

    delta = stats["improvement_delta"]
    delta_label = f"{delta:+.1f} pts" if stats["total_interviews"] > 1 else "Baseline"
    delta_color = "#059669" if delta > 0 else "#0F172A"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Completed Interviews", str(stats["total_interviews"]), "Finished rounds", accent="#1D4ED8")
    with k2:
        render_kpi_card("Average Score", f"{stats['avg_overall']:.1f} / 10", "Overall average", accent="#2563EB")
    with k3:
        render_kpi_card("Best Score", f"{stats['best_score']:.1f} / 10", "Personal best", accent="#059669")
    with k4:
        render_kpi_card("Improvement", delta_label, "Latest vs first session", accent="#D97706", value_color=delta_color)

    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.plotly_chart(build_score_trend_chart(stats["sessions"]), width="stretch")
    with c2:
        with st.container(border=True):
            st.plotly_chart(build_skill_dimensions_chart(stats), width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        if stats["topic_scores"]:
            with st.container(border=True):
                st.plotly_chart(build_topic_performance_chart(stats["topic_scores"]), width="stretch")
    with c4:
        if stats["company_scores"]:
            with st.container(border=True):
                st.plotly_chart(build_company_comparison_chart(stats["company_scores"]), width="stretch")

    with st.container(border=True):
        st.markdown("#### Previous Interview History")
        table_rows = [
            {
                "ID": s["id"],
                "Date": str(s["started_at"])[:16],
                "Company": s["company_name"],
                "Role": s["job_role"],
                "Difficulty": s["difficulty"],
                "Type": s["interview_type"],
                "Answered": s["answered_questions"],
                "Score (/10)": round(s["overall_score"], 1),
                "Tech": round(s["technical_avg"], 1),
                "Concept": round(s["conceptual_avg"], 1),
                "Clarity": round(s["clarity_avg"], 1),
                "Engine": s["ai_mode"],
            }
            for s in stats["sessions"]
        ]
        st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)

        pick_col, btn_col = st.columns([2.4, 1.0])
        with pick_col:
            selected_sid = st.selectbox(
                "Inspect Session",
                options=[s["id"] for s in stats["sessions"]],
                format_func=lambda sid: next(
                    f"#{s['id']} — {s['company_name']} ({s['job_role']}) — {s['overall_score']:.1f}/10"
                    for s in stats["sessions"]
                    if s["id"] == sid
                ),
                label_visibility="collapsed",
            )
        with btn_col:
            if st.button("Open Full Report", type="primary", width="stretch"):
                st.session_state["selected_report_session_id"] = selected_sid
                st.session_state["current_page"] = "Interview Results"
                st.rerun()
