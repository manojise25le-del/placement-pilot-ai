"""
Student Dashboard page for PlacementPilot AI.
"""

import streamlit as st

from agents.interview_agents import AGENT_ROSTER
from database.repository import (
    get_student_performance_stats,
    get_student_sessions,
    update_student_profile,
)


def render_dashboard_page(student: dict, ai_mode_label: str) -> None:
    """Render the Student Dashboard using clean native Streamlit components."""
    head_left, head_right = st.columns([2.6, 1.0], vertical_alignment="center")
    with head_left:
        st.subheader(f"Welcome, {student['name']}")
        st.caption(f"{student['branch']} • {student['academic_year']} • AI Mode: {ai_mode_label}")
    with head_right:
        if st.button("Start Mock Interview", type="primary", width="stretch"):
            st.session_state["current_page"] = "Mock Interview"
            st.rerun()

    stats = get_student_performance_stats(student["id"])
    recent_sessions = get_student_sessions(student["id"], completed_only=True)

    # Clean native metric strip
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Completed Interviews", stats["total_interviews"], border=True)
    k2.metric("Average Score", f"{stats['avg_overall']:.1f} / 10", border=True)
    k3.metric("Best Score", f"{stats['best_score']:.1f} / 10", border=True)
    delta_label = f"{stats['improvement_delta']:+.1f} pts" if stats["total_interviews"] > 1 else "Baseline"
    k4.metric("Progress", delta_label, border=True)

    left_col, right_col = st.columns([1.45, 1.0])

    with left_col:
        with st.container(border=True):
            st.markdown("#### Recent Interview Results")
            if not recent_sessions:
                st.info("No completed interviews yet. Click **Start Mock Interview** above to begin.")
            else:
                for sess in recent_sessions[:5]:
                    c_info, c_score, c_btn = st.columns([2.3, 0.9, 1.0], vertical_alignment="center")
                    with c_info:
                        st.write(f"**{sess['company_name']} — {sess['job_role']}**")
                        st.caption(f"{sess['difficulty']} • {sess['interview_type']} • {str(sess['started_at'])[:16]}")
                    with c_score:
                        st.write(f"**{sess['overall_score']:.1f} / 10**")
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
            st.write(f"**Skills:** {student['skills']}")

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
