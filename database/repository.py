"""
Database repository layer for PlacementPilot AI.

Contains clean, beginner-friendly functions to create, read, and update
students, companies, interview questions, sessions, answers, evaluations,
and personalized feedback reports in SQLite.
"""

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from database.db import get_connection
from utils.auth import hash_password, verify_password


def _now_iso() -> str:
    """Return current local timestamp as a clean ISO string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _row_to_dict(row: Optional[Any]) -> Optional[Dict[str, Any]]:
    """Convert a sqlite3.Row object to a plain Python dict."""
    return dict(row) if row is not None else None


# ---------------------------------------------------------------------------
# Student Operations
# ---------------------------------------------------------------------------

def create_student(
    name: str,
    email: str,
    password: str,
    skills: str,
    branch: str = "Information Science & Engineering",
    academic_year: str = "Final Year",
    experience_level: str = "Fresher",
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """
    Register a new student and return the created student record (without password_hash).
    Returns None if the email already exists.
    """
    clean_email = email.strip().lower()
    password_hash = hash_password(password)
    created_at = _now_iso()

    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM students WHERE email = ?", (clean_email,)
        ).fetchone()
        if existing:
            return None

        cursor = conn.execute(
            """
            INSERT INTO students (
                name, email, password_hash, skills, branch,
                academic_year, experience_level, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name.strip(),
                clean_email,
                password_hash,
                skills.strip(),
                branch.strip() or "Information Science & Engineering",
                academic_year.strip() or "Final Year",
                experience_level.strip() or "Fresher",
                created_at,
            ),
        )
        student_id = cursor.lastrowid

    return get_student_by_id(student_id, db_path=db_path)


def authenticate_student(
    email: str,
    password: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Verify email + password and return student dict (without password_hash) if valid."""
    clean_email = email.strip().lower()
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE email = ?", (clean_email,)
        ).fetchone()
        if not row:
            return None
        if not verify_password(password, row["password_hash"]):
            return None
        student = dict(row)
        student.pop("password_hash", None)
        return student


def get_student_by_id(
    student_id: int,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Fetch a student profile by ID without exposing password_hash."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, name, email, skills, branch, academic_year,
                   experience_level, created_at
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        ).fetchone()
        return _row_to_dict(row)


def get_student_by_email(
    email: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Fetch a student profile by email without exposing password_hash."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, name, email, skills, branch, academic_year,
                   experience_level, created_at
            FROM students
            WHERE email = ?
            """,
            (email.strip().lower(),),
        ).fetchone()
        return _row_to_dict(row)


