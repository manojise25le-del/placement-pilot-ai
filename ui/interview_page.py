"""
Interview Setup and Live One-Question-at-a-Time Mock Interview page.
"""

from html import escape
import streamlit as st

import config
from agents.crew_orchestrator import PlacementCrewOrchestrator
from agents.interview_agents import PlannedQuestion
from agents.llm_provider import AIConfig
from database.repository import (
    complete_interview_session,
    create_interview_session,
    delete_session_if_empty,
    get_all_companies,
    get_company_by_name,
    get_session_by_id,
    get_session_qa_details,
    save_answer_and_evaluation,
    save_feedback_report,
)


def _finish_and_redirect(
    student: dict,
    ai_config: AIConfig,
    session_id: int,
    company_name: str,
    job_role: str,
) -> None:
    """Run Coaching & Performance Tracking agents, save results, and open Results."""
    qa_details = get_session_qa_details(session_id)
    if not qa_details:
        st.warning("Please answer at least one question before finishing the interview.")
        return

    session_row = get_session_by_id(session_id) or {}
    current_overall = float(session_row.get("overall_score", 0.0))

    with st.status("Generating personalized feedback and saving results...", expanded=True) as status:
        orchestrator = PlacementCrewOrchestrator(ai_config)
        post_bundle = orchestrator.finalize_interview(
            student=student,
            company_name=company_name,
            job_role=job_role,
            qa_details=qa_details,
            current_overall_score=current_overall,
        )
        save_feedback_report(
            session_id=session_id,
            student_id=student["id"],
            feedback=post_bundle.feedback.model_dump(),
        )
        complete_interview_session(
            session_id=session_id,
            performance_summary=post_bundle.performance_summary.model_dump(),
        )
        status.update(label="Interview completed!", state="complete", expanded=False)

    st.session_state.pop("active_interview", None)
    st.session_state["selected_report_session_id"] = session_id
    st.session_state["current_page"] = "Interview Results"
    st.rerun()


def render_interview_page(student: dict, ai_config: AIConfig) -> None:
    """Render either Interview Setup or the active Mock Interview room."""
    active = st.session_state.get("active_interview")
    if not active:
        _render_setup_screen(student, ai_config)
    else:
        _render_live_interview_screen(student, ai_config, active)


def _render_setup_screen(student: dict, ai_config: AIConfig) -> None:
    """Render clean pill-and-dropdown setup form with company snapshot."""
    st.subheader("Mock Interview Setup")
    st.caption(f"Configure your target interview • Active AI Mode: {ai_config.mode_label}")

    companies = get_all_companies()
    company_names = [c["name"] for c in companies] or ["TCS", "Infosys", "Wipro", "Accenture"]
    preselected = st.session_state.pop("preselected_company", None)
    default_company = preselected if preselected in company_names else company_names[0]

    left_col, right_col = st.columns([1.35, 1.0])

    with left_col:
        with st.container(border=True):
            selected_company = st.pills(
                "Target Company",
                options=company_names,
                default=default_company,
                selection_mode="single",
            ) or default_company

            selected_role = st.segmented_control(
                "Job Role",
                options=config.JOB_ROLES,
                default=config.JOB_ROLES[0],
                selection_mode="single",
            ) or config.JOB_ROLES[0]

            c1, c2, c3 = st.columns(3)
            with c1:
                selected_difficulty = st.selectbox("Difficulty", config.DIFFICULTY_LEVELS, index=1)
            with c2:
                selected_type = st.selectbox("Interview Type", config.INTERVIEW_TYPES, index=2)
            with c3:
                num_questions = st.selectbox("Questions", config.QUESTION_COUNT_OPTIONS, index=1)

            start_clicked = st.button(
                f"Start {selected_company} Mock Interview →",
                type="primary",
                width="stretch",
            )

        if start_clicked:
            with st.status("Preparing interview questions...", expanded=True) as status:
                st.write("Analyzing student profile and skills (Agent 1)...")
                orchestrator = PlacementCrewOrchestrator(ai_config)
                st.write("Retrieving company questions from SQLite (Agent 2)...")
                st.write("Planning question sequence (Agent 3)...")
                bundle = orchestrator.prepare_interview(
                    student=student,
                    company_name=selected_company,
                    job_role=selected_role,
                    difficulty=selected_difficulty,
                    interview_type=selected_type,
                    num_questions=int(num_questions),
                )
                if bundle.fallback_reason:
                    st.warning(bundle.fallback_reason)

                planned_questions = [q.model_dump() for q in bundle.interview_plan.questions]
                session_id = create_interview_session(
                    student_id=student["id"],
                    company_name=selected_company,
                    job_role=selected_role,
                    difficulty=selected_difficulty,
                    interview_type=selected_type,
                    ai_mode=bundle.mode_used,
                    total_questions=len(planned_questions),
                    profile_analysis=bundle.profile_analysis.model_dump(),
                    interview_plan=bundle.interview_plan.model_dump(),
                )

                st.write("Starting mock interviewer (Agent 4)...")
                first_q = PlannedQuestion.model_validate(planned_questions[0])
                turn = orchestrator.present_question(
                    company_name=selected_company,
                    job_role=selected_role,
                    question=first_q,
                    question_number=1,
                    total_questions=len(planned_questions),
                )
                status.update(label="Ready!", state="complete", expanded=False)

            st.session_state["active_interview"] = {
                "session_id": session_id,
                "company_name": selected_company,
                "job_role": selected_role,
                "difficulty": selected_difficulty,
                "interview_type": selected_type,
                "mode_used": bundle.mode_used,
                "profile_analysis": bundle.profile_analysis.model_dump(),
                "company_notes": bundle.retrieved_questions.company_notes,
                "plan_summary": bundle.interview_plan.plan_summary,
                "questions": planned_questions,
                "current_index": 0,
                "is_followup": False,
                "followup_text": "",
                "parent_answer_id": None,
                "turn_counter": 1,
                "phase": "answering",
                "current_turn": turn.model_dump(),
                "last_evaluation": None,
            }
            st.rerun()

    with right_col:
        company_info = get_company_by_name(selected_company) or {}
        with st.container(border=True):
            st.markdown(f"#### {selected_company} Hiring Focus")
            st.write(f"**Industry:** {company_info.get('industry', 'Technology')}")
            st.write(f"**Focus Areas:** {company_info.get('hiring_focus', 'Core CS fundamentals')}")
            st.write(f"**Interview Style:** {company_info.get('interview_style', 'Structured technical & HR')}")
            st.info(f"**Your Skills:** {student.get('skills', '')}")


