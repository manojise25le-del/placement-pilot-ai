"""
SQLite database connection and schema initialization for PlacementPilot AI.

Tables created:
1. students           - Registered student profiles and skills
2. companies          - Target placement companies and hiring focus
3. questions          - Curated interview question bank
4. interview_sessions - Interview metadata, agent plans, and overall scores
5. student_answers    - Questions asked and student responses
6. evaluations        - Per-answer AI evaluation scores and explanations
7. feedback_reports   - Personalized coaching feedback and practice plans
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

import config


def get_db_path(db_path: Optional[Path] = None) -> Path:
    """Return the active SQLite database path."""
    path = Path(db_path) if db_path is not None else config.DATABASE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def get_connection(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    """
    Context manager that opens a SQLite connection with foreign keys enabled
    and dict-like row access (`sqlite3.Row`).
    """
    conn = sqlite3.connect(str(get_db_path(db_path)), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[Path] = None) -> None:
    """Create all SQLite tables if they do not already exist."""
    schema_sql = """
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        skills TEXT NOT NULL DEFAULT '',
        branch TEXT NOT NULL DEFAULT 'Information Science & Engineering',
        academic_year TEXT NOT NULL DEFAULT 'Final Year',
        experience_level TEXT NOT NULL DEFAULT 'Fresher',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        industry TEXT NOT NULL,
        hiring_focus TEXT NOT NULL,
        interview_style TEXT NOT NULL,
        description TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER,
        company_name TEXT NOT NULL,
        role TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        interview_type TEXT NOT NULL,
        topic TEXT NOT NULL,
        question_text TEXT NOT NULL,
        expected_points TEXT NOT NULL,
        sample_answer TEXT NOT NULL,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS interview_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        company_id INTEGER,
        company_name TEXT NOT NULL,
        job_role TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        interview_type TEXT NOT NULL,
        ai_mode TEXT NOT NULL DEFAULT 'Demo Mode',
        status TEXT NOT NULL DEFAULT 'in_progress',
        total_questions INTEGER NOT NULL DEFAULT 0,
        answered_questions INTEGER NOT NULL DEFAULT 0,
        overall_score REAL NOT NULL DEFAULT 0.0,
        technical_avg REAL NOT NULL DEFAULT 0.0,
        conceptual_avg REAL NOT NULL DEFAULT 0.0,
        clarity_avg REAL NOT NULL DEFAULT 0.0,
        profile_analysis_json TEXT NOT NULL DEFAULT '{}',
        interview_plan_json TEXT NOT NULL DEFAULT '{}',
        performance_summary_json TEXT NOT NULL DEFAULT '{}',
        started_at TEXT NOT NULL,
        completed_at TEXT,
        FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS student_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        question_order INTEGER NOT NULL,
        is_followup INTEGER NOT NULL DEFAULT 0,
        parent_answer_id INTEGER,
        question_text TEXT NOT NULL,
        question_topic TEXT NOT NULL,
        question_category TEXT NOT NULL,
        expected_points TEXT NOT NULL DEFAULT '',
        student_answer TEXT NOT NULL,
        answered_at TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES interview_sessions(id) ON DELETE CASCADE,
        FOREIGN KEY (parent_answer_id) REFERENCES student_answers(id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        answer_id INTEGER NOT NULL UNIQUE,
        session_id INTEGER NOT NULL,
        technical_score REAL NOT NULL DEFAULT 0.0,
        conceptual_score REAL NOT NULL DEFAULT 0.0,
        clarity_score REAL NOT NULL DEFAULT 0.0,
        overall_score REAL NOT NULL DEFAULT 0.0,
        mistake_explanation TEXT NOT NULL,
        suggested_answer TEXT NOT NULL,
        followup_needed INTEGER NOT NULL DEFAULT 0,
        followup_question TEXT NOT NULL DEFAULT '',
        evaluator_notes TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        FOREIGN KEY (answer_id) REFERENCES student_answers(id) ON DELETE CASCADE,
        FOREIGN KEY (session_id) REFERENCES interview_sessions(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS feedback_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL UNIQUE,
        student_id INTEGER NOT NULL,
        strengths_json TEXT NOT NULL DEFAULT '[]',
        weak_topics_json TEXT NOT NULL DEFAULT '[]',
        study_recommendations_json TEXT NOT NULL DEFAULT '[]',
        practice_questions_json TEXT NOT NULL DEFAULT '[]',
        overall_coach_summary TEXT NOT NULL DEFAULT '',
        readiness_level TEXT NOT NULL DEFAULT 'Developing',
        created_at TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES interview_sessions(id) ON DELETE CASCADE,
        FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
    );
    """

    with get_connection(db_path) as conn:
        conn.executescript(schema_sql)
