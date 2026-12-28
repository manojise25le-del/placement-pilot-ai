"""Tests for PlacementPilot AI's 7 agents, CrewAI agent definitions, and Demo Mode."""

from pathlib import Path

from agents.crew_orchestrator import PlacementCrewOrchestrator, build_crewai_agents
from agents.interview_agents import AGENT_ROSTER, PlannedQuestion
from agents.llm_provider import AIConfig, build_crewai_llm, resolve_ai_config
from database.db import init_db
from database.repository import (
    complete_interview_session,
    create_interview_session,
    create_student,
    get_session_qa_details,
    save_answer_and_evaluation,
    save_feedback_report,
)
from database.seed_data import seed_database


def test_agent_roster_and_provider_resolution() -> None:
    assert len(AGENT_ROSTER) == 7
    demo_cfg = resolve_ai_config(preferred_provider="demo")
    assert demo_cfg.provider_type == "demo"
    assert demo_cfg.mode_label == "Demo Mode"

    gem_cfg = resolve_ai_config(preferred_provider="gemini", runtime_gemini_key="fake-test-key")
    assert gem_cfg.provider_type == "gemini"
    assert gem_cfg.mode_label == "Gemini AI"


def test_crewai_seven_agents_build_cleanly() -> None:
    """Verify all 7 CrewAI Agents & SQLite tools instantiate cleanly."""
    gem_cfg = AIConfig("gemini", "Gemini AI", "dummy-api-key", "gemini-4-hydrogen")
    llm = build_crewai_llm(gem_cfg)
    agents = build_crewai_agents(llm)
    assert len(agents) == 7
    expected_keys = {
        "student_profile",
        "question_retrieval",
        "interview_planning",
        "mock_interview",
        "response_evaluation",
        "feedback_coaching",
        "performance_tracking",
    }
    assert set(agents.keys()) == expected_keys
    assert len(agents["question_retrieval"].tools) == 1
    assert len(agents["performance_tracking"].tools) == 1


def test_end_to_end_seven_agent_demo_pipeline(tmp_path: Path, monkeypatch) -> None:
    """Run all 7 agents end-to-end in Demo Mode with an isolated SQLite DB."""
    import config
    test_db = tmp_path / "e2e_demo.db"
    monkeypatch.setattr(config, "DATABASE_PATH", test_db)

    init_db(test_db)
    seed_database(test_db, include_demo_student=False)
    student = create_student(
        name="Rohan Verma",
        email="rohan@ise.edu",
        password="password123",
        skills="Java, OOP, SQL",
        db_path=test_db,
    )
    assert student is not None

    orchestrator = PlacementCrewOrchestrator(AIConfig("demo", "Demo Mode", "", "offline-rubric"))

    # Stage 1: Agents 1, 2, 3
    prep = orchestrator.prepare_interview(
        student=student,
        company_name="TCS",
        job_role="Java Developer",
        difficulty="Medium",
        interview_type="Mixed",
        num_questions=3,
    )
    assert len(prep.interview_plan.questions) == 3
    assert len(prep.profile_analysis.matched_skills) >= 1

    session_id = create_interview_session(
        student_id=student["id"],
        company_name="TCS",
        job_role="Java Developer",
        difficulty="Medium",
        interview_type="Mixed",
        ai_mode=prep.mode_used,
        total_questions=len(prep.interview_plan.questions),
        profile_analysis=prep.profile_analysis.model_dump(),
        interview_plan=prep.interview_plan.model_dump(),
        db_path=test_db,
    )

    # Stage 2: Agents 4 & 5
    q1 = PlannedQuestion.model_validate(prep.interview_plan.questions[0].model_dump())
    turn1 = orchestrator.present_question("TCS", "Java Developer", q1, 1, 3)
    assert turn1.question_to_ask

    # Submit a brief answer to trigger follow-up logic
    eval1, _ = orchestrator.evaluate_answer(
        company_name="TCS",
        job_role="Java Developer",
        question_text=q1.question_text,
        expected_points=q1.expected_points,
        sample_answer=q1.sample_answer,
        question_category=q1.category,
        student_answer="ArrayList uses an array while LinkedList uses nodes.",
        is_followup=False,
    )
    assert 0.0 <= eval1.overall_score <= 10.0
    assert eval1.followup_needed is True
    assert len(eval1.followup_question) > 5

    ans1_id = save_answer_and_evaluation(
        session_id=session_id,
        question_order=1,
        question_text=q1.question_text,
        question_topic=q1.topic,
        question_category=q1.category,
        expected_points=q1.expected_points,
        student_answer="ArrayList uses an array while LinkedList uses nodes.",
        evaluation=eval1.model_dump(),
        db_path=test_db,
    )

    # Answer follow-up
    eval_fu, _ = orchestrator.evaluate_answer(
        company_name="TCS",
        job_role="Java Developer",
        question_text=eval1.followup_question,
        expected_points=q1.expected_points,
        sample_answer=q1.sample_answer,
        question_category=q1.category,
        student_answer="ArrayList gives O(1) random access and LinkedList gives O(1) end insertion.",
        is_followup=True,
    )
    assert eval_fu.followup_needed is False

    save_answer_and_evaluation(
        session_id=session_id,
        question_order=1,
        question_text=eval1.followup_question,
        question_topic=q1.topic,
        question_category=q1.category,
        expected_points=q1.expected_points,
        student_answer="ArrayList gives O(1) random access and LinkedList gives O(1) end insertion.",
        evaluation=eval_fu.model_dump(),
        is_followup=True,
        parent_answer_id=ans1_id,
        db_path=test_db,
    )

    # Stage 3: Agents 6 & 7
    qa_details = get_session_qa_details(session_id, db_path=test_db)
    assert len(qa_details) == 2
    post = orchestrator.finalize_interview(
        student=student,
        company_name="TCS",
        job_role="Java Developer",
        qa_details=qa_details,
        current_overall_score=eval1.overall_score,
    )
    assert len(post.feedback.strengths) >= 1
    assert len(post.feedback.study_recommendations) >= 1
    assert post.performance_summary.trend_label == "First Benchmark"

    save_feedback_report(session_id, student["id"], post.feedback.model_dump(), db_path=test_db)
    complete_interview_session(session_id, post.performance_summary.model_dump(), db_path=test_db)

    # Verify skipped answer scores 0.0 and 7-question HR mode has 7 distinct questions
    skipped_eval, _ = orchestrator.evaluate_answer(
        company_name="Zoho",
        job_role="Python Developer",
        question_text="Tell me about yourself.",
        expected_points="Background and project experience.",
        sample_answer="Sample HR answer.",
        question_category="HR",
        student_answer="Skipped by candidate.",
        is_followup=False,
    )
    assert skipped_eval.overall_score == 0.0
    assert skipped_eval.followup_needed is False

    hr_plan = orchestrator.prepare_interview(
        student=student,
        company_name="Zoho",
        job_role="Python Developer",
        difficulty="Medium",
        interview_type="HR",
        num_questions=7,
    )
    assert len(hr_plan.interview_plan.questions) == 7