def update_student_profile(
    student_id: int,
    name: str,
    skills: str,
    branch: str,
    academic_year: str,
    experience_level: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Update student profile fields and return the updated record."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE students
            SET name = ?, skills = ?, branch = ?, academic_year = ?, experience_level = ?
            WHERE id = ?
            """,
            (
                name.strip(),
                skills.strip(),
                branch.strip(),
                academic_year.strip(),
                experience_level.strip(),
                student_id,
            ),
        )
    return get_student_by_id(student_id, db_path=db_path)


# ---------------------------------------------------------------------------
# Company & Question Operations
# ---------------------------------------------------------------------------

def get_all_companies(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Return all seeded companies sorted alphabetically."""
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM companies ORDER BY id ASC").fetchall()
        return [dict(r) for r in rows]


def get_company_by_name(
    company_name: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Fetch a single company record by name."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM companies WHERE LOWER(name) = LOWER(?)",
            (company_name.strip(),),
        ).fetchone()
        return _row_to_dict(row)


def get_questions_for_setup(
    company_name: str,
    role: str,
    difficulty: str,
    interview_type: str,
    limit: int = 10,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve relevant questions from SQLite prioritizing exact matches first,
    then broader role/company matches so the interview always has strong baseline material.
    """
    with get_connection(db_path) as conn:
        if interview_type == "Mixed":
            type_clause = "interview_type IN ('Technical', 'HR')"
            type_params: List[Any] = []
        else:
            type_clause = "interview_type = ?"
            type_params = [interview_type]

        # Priority score ranks exact company + role + difficulty highest
        query = f"""
            SELECT *,
                (CASE WHEN LOWER(company_name) = LOWER(?) THEN 4 ELSE 0 END) +
                (CASE WHEN LOWER(role) = LOWER(?) THEN 3 WHEN role = 'General' THEN 1 ELSE 0 END) +
                (CASE WHEN LOWER(difficulty) = LOWER(?) THEN 2 ELSE 0 END) AS relevance_score
            FROM questions
            WHERE {type_clause}
            ORDER BY relevance_score DESC, id ASC
            LIMIT ?
        """
        params = [company_name, role, difficulty, *type_params, limit]
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Interview Session Operations
# ---------------------------------------------------------------------------

def create_interview_session(
    student_id: int,
    company_name: str,
    job_role: str,
    difficulty: str,
    interview_type: str,
    ai_mode: str,
    total_questions: int,
    profile_analysis: Dict[str, Any],
    interview_plan: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> int:
    """Create a new interview session row and return its ID."""
    company = get_company_by_name(company_name, db_path=db_path)
    company_id = company["id"] if company else None

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO interview_sessions (
                student_id, company_id, company_name, job_role, difficulty,
                interview_type, ai_mode, status, total_questions,
                answered_questions, profile_analysis_json, interview_plan_json,
                started_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'in_progress', ?, 0, ?, ?, ?)
            """,
            (
                student_id,
                company_id,
                company_name,
                job_role,
                difficulty,
                interview_type,
                ai_mode,
                total_questions,
                json.dumps(profile_analysis),
                json.dumps(interview_plan),
                _now_iso(),
            ),
        )
        return int(cursor.lastrowid)


def delete_session_if_empty(
    session_id: int,
    db_path: Optional[Path] = None,
) -> None:
    """Remove an abandoned in-progress session when zero answers were recorded."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            DELETE FROM interview_sessions
            WHERE id = ? AND status = 'in_progress' AND answered_questions = 0
            """,
            (session_id,),
        )


