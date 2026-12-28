"""Tests for Plotly charts and ReportLab PDF generation."""

from utils.analytics import (
    build_company_comparison_chart,
    build_score_trend_chart,
    build_skill_dimensions_chart,
    build_topic_performance_chart,
)
from utils.pdf_report import generate_overall_progress_pdf, generate_session_pdf


def test_pdf_and_chart_generation() -> None:
    student = {
        "name": "Aarav Sharma",
        "email": "aarav@ise.edu",
        "branch": "Information Science & Engineering",
        "academic_year": "Final Year",
        "skills": "Java, Python, SQL",
    }
    session = {
        "id": 1,
        "company_name": "TCS",
        "job_role": "Java Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "ai_mode": "Demo Mode",
        "overall_score": 7.8,
        "technical_avg": 8.0,
        "conceptual_avg": 7.5,
        "clarity_avg": 7.9,
        "answered_questions": 2,
        "started_at": "2026-12-28 18:00:00",
    }
    qa_details = [
        {
            "is_followup": 0,
            "question_topic": "OOP Concepts",
            "question_category": "Technical",
            "question_text": "Explain Java OOP pillars.",
            "student_answer": "Encapsulation, Inheritance, Polymorphism, Abstraction.",
            "technical_score": 8.0,
            "conceptual_score": 7.5,
            "clarity_score": 7.9,
            "overall_score": 7.8,
            "mistake_explanation": "Add a concrete example.",
            "suggested_answer": "Use a Banking Account hierarchy example.",
        }
    ]
    feedback = {
        "overall_coach_summary": "Solid fundamentals.",
        "readiness_level": "Interview Ready",
        "strengths": ["Clear OOP fundamentals"],
        "weak_topics": ["SQL indexing"],
        "study_recommendations": ["Practice B-tree index trade-offs"],
        "practice_questions": ["Explain HashMap internals"],
    }

    session_pdf = generate_session_pdf(student, session, qa_details, feedback)
    assert session_pdf.startswith(b"%PDF")
    assert len(session_pdf) > 1000

    stats = {
        "total_interviews": 1,
        "avg_overall": 7.8,
        "avg_technical": 8.0,
        "avg_conceptual": 7.5,
        "avg_clarity": 7.9,
        "best_score": 7.8,
        "improvement_delta": 0.0,
        "sessions": [session],
        "topic_scores": [{"topic": "OOP Concepts", "attempts": 1, "avg_score": 7.8}],
        "company_scores": [{"company_name": "TCS", "sessions_count": 1, "avg_score": 7.8}],
    }
    progress_pdf = generate_overall_progress_pdf(student, stats)
    assert progress_pdf.startswith(b"%PDF")

    fig1 = build_score_trend_chart(stats["sessions"])
    fig2 = build_skill_dimensions_chart(stats)
    fig3 = build_topic_performance_chart(stats["topic_scores"])
    fig4 = build_company_comparison_chart(stats["company_scores"])
    assert len(fig1.data) == 3
    assert len(fig2.data) == 1
    assert len(fig3.data) == 1
    assert len(fig4.data) == 1
