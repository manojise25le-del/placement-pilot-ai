"""
Student Login and Registration UI for PlacementPilot AI.
"""

import streamlit as st

from database.repository import authenticate_student, create_student
from utils.auth import validate_registration


def render_auth_page() -> None:
    """Render a clean centered Login and Registration page."""
    _, center_col, _ = st.columns([1, 2.1, 1])

    with center_col:
        st.markdown(
            """
            <div style="text-align:center;margin-bottom:1.1rem;">
                <span class="pp-tag">AI Mock Interview System</span>
                <h1 style="margin:0.35rem 0 0.25rem 0;font-size:1.9rem;color:#0F172A;">
                    PlacementPilot AI
                </h1>
                <p style="margin:0;color:#64748B;font-size:0.95rem;">
                    Company-specific interview practice, instant AI evaluation, and progress tracking.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            tab_login, tab_register = st.tabs(["Login", "Register"])

            with tab_login:
                with st.form("login_form"):
                    email = st.text_input("Email", placeholder="student@college.edu")
                    password = st.text_input("Password", type="password", placeholder="Enter password")
                    submitted = st.form_submit_button("Sign In", type="primary", width="stretch")

                if submitted:
                    if not email.strip() or not password:
                        st.error("Please enter both email and password.")
                    else:
                        student = authenticate_student(email, password)
                        if student:
                            st.session_state["student"] = student
                            st.session_state["current_page"] = "Dashboard"
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")

                st.divider()
                if st.button("Demo Student Login (Aarav Sharma)", type="secondary", width="stretch"):
                    demo_student = authenticate_student("demo.student@placementpilot.ai", "demo123")
                    if demo_student:
                        st.session_state["student"] = demo_student
                        st.session_state["current_page"] = "Dashboard"
                        st.rerun()

            with tab_register:
                with st.form("register_form"):
                    name = st.text_input("Full Name", placeholder="e.g., Priya Nair")
                    reg_email = st.text_input("Email", placeholder="priya.nair@ise.edu")
                    reg_password = st.text_input(
                        "Password (min 6 characters)",
                        type="password",
                        placeholder="Choose a password",
                    )
                    branch = st.text_input("Branch", value="Information Science & Engineering")
                    c1, c2 = st.columns(2)
                    with c1:
                        academic_year = st.selectbox(
                            "Academic Year",
                            ["Final Year", "Third Year", "Second Year", "First Year", "Recent Graduate"],
                        )
                    with c2:
                        experience_level = st.selectbox(
                            "Experience Level",
                            ["Fresher", "Fresher (Academic Projects)", "Internship Experience"],
                        )
                    skills = st.text_area(
                        "Technical Skills (comma-separated)",
                        placeholder="Java, Python, SQL, OOP, Data Structures, Git",
                        height=75,
                    )
                    reg_submitted = st.form_submit_button(
                        "Create Account",
                        type="primary",
                        width="stretch",
                    )

                if reg_submitted:
                    is_valid, err_msg = validate_registration(name, reg_email, reg_password, skills)
                    if not is_valid:
                        st.error(err_msg)
                    else:
                        created = create_student(
                            name=name,
                            email=reg_email,
                            password=reg_password,
                            skills=skills,
                            branch=branch,
                            academic_year=academic_year,
                            experience_level=experience_level,
                        )
                        if created is None:
                            st.error("An account with this email already exists.")
                        else:
                            st.session_state["student"] = created
                            st.session_state["current_page"] = "Dashboard"
                            st.rerun()
