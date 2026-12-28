"""Unit tests for PlacementPilot AI SQLite database, auth, and repository."""

from pathlib import Path
from database.db import init_db
from database.repository import (
    authenticate_student,
    complete_interview_session,
    create_interview_session,
    create_student,
    get_all_companies,
    get_feedback_report,
    get_questions_for_setup,
    get_session_by_id,
    get_session_qa_details,
    get_student_performance_stats,
    save_answer_and_evaluation,
    save_feedback_report,
    update_student_profile,
)
from database.seed_data import seed_database


def test_db_init_and_seed(tmp_path: Path) -> None:
    db_file = tmp_path / "test_pp.db"
    init_db(db_file)
    seed_database(db_file, include_demo_student=True)

    companies = get_all_companies(db_path=db_file)
    company_names = {c["name"] for c in companies}
    assert {"TCS", "Infosys", "Wipro", "Accenture"}.issubset(company_names)

    questions = get_questions_for_setup(
        company_name="TCS",
        role="Java Developer",
        difficulty="Easy",
        interview_type="Technical",
        limit=5,
        db_path=db_file,
    )
    assert len(questions) >= 1


def test_student_registration_login_and_profile_update(tmp_path: Path) -> None:
    db_file = tmp_path / "test_auth.db"
    init_db(db_file)

    created = create_student(
        name="Sneha Rao",
        email="sneha@ise.edu",
        password="secret123",
        skills="Python, SQL",
        db_path=db_file,
    )
    assert created is not None
    assert "password_hash" not in created

    # Duplicate email returns None
    dup = create_student("Sneha", "sneha@ise.edu", "secret123", "Python", db_path=db_file)
    assert dup is None

    assert authenticate_student("sneha@ise.edu", "wrongpass", db_path=db_file) is None
    authed = authenticate_student("sneha@ise.edu", "secret123", db_path=db_file)
    assert authed is not None
    assert authed["name"] == "Sneha Rao"

    updated = update_student_profile(
        student_id=authed["id"],
        name="Sneha Rao",
        skills="Python, SQL, Django, DSA",
        branch="ISE",
        academic_year="Final Year",
        experience_level="Fresher",
        db_path=db_file,
    )
    assert updated is not None
    assert "Django" in updated["skills"]


def test_interview_session_lifecycle_and_stats(tmp_path: Path) -> None:
    db_file = tmp_path / "test_session.db"
    init_db(db_file)
    seed_database(db_file, include_demo_student=False)

    student = create_student(
        name="Kiran Kumar",
        email="kiran@ise.edu",
        password="password123",
        skills="Java, SQL, OOP",
        db_path=db_file,
    )
    assert student is not None

    session_id = create_interview_session(
        student_id=student["id"],
        company_name="TCS",
        job_role="Java Developer",
        difficulty="Medium",
        interview_type="Mixed",
        ai_mode="Demo Mode",
        total_questions=2,
        profile_analysis={"matched_skills": ["Java", "SQL"]},
        interview_plan={"plan_summary": "2-question plan"},
        db_path=db_file,
    )

    save_answer_and_evaluation(
        session_id=session_id,
        question_order=1,
        question_text="Explain OOP in Java.",
        question_topic="OOP Concepts",
        question_category="Technical",
        expected_points="Encapsulation, Inheritance, Polymorphism, Abstraction",
        student_answer="OOP has encapsulation, inheritance, polymorphism, and abstraction.",
        evaluation={
            "technical_score": 8.0,
            "conceptual_score": 7.5,
            "clarity_score": 8.5,
            "overall_score": 8.0,
            "mistake_explanation": "Good answer; add a code example.",
            "suggested_answer": "Sample model answer.",
            "followup_needed": False,
            "followup_question": "",
            "evaluator_notes": "Strong start.",
        },
        db_path=db_file,
    )

    save_feedback_report(
        session_id=session_id,
        student_id=student["id"],
        feedback={
            "overall_coach_summary": "Great start!",
            "readiness_level": "Interview Ready",
            "strengths": ["OOP Concepts"],
            "weak_topics": ["SQL Joins"],
            "study_recommendations": ["Practice SQL joins"],
            "practice_questions": ["Compare INNER vs LEFT JOIN"],
        },
        db_path=db_file,
    )

    complete_interview_session(
        session_id=session_id,
        performance_summary={"trend_label": "First Benchmark", "readiness_score": 80.0},
        db_path=db_file,
    )

    session = get_session_by_id(session_id, db_path=db_file)
    assert session is not None
    assert session["status"] == "completed"
    assert session["overall_score"] == 8.0

    qa_list = get_session_qa_details(session_id, db_path=db_file)
    assert len(qa_list) == 1
    assert qa_list[0]["technical_score"] == 8.0

    fb = get_feedback_report(session_id, db_path=db_file)
    assert fb is not None
    assert fb["readiness_level"] == "Interview Ready"

    stats = get_student_performance_stats(student["id"], db_path=db_file)
    assert stats["total_interviews"] == 1
    assert stats["avg_overall"] == 8.0
