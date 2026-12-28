"""
Interview Results, Personalized Coaching, and PDF Download page.
"""

import streamlit as st

from database.repository import (
    get_feedback_report,
    get_session_by_id,
    get_session_qa_details,
    get_student_sessions,
)
from ui.styles import render_kpi_card
from utils.pdf_report import generate_session_pdf


def render_results_page(student: dict) -> None:
    """Render detailed evaluation scores, feedback, and downloadable PDF report."""
    st.subheader("Interview Results & Feedback")

    completed_sessions = get_student_sessions(student["id"], completed_only=True)
    if not completed_sessions:
        st.info("No completed interviews found yet. Complete a mock interview to see results.")
        if st.button("Go to Mock Interview", type="primary"):
            st.session_state["current_page"] = "Mock Interview"
            st.rerun()
        return

    session_options = {
        s["id"]: f"#{s['id']} — {s['company_name']} ({s['job_role']}, {s['difficulty']}) — {s['overall_score']:.1f}/10 [{str(s['started_at'])[:16]}]"
        for s in completed_sessions
    }
    session_ids = list(session_options.keys())
    default_id = st.session_state.get("selected_report_session_id")
    default_index = session_ids.index(default_id) if default_id in session_ids else 0

    sel_col, dl_col = st.columns([2.4, 1.0], vertical_alignment="center")
    with sel_col:
        selected_id = st.selectbox(
            "Select Interview Session",
            options=session_ids,
            index=default_index,
            format_func=lambda sid: session_options[sid],
            label_visibility="collapsed",
        )
        st.session_state["selected_report_session_id"] = selected_id

    session = get_session_by_id(selected_id)
    qa_details = get_session_qa_details(selected_id)
    feedback = get_feedback_report(selected_id)

    if not session:
        st.error("Could not load selected session.")
        return

    with dl_col:
        pdf_bytes = generate_session_pdf(student, session, qa_details, feedback)
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name=f"PlacementPilot_{session['company_name']}_Session_{session['id']}.pdf",
            mime="application/pdf",
            type="primary",
            width="stretch",
        )

    readiness = (feedback or {}).get("readiness_level", "Developing")
    st.caption(
        f"{session['company_name']} • {session['job_role']} • {session['difficulty']} • "
        f"{session['interview_type']} • Readiness: {readiness} • {session['ai_mode']}"
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Overall Score", f"{session['overall_score']:.1f} / 10", f"{len(qa_details)} responses", accent="#059669")
    with k2:
        render_kpi_card("Technical", f"{session['technical_avg']:.1f} / 10", "Accuracy & key concepts", accent="#1D4ED8")
    with k3:
        render_kpi_card("Conceptual", f"{session['conceptual_avg']:.1f} / 10", "Depth of understanding", accent="#2563EB")
    with k4:
        render_kpi_card("Clarity", f"{session['clarity_avg']:.1f} / 10", "Communication structure", accent="#D97706")

    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    perf = session.get("performance_summary") or {}
    if perf:
        st.info(
            f"**Progress Tracking ({perf.get('trend_label', 'Tracked')}):** "
            f"{perf.get('comparison_insight', '')} "
            f"(Readiness: {perf.get('readiness_score', 0):.0f}% — {perf.get('next_milestone', '')})"
        )

    if feedback:
        with st.container(border=True):
            st.markdown("#### Personalized Coaching & Study Plan")
            if feedback.get("overall_coach_summary"):
                st.write(feedback["overall_coach_summary"])

            col_s, col_w = st.columns(2)
            with col_s:
                st.markdown("**Strengths**")
                for item in feedback.get("strengths", []):
                    st.success(item)
            with col_w:
                st.markdown("**Weak Topics to Improve**")
                for item in feedback.get("weak_topics", []):
                    st.warning(item)

            col_rec, col_prac = st.columns(2)
            with col_rec:
                st.markdown("**What to Study Next**")
                for idx, rec in enumerate(feedback.get("study_recommendations", []), start=1):
                    st.write(f"{idx}. {rec}")
            with col_prac:
                st.markdown("**Practice Questions**")
                for idx, pq in enumerate(feedback.get("practice_questions", []), start=1):
                    st.write(f"{idx}. {pq}")

    st.markdown("#### Question-by-Question Review")
    for idx, qa in enumerate(qa_details, start=1):
        label = "Follow-Up" if qa.get("is_followup") else f"Question {idx}"
        score = float(qa.get("overall_score", 0.0))

        with st.expander(f"{label} — {qa.get('question_topic', 'General')} ({score:.1f}/10)", expanded=(idx == 1)):
            st.write(f"**Question:** {qa.get('question_text', '')}")
            st.caption(
                f"Category: {qa.get('question_category', 'Technical')} | "
                f"Technical {qa.get('technical_score', 0):.1f}/10 | "
                f"Conceptual {qa.get('conceptual_score', 0):.1f}/10 | "
                f"Clarity {qa.get('clarity_score', 0):.1f}/10"
            )
            st.info(f"**Your Answer:** {qa.get('student_answer', '')}")
            st.warning(f"**Mistakes / Gaps:** {qa.get('mistake_explanation', '')}")
            st.success(f"**Suggested Better Answer:** {qa.get('suggested_answer', '')}")
