"""
Student Dashboard page for PlacementPilot AI.
"""

from html import escape
import streamlit as st

from agents.interview_agents import AGENT_ROSTER
from database.repository import (
    delete_session_if_empty,
    get_all_companies,
    get_student_performance_stats,
    get_student_sessions,
    update_student_profile,
)
from ui.styles import render_kpi_card


def _readiness_label(stats: dict) -> str:
    if stats["total_interviews"] == 0:
        return "Ready to Start"
    avg = stats["avg_overall"]
    if avg >= 7.0:
        return "Placement Ready"
    if avg >= 5.0:
        return "Developing"
    return "Needs Practice"


def render_dashboard_page(student: dict, ai_mode_label: str) -> None:
    """Render a clean, polished Student Dashboard."""
    stats = get_student_performance_stats(student["id"])
    recent_sessions = get_student_sessions(student["id"], completed_only=True)
    readiness = _readiness_label(stats)

    # Clean Blue Welcome Card with direct Start CTA
    with st.container(key="pp_welcome_card"):
        w_left, w_right = st.columns([2.3, 1.0], vertical_alignment="center")
        with w_left:
            st.markdown(
                f"""
                <h2 style="margin:0;font-size:1.5rem;font-weight:700;">
                    Welcome back, {escape(student['name'])}
                </h2>
                <p style="margin:0.3rem 0 0 0;font-size:0.9rem;color:#DBEAFE;">
                    {escape(student['branch'])} • {escape(student['academic_year'])} •
                    Readiness: <strong>{escape(readiness)}</strong> • Mode: {escape(ai_mode_label)}
                </p>
                """,
                unsafe_allow_html=True,
            )
        with w_right:
            if st.button("Start Mock Interview →", key="dash_start_btn", width="stretch"):
                st.session_state["current_page"] = "Mock Interview"
                st.rerun()

    # 4 Top-Accented KPI Cards
    company_scores = stats.get("company_scores", [])
    top_company = company_scores[0]["company_name"] if company_scores else "—"
    top_sub = (
        f"Avg {company_scores[0]['avg_score']:.1f}/10"
        if company_scores
        else "No sessions yet"
    )
    delta = stats["improvement_delta"]
    delta_label = f"{delta:+.1f} pts" if stats["total_interviews"] > 1 else "Baseline"
    delta_color = "#059669" if delta > 0 else "#0F172A"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Completed Interviews", str(stats["total_interviews"]), "Saved in SQLite", accent="#1D4ED8")
    with k2:
        render_kpi_card("Average Score", f"{stats['avg_overall']:.1f} / 10", f"Tech {stats['avg_technical']:.1f} • Clarity {stats['avg_clarity']:.1f}", accent="#2563EB")
    with k3:
        render_kpi_card("Top Company", top_company, top_sub, accent="#059669")
    with k4:
        render_kpi_card("Progress", delta_label, "Latest vs first round", accent="#D97706", value_color=delta_color)

    # Active paused interview banner if one is in progress
    active_iv = st.session_state.get("active_interview")
    if active_iv:
        with st.container(border=True):
            a_msg, a_res, a_dis = st.columns([2.4, 0.9, 0.9], vertical_alignment="center")
            with a_msg:
                st.write(
                    f"**Paused Interview:** {active_iv['company_name']} ({active_iv['job_role']}) — "
                    f"Question {active_iv['current_index'] + 1} of {len(active_iv['questions'])}"
                )
            with a_res:
                if st.button("Resume →", type="primary", key="dash_resume_iv", width="stretch"):
                    st.session_state["current_page"] = "Mock Interview"
                    st.rerun()
            with a_dis:
                if st.button("Discard", type="secondary", key="dash_discard_iv", width="stretch"):
                    delete_session_if_empty(active_iv["session_id"])
                    st.session_state.pop("active_interview", None)
                    st.rerun()

    # Quick Start by Company Pills
    with st.container(border=True):
        st.markdown("**Quick Start by Company** — Click a company to start setup:")
        companies = [c["name"] for c in get_all_companies()] or ["TCS", "Infosys", "Wipro", "Accenture"]
        picked = st.pills(
            "Companies",
            options=companies,
            selection_mode="single",
            label_visibility="collapsed",
        )
        if picked:
            if active_iv:
                delete_session_if_empty(active_iv["session_id"])
                st.session_state.pop("active_interview", None)
            st.session_state["preselected_company"] = picked
            st.session_state["current_page"] = "Mock Interview"
            st.rerun()

    left_col, right_col = st.columns([1.45, 1.0])

    with left_col:
        with st.container(border=True):
            st.markdown("#### Recent Interview Results")
            if not recent_sessions:
                st.info("No completed interviews yet. Pick a company above or click **Start Mock Interview**.")
            else:
                for sess in recent_sessions[:5]:
                    c_info, c_score, c_btn = st.columns([2.3, 0.9, 1.0], vertical_alignment="center")
                    with c_info:
                        st.write(f"**{sess['company_name']} — {sess['job_role']}**")
                        st.caption(f"{sess['difficulty']} • {sess['interview_type']} • {str(sess['started_at'])[:16]}")
                    with c_score:
                        score_val = sess["overall_score"]
                        cls = "pp-tag pp-tag-green" if score_val >= 7.0 else "pp-tag"
                        st.markdown(f'<span class="{cls}">{score_val:.1f} / 10</span>', unsafe_allow_html=True)
                    with c_btn:
                        if st.button("View Report", key=f"dash_open_{sess['id']}", width="stretch"):
                            st.session_state["selected_report_session_id"] = sess["id"]
                            st.session_state["current_page"] = "Interview Results"
                            st.rerun()
                    st.divider()

    with right_col:
        with st.container(border=True):
            st.markdown("#### Student Profile & Skills")
            st.write(f"**Email:** {student['email']}")
            st.write(f"**Experience:** {student['experience_level']}")
            skills_list = [s.strip() for s in student.get("skills", "").split(",") if s.strip()]
            tags_html = "".join(f'<span class="pp-tag">{escape(s)}</span>' for s in skills_list)
            st.markdown(f"<div style='margin-bottom:0.65rem;'>{tags_html}</div>", unsafe_allow_html=True)

            with st.expander("Update Skills & Profile"):
                with st.form("edit_profile_form"):
                    new_name = st.text_input("Name", value=student["name"])
                    new_skills = st.text_area("Skills (comma-separated)", value=student["skills"], height=75)
                    new_branch = st.text_input("Branch", value=student["branch"])
                    new_year = st.text_input("Academic Year", value=student["academic_year"])
                    new_exp = st.text_input("Experience Level", value=student["experience_level"])
                    save_btn = st.form_submit_button("Save Profile", type="primary", width="stretch")

                if save_btn:
                    if not new_name.strip() or not new_skills.strip():
                        st.error("Name and skills cannot be empty.")
                    else:
                        updated = update_student_profile(
                            student_id=student["id"],
                            name=new_name,
                            skills=new_skills,
                            branch=new_branch,
                            academic_year=new_year,
                            experience_level=new_exp,
                        )
                        if updated:
                            st.session_state["student"] = updated
                            st.success("Profile updated!")
                            st.rerun()

        with st.expander("How the 7 AI Agents Work"):
            for agent in AGENT_ROSTER:
                st.write(f"**{agent['number']}. {agent['name']}** — {agent['responsibility']}")