def get_session_by_id(
    session_id: int,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Return a single interview session with decoded JSON fields."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM interview_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if not row:
            return None
        session = dict(row)
        session["profile_analysis"] = json.loads(session.get("profile_analysis_json") or "{}")
        session["interview_plan"] = json.loads(session.get("interview_plan_json") or "{}")
        session["performance_summary"] = json.loads(session.get("performance_summary_json") or "{}")
        return session


def get_student_sessions(
    student_id: int,
    completed_only: bool = False,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Return interview history for a student, newest first."""
    with get_connection(db_path) as conn:
        sql = "SELECT * FROM interview_sessions WHERE student_id = ?"
        if completed_only:
            sql += " AND status = 'completed'"
        sql += " ORDER BY id DESC"
        rows = conn.execute(sql, (student_id,)).fetchall()
        sessions = []
        for row in rows:
            item = dict(row)
            item["profile_analysis"] = json.loads(item.get("profile_analysis_json") or "{}")
            item["interview_plan"] = json.loads(item.get("interview_plan_json") or "{}")
            item["performance_summary"] = json.loads(item.get("performance_summary_json") or "{}")
            sessions.append(item)
        return sessions


def save_answer_and_evaluation(
    session_id: int,
    question_order: int,
    question_text: str,
    question_topic: str,
    question_category: str,
    expected_points: str,
    student_answer: str,
    evaluation: Dict[str, Any],
    is_followup: bool = False,
    parent_answer_id: Optional[int] = None,
    db_path: Optional[Path] = None,
) -> int:
    """
    Save the student's answer and the Response Evaluation Agent's scores.
    Updates running average scores on the parent interview_session.
    Returns the created answer_id.
    """
    now = _now_iso()
    with get_connection(db_path) as conn:
        ans_cursor = conn.execute(
            """
            INSERT INTO student_answers (
                session_id, question_order, is_followup, parent_answer_id,
                question_text, question_topic, question_category,
                expected_points, student_answer, answered_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                question_order,
                1 if is_followup else 0,
                parent_answer_id,
                question_text,
                question_topic,
                question_category,
                expected_points,
                student_answer.strip(),
                now,
            ),
        )
        answer_id = int(ans_cursor.lastrowid)

        conn.execute(
            """
            INSERT INTO evaluations (
                answer_id, session_id, technical_score, conceptual_score,
                clarity_score, overall_score, mistake_explanation,
                suggested_answer, followup_needed, followup_question,
                evaluator_notes, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                answer_id,
                session_id,
                float(evaluation.get("technical_score", 0.0)),
                float(evaluation.get("conceptual_score", 0.0)),
                float(evaluation.get("clarity_score", 0.0)),
                float(evaluation.get("overall_score", 0.0)),
                evaluation.get("mistake_explanation", ""),
                evaluation.get("suggested_answer", ""),
                1 if evaluation.get("followup_needed", False) else 0,
                evaluation.get("followup_question", ""),
                evaluation.get("evaluator_notes", ""),
                now,
            ),
        )

        # Recompute session averages
        agg = conn.execute(
            """
            SELECT
                COUNT(*) AS cnt,
                COALESCE(AVG(overall_score), 0.0) AS avg_overall,
                COALESCE(AVG(technical_score), 0.0) AS avg_tech,
                COALESCE(AVG(conceptual_score), 0.0) AS avg_concept,
                COALESCE(AVG(clarity_score), 0.0) AS avg_clarity
            FROM evaluations
            WHERE session_id = ?
            """,
            (session_id,),
        ).fetchone()

        conn.execute(
            """
            UPDATE interview_sessions
            SET answered_questions = ?,
                overall_score = ?,
                technical_avg = ?,
                conceptual_avg = ?,
                clarity_avg = ?
            WHERE id = ?
            """,
            (
                int(agg["cnt"]),
                round(float(agg["avg_overall"]), 2),
                round(float(agg["avg_tech"]), 2),
                round(float(agg["avg_concept"]), 2),
                round(float(agg["avg_clarity"]), 2),
                session_id,
            ),
        )

    return answer_id


def get_session_qa_details(
    session_id: int,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Return every question, student answer, and evaluation for a session."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                sa.id AS answer_id,
                sa.question_order,
                sa.is_followup,
                sa.parent_answer_id,
                sa.question_text,
                sa.question_topic,
                sa.question_category,
                sa.expected_points,
                sa.student_answer,
                sa.answered_at,
                ev.technical_score,
                ev.conceptual_score,
                ev.clarity_score,
                ev.overall_score,
                ev.mistake_explanation,
                ev.suggested_answer,
                ev.followup_needed,
                ev.followup_question,
                ev.evaluator_notes
            FROM student_answers sa
            LEFT JOIN evaluations ev ON ev.answer_id = sa.id
            WHERE sa.session_id = ?
            ORDER BY sa.id ASC
            """,
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def save_feedback_report(
    session_id: int,
    student_id: int,
    feedback: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> None:
    """Save or update personalized coaching feedback for an interview session."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO feedback_reports (
                session_id, student_id, strengths_json, weak_topics_json,
                study_recommendations_json, practice_questions_json,
                overall_coach_summary, readiness_level, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                strengths_json = excluded.strengths_json,
                weak_topics_json = excluded.weak_topics_json,
                study_recommendations_json = excluded.study_recommendations_json,
                practice_questions_json = excluded.practice_questions_json,
                overall_coach_summary = excluded.overall_coach_summary,
                readiness_level = excluded.readiness_level,
                created_at = excluded.created_at
            """,
            (
                session_id,
                student_id,
                json.dumps(feedback.get("strengths", [])),
                json.dumps(feedback.get("weak_topics", [])),
                json.dumps(feedback.get("study_recommendations", [])),
                json.dumps(feedback.get("practice_questions", [])),
                feedback.get("overall_coach_summary", ""),
                feedback.get("readiness_level", "Developing"),
                _now_iso(),
            ),
        )


def get_feedback_report(
    session_id: int,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Retrieve parsed feedback report for a session."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM feedback_reports WHERE session_id = ?", (session_id,)
        ).fetchone()
        if not row:
            return None
        fb = dict(row)
        fb["strengths"] = json.loads(fb.get("strengths_json") or "[]")
        fb["weak_topics"] = json.loads(fb.get("weak_topics_json") or "[]")
        fb["study_recommendations"] = json.loads(fb.get("study_recommendations_json") or "[]")
        fb["practice_questions"] = json.loads(fb.get("practice_questions_json") or "[]")
        return fb


def complete_interview_session(
    session_id: int,
    performance_summary: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> None:
    """Mark an interview session as completed and store Performance Tracking Agent summary."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE interview_sessions
            SET status = 'completed',
                performance_summary_json = ?,
                completed_at = ?
            WHERE id = ?
            """,
            (
                json.dumps(performance_summary),
                _now_iso(),
                session_id,
            ),
        )


# ---------------------------------------------------------------------------
# Performance Analytics Queries
# ---------------------------------------------------------------------------

def get_student_performance_stats(
    student_id: int,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Compute aggregate statistics, score trends, company averages,
    and topic-wise scores for a student's Performance Dashboard.
    """
    completed_sessions = get_student_sessions(
        student_id, completed_only=True, db_path=db_path
    )

    if not completed_sessions:
        return {
            "total_interviews": 0,
            "avg_overall": 0.0,
            "avg_technical": 0.0,
            "avg_conceptual": 0.0,
            "avg_clarity": 0.0,
            "best_score": 0.0,
            "latest_score": 0.0,
            "improvement_delta": 0.0,
            "sessions": [],
            "topic_scores": [],
            "company_scores": [],
        }

    chronological = list(reversed(completed_sessions))
    total = len(completed_sessions)
    avg_overall = round(sum(s["overall_score"] for s in completed_sessions) / total, 2)
    avg_tech = round(sum(s["technical_avg"] for s in completed_sessions) / total, 2)
    avg_concept = round(sum(s["conceptual_avg"] for s in completed_sessions) / total, 2)
    avg_clarity = round(sum(s["clarity_avg"] for s in completed_sessions) / total, 2)
    best_score = round(max(s["overall_score"] for s in completed_sessions), 2)
    latest_score = round(completed_sessions[0]["overall_score"], 2)
    first_score = round(chronological[0]["overall_score"], 2)
    improvement_delta = round(latest_score - first_score, 2) if total > 1 else 0.0

    with get_connection(db_path) as conn:
        topic_rows = conn.execute(
            """
            SELECT
                sa.question_topic AS topic,
                COUNT(*) AS attempts,
                ROUND(AVG(ev.overall_score), 2) AS avg_score
            FROM student_answers sa
            JOIN evaluations ev ON ev.answer_id = sa.id
            JOIN interview_sessions s ON s.id = sa.session_id
            WHERE s.student_id = ? AND s.status = 'completed'
            GROUP BY sa.question_topic
            ORDER BY avg_score ASC
            """,
            (student_id,),
        ).fetchall()

        company_rows = conn.execute(
            """
            SELECT
                company_name,
                COUNT(*) AS sessions_count,
                ROUND(AVG(overall_score), 2) AS avg_score
            FROM interview_sessions
            WHERE student_id = ? AND status = 'completed'
            GROUP BY company_name
            ORDER BY avg_score DESC
            """,
            (student_id,),
        ).fetchall()

    return {
        "total_interviews": total,
        "avg_overall": avg_overall,
        "avg_technical": avg_tech,
        "avg_conceptual": avg_concept,
        "avg_clarity": avg_clarity,
        "best_score": best_score,
        "latest_score": latest_score,
        "improvement_delta": improvement_delta,
        "sessions": completed_sessions,
        "topic_scores": [dict(r) for r in topic_rows],
        "company_scores": [dict(r) for r in company_rows],
    }