def _render_live_interview_screen(
    student: dict,
    ai_config: AIConfig,
    active: dict,
) -> None:
    """Render one question at a time with instant answer evaluation and follow-ups."""
    questions = active["questions"]
    idx = active["current_index"]
    total = len(questions)
    current_q = PlannedQuestion.model_validate(questions[idx])
    is_followup = active["is_followup"]
    session_id = active["session_id"]

    h_left, h_right = st.columns([3.0, 1.0], vertical_alignment="center")
    with h_left:
        st.subheader(f"{active['company_name']} — {active['job_role']}")
        st.caption(f"{active['difficulty']} • {active['interview_type']} • {active['mode_used']}")
    with h_right:
        if st.button("Finish Interview", type="secondary", width="stretch"):
            _finish_and_redirect(
                student, ai_config, session_id, active["company_name"], active["job_role"]
            )

    progress_val = min(1.0, (idx + (1 if active["phase"] == "reviewed" else 0.15)) / max(total, 1))
    progress_label = (
        f"Follow-Up on Question {idx + 1} of {total}"
        if is_followup
        else f"Question {idx + 1} of {total}"
    )
    st.progress(progress_val, text=progress_label)

    with st.expander("View Agent Preparation Notes (Agents 1–3)"):
        prof = active["profile_analysis"]
        st.write(f"**Student Profile Agent:** {prof.get('skill_summary', '')}")
        st.write(f"**Interview Plan:** {active.get('plan_summary', '')}")

    turn = active["current_turn"]
    label_tag = "Follow-Up Question" if is_followup else f"Question {idx + 1} of {total}"
    tag_class = "pp-tag pp-tag-green" if is_followup else "pp-tag"
    q_text = escape(turn.get("question_to_ask", current_q.question_text))
    transition = escape(turn.get("interviewer_transition", ""))
    tip = escape(turn.get("interviewer_tip", ""))

    st.markdown(
        f"""
        <div class="pp-question-card">
            <div style="margin-bottom:0.45rem;">
                <span class="{tag_class}">{escape(label_tag)}</span>
                <span class="pp-tag pp-tag-slate">{escape(current_q.topic)}</span>
                <span class="pp-tag pp-tag-slate">{escape(current_q.category)} • {escape(current_q.difficulty)}</span>
            </div>
            <div style="font-size:0.9rem;color:#64748B;margin-bottom:0.35rem;">{transition}</div>
            <div style="font-size:1.12rem;font-weight:600;color:#0F172A;line-height:1.5;">{q_text}</div>
            <div style="font-size:0.83rem;color:#1D4ED8;margin-top:0.5rem;">Tip: {tip}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if active["phase"] == "answering":
        answer_key = f"answer_box_{session_id}_{active['turn_counter']}"
        student_answer = st.text_area(
            "Your Answer",
            key=answer_key,
            height=170,
            placeholder="Type your answer clearly (include key concepts, examples, or complexity)...",
        )

        b1, b2, b3 = st.columns([2.0, 1.0, 1.0])
        with b1:
            submit_clicked = st.button("Submit Answer", type="primary", width="stretch")
        with b2:
            skip_clicked = st.button("Skip Question", type="secondary", width="stretch")
        with b3:
            cancel_clicked = st.button("Cancel", type="secondary", width="stretch")

        if cancel_clicked:
            delete_session_if_empty(session_id)
            st.session_state.pop("active_interview", None)
            st.rerun()

        if submit_clicked or skip_clicked:
            final_answer = student_answer.strip() if submit_clicked else "Skipped by candidate."
            if submit_clicked and not final_answer:
                st.warning("Please write an answer before submitting, or click Skip Question.")
                return

            with st.spinner("Evaluating your answer..."):
                orchestrator = PlacementCrewOrchestrator(ai_config)
                asked_q = turn.get("question_to_ask", current_q.question_text)
                evaluation, _ = orchestrator.evaluate_answer(
                    company_name=active["company_name"],
                    job_role=active["job_role"],
                    question_text=asked_q,
                    expected_points=current_q.expected_points,
                    sample_answer=current_q.sample_answer,
                    question_category=current_q.category,
                    student_answer=final_answer,
                    is_followup=is_followup,
                )

                answer_id = save_answer_and_evaluation(
                    session_id=session_id,
                    question_order=idx + 1,
                    question_text=asked_q,
                    question_topic=current_q.topic,
                    question_category=current_q.category,
                    expected_points=current_q.expected_points,
                    student_answer=final_answer,
                    evaluation=evaluation.model_dump(),
                    is_followup=is_followup,
                    parent_answer_id=active.get("parent_answer_id"),
                )

            active["last_evaluation"] = evaluation.model_dump()
            if not is_followup:
                active["parent_answer_id"] = answer_id
            active["phase"] = "reviewed"
            st.session_state["active_interview"] = active
            st.rerun()

    else:
        ev = active["last_evaluation"] or {}
        with st.container(border=True):
            st.markdown("#### Answer Evaluation (Agent 5)")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Overall", f"{ev.get('overall_score', 0):.1f} / 10")
            m2.metric("Technical", f"{ev.get('technical_score', 0):.1f} / 10")
            m3.metric("Conceptual", f"{ev.get('conceptual_score', 0):.1f} / 10")
            m4.metric("Clarity", f"{ev.get('clarity_score', 0):.1f} / 10")

            st.warning(f"**Mistakes / What to Improve:** {ev.get('mistake_explanation', '')}")
            st.success(f"**Suggested Better Answer:** {ev.get('suggested_answer', '')}")

        has_followup = bool(ev.get("followup_needed") and ev.get("followup_question") and not is_followup)
        has_more_main = (idx + 1) < total

        next_col, end_col = st.columns([2.2, 1.0])
        with next_col:
            if has_followup:
                if st.button("Proceed to Follow-Up Question →", type="primary", width="stretch"):
                    orchestrator = PlacementCrewOrchestrator(ai_config)
                    turn = orchestrator.present_question(
                        company_name=active["company_name"],
                        job_role=active["job_role"],
                        question=current_q,
                        question_number=idx + 1,
                        total_questions=total,
                        is_followup=True,
                        followup_text=ev["followup_question"],
                    )
                    active["is_followup"] = True
                    active["followup_text"] = ev["followup_question"]
                    active["turn_counter"] += 1
                    active["phase"] = "answering"
                    active["current_turn"] = turn.model_dump()
                    active["last_evaluation"] = None
                    st.session_state["active_interview"] = active
                    st.rerun()
            elif has_more_main:
                if st.button(f"Next Question ({idx + 2} of {total}) →", type="primary", width="stretch"):
                    next_idx = idx + 1
                    next_q = PlannedQuestion.model_validate(questions[next_idx])
                    orchestrator = PlacementCrewOrchestrator(ai_config)
                    turn = orchestrator.present_question(
                        company_name=active["company_name"],
                        job_role=active["job_role"],
                        question=next_q,
                        question_number=next_idx + 1,
                        total_questions=total,
                    )
                    active["current_index"] = next_idx
                    active["is_followup"] = False
                    active["followup_text"] = ""
                    active["parent_answer_id"] = None
                    active["turn_counter"] += 1
                    active["phase"] = "answering"
                    active["current_turn"] = turn.model_dump()
                    active["last_evaluation"] = None
                    st.session_state["active_interview"] = active
                    st.rerun()
            else:
                if st.button("Complete & View Results →", type="primary", width="stretch"):
                    _finish_and_redirect(
                        student, ai_config, session_id, active["company_name"], active["job_role"]
                    )

        with end_col:
            if has_followup or has_more_main:
                if st.button("Finish Now", type="secondary", width="stretch"):
                    _finish_and_redirect(
                        student, ai_config, session_id, active["company_name"], active["job_role"]
                    )
