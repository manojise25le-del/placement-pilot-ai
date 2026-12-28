"""
Smart Demo Mode engine for PlacementPilot AI.

Provides deterministic, realistic execution for all 7 AI agents whenever no
Gemini/Groq API key is configured (or when Demo Mode is explicitly selected).
Every agent performs genuine analysis using SQLite records and rubric scoring.
"""

import re
from typing import Any, Dict, List

from agents.interview_agents import (
    AnswerEvaluation,
    InterviewPlan,
    InterviewerTurn,
    PerformanceSummary,
    PersonalizedFeedback,
    PlannedQuestion,
    RetrievedQuestionItem,
    RetrievedQuestionSet,
    StudentProfileAnalysis,
)
from database.repository import (
    get_company_by_name,
    get_questions_for_setup,
    get_student_performance_stats,
)

ROLE_EXPECTED_SKILLS = {
    "Java Developer": ["java", "oop", "collections", "sql", "exception handling", "spring", "dsa", "git"],
    "Python Developer": ["python", "oop", "data structures", "sql", "apis", "decorators", "git", "testing"],
    "Software Engineer": ["dsa", "oop", "sql", "dbms", "operating systems", "networking", "git", "problem solving"],
}

SUPPLEMENTAL_QUESTIONS = [
    {
        "topic": "SQL & Databases",
        "category": "Technical",
        "difficulty": "Medium",
        "question_text": "What is a database index, and what are the trade-offs of adding too many indexes on a table?",
        "expected_points": "B-tree/lookup structure speeds up SELECT/WHERE queries, slows down INSERT/UPDATE/DELETE writes, and consumes extra storage.",
        "sample_answer": "An index is a data structure (commonly a B-tree) that helps the database locate rows quickly without scanning the full table. While it speeds up SELECT queries significantly, too many indexes slow down INSERT, UPDATE, and DELETE operations because every index must also be updated, and they consume extra disk space.",
    },
    {
        "topic": "Problem Solving & Complexity",
        "category": "Technical",
        "difficulty": "Medium",
        "question_text": "What do Time Complexity and Space Complexity mean, and why do interviewers ask about Big-O notation?",
        "expected_points": "Growth rate of runtime and memory relative to input size n; Big-O shows worst-case scalability independent of hardware.",
        "sample_answer": "Time complexity measures how execution steps grow as input size n increases, and space complexity measures extra memory used. Interviewers use Big-O notation to evaluate whether a solution stays fast and memory-safe at scale regardless of machine speed.",
    },
    {
        "topic": "Project Architecture",
        "category": "Technical",
        "difficulty": "Easy",
        "question_text": "Walk me through your favorite college project: what was the architecture, your exact role, and one bug you fixed?",
        "expected_points": "Clear problem statement, frontend/backend/database stack, individual contribution, specific debugging or optimization story.",
        "sample_answer": "In my college mini-project, we built a web application with a clean frontend, Python backend, and SQLite database. I designed the database schema and core API endpoints. One key bug I solved was duplicate record creation caused by missing email validation, which I fixed with database unique constraints and input checks.",
    },
    {
        "topic": "Career & Teamwork",
        "category": "HR",
        "difficulty": "Easy",
        "question_text": "How do you prioritize tasks when multiple project deadlines or exams happen in the same week?",
        "expected_points": "Time blocking, breaking tasks by urgency and impact, communicating early with teammates, avoiding last-minute cramming.",
        "sample_answer": "I list all tasks by deadline and weightage, break large deliverables into small daily milestones, and finish high-risk or team-blocking tasks first. If something threatens a team deadline, I communicate early so we can adjust scope cleanly.",
    },
]


def _tokenize(text: str) -> set:
    """Extract lowercase alphanumeric words (length >= 3) for simple keyword matching."""
    stop_words = {
        "the", "and", "for", "with", "that", "this", "from", "are", "was",
        "were", "have", "has", "can", "use", "used", "when", "where", "which",
        "into", "about", "your", "more", "than", "also", "like", "what", "how",
    }
    tokens = set(re.findall(r"[a-zA-Z0-9_+#]+", text.lower()))
    return {t for t in tokens if len(t) >= 3 and t not in stop_words}


# ---------------------------------------------------------------------------
# Agent 1: Student Profile Agent
# ---------------------------------------------------------------------------

def demo_student_profile_agent(
    student: Dict[str, Any],
    company_name: str,
    job_role: str,
    difficulty: str,
) -> StudentProfileAnalysis:
    raw_skills = [s.strip() for s in str(student.get("skills", "")).split(",") if s.strip()]
    lower_skills = [s.lower() for s in raw_skills]
    expected = ROLE_EXPECTED_SKILLS.get(job_role, ROLE_EXPECTED_SKILLS["Software Engineer"])

    matched = [s for s in raw_skills if any(exp in s.lower() or s.lower() in exp for exp in expected)]
    if not matched and raw_skills:
        matched = raw_skills[:3]

    gaps = [
        exp.title()
        for exp in expected
        if not any(exp in ls or ls in exp for ls in lower_skills)
    ][:4]

    focus_topics = []
    if matched:
        focus_topics.append(f"Validate core mastery in {', '.join(matched[:2])}")
    if gaps:
        focus_topics.append(f"Probe foundational readiness in {', '.join(gaps[:2])}")
    focus_topics.append(f"Align answers to {company_name}'s {difficulty.lower()} hiring bar")

    return StudentProfileAnalysis(
        skill_summary=(
            f"{student.get('name', 'Candidate')} ({student.get('branch', 'ISE')}, "
            f"{student.get('academic_year', 'Final Year')}) lists {len(raw_skills)} key skills: "
            f"{', '.join(raw_skills) if raw_skills else 'General CS'}."
        ),
        matched_skills=matched or ["Core Programming"],
        skill_gaps=gaps or ["System Design Basics"],
        difficulty_guidance=(
            f"Calibrate {difficulty} questions for a {student.get('experience_level', 'Fresher')} "
            f"targeting {job_role} at {company_name}."
        ),
        focus_topics=focus_topics,
    )


# ---------------------------------------------------------------------------
# Agent 2: Question Retrieval Agent
# ---------------------------------------------------------------------------

def demo_question_retrieval_agent(
    company_name: str,
    job_role: str,
    difficulty: str,
    interview_type: str,
) -> RetrievedQuestionSet:
    company = get_company_by_name(company_name) or {}
    db_questions = get_questions_for_setup(
        company_name=company_name,
        role=job_role,
        difficulty=difficulty,
        interview_type=interview_type,
        limit=12,
    )

    items: List[RetrievedQuestionItem] = []
    for q in db_questions:
        items.append(
            RetrievedQuestionItem(
                topic=q["topic"],
                category=q["interview_type"],
                difficulty=q["difficulty"],
                question_text=q["question_text"],
                expected_points=q["expected_points"],
                sample_answer=q["sample_answer"],
            )
        )

    company_notes = (
        f"{company.get('name', company_name)} ({company.get('industry', 'Technology')}): "
        f"{company.get('hiring_focus', 'Core CS fundamentals and communication')}. "
        f"Style: {company.get('interview_style', 'Structured technical and HR evaluation.')}"
    )

    return RetrievedQuestionSet(
        company_notes=company_notes,
        baseline_questions=items,
        retrieval_summary=f"Retrieved {len(items)} curated questions from SQLite prioritized for {company_name} / {job_role}.",
    )


# ---------------------------------------------------------------------------
# Agent 3: Interview Planning Agent
# ---------------------------------------------------------------------------

def demo_interview_planning_agent(
    profile_analysis: StudentProfileAnalysis,
    retrieved_set: RetrievedQuestionSet,
    company_name: str,
    job_role: str,
    difficulty: str,
    interview_type: str,
    num_questions: int,
) -> InterviewPlan:
    pool = list(retrieved_set.baseline_questions)
    seen_texts = {q.question_text for q in pool}

    # Add supplemental questions matching interview type if pool is smaller than num_questions
    for sup in SUPPLEMENTAL_QUESTIONS:
        if interview_type != "Mixed" and sup["category"] != interview_type:
            continue
        if sup["question_text"] not in seen_texts:
            pool.append(
                RetrievedQuestionItem(
                    topic=sup["topic"],
                    category=sup["category"],
                    difficulty=difficulty,
                    question_text=sup["question_text"],
                    expected_points=sup["expected_points"],
                    sample_answer=sup["sample_answer"],
                )
            )
            seen_texts.add(sup["question_text"])

    # In Mixed interviews, ensure at least 1 HR question is included
    selected = pool[:num_questions]
    if interview_type == "Mixed" and num_questions >= 3:
        has_hr = any(q.category == "HR" for q in selected)
        if not has_hr:
            hr_candidates = [q for q in pool if q.category == "HR"]
            if hr_candidates:
                selected[-1] = hr_candidates[0]

    planned: List[PlannedQuestion] = []
    for idx, q in enumerate(selected, start=1):
        rationale = (
            f"Selected to evaluate {q.topic} for {company_name} ({job_role}) "
            f"considering candidate profile: {', '.join(profile_analysis.matched_skills[:2])}."
        )
        planned.append(
            PlannedQuestion(
                order=idx,
                topic=q.topic,
                category=q.category,
                difficulty=q.difficulty,
                question_text=q.question_text,
                expected_points=q.expected_points,
                sample_answer=q.sample_answer,
                rationale=rationale,
            )
        )

    return InterviewPlan(
        plan_summary=(
            f"{len(planned)}-question {difficulty} {interview_type} interview plan for "
            f"{job_role} at {company_name}, tailored to candidate skills."
        ),
        questions=planned,
    )


# ---------------------------------------------------------------------------
# Agent 4: Mock Interview Agent
# ---------------------------------------------------------------------------

def demo_mock_interview_agent(
    company_name: str,
    job_role: str,
    question: PlannedQuestion,
    question_number: int,
    total_questions: int,
    is_followup: bool = False,
    followup_text: str = "",
) -> InterviewerTurn:
    if is_followup:
        return InterviewerTurn(
            interviewer_transition=(
                f"Thanks for sharing that! As a {company_name} interviewer, I'd like to "
                "dig slightly deeper into your explanation with a quick follow-up."
            ),
            question_to_ask=followup_text,
            interviewer_tip="Be concrete: give a short example, edge case, or explain 'why' it works.",
        )

    if question_number == 1:
        transition = (
            f"Welcome to your {company_name} {job_role} mock interview! Let's start with "
            f"our first question ({question.category} — {question.topic})."
        )
    elif question_number == total_questions:
        transition = (
            f"You're doing great — we're on the final planned question ({question.topic}). "
            "Take your time and structure your response clearly."
        )
    else:
        transition = (
            f"Let's move to Question {question_number} of {total_questions}, focusing on {question.topic}."
        )

    tip = (
        "Use the STAR structure (Situation, Task, Action, Result) with a concrete project example."
        if question.category == "HR"
        else "State the core definition first, then add an example or time/space trade-off."
    )

    return InterviewerTurn(
        interviewer_transition=transition,
        question_to_ask=question.question_text,
        interviewer_tip=tip,
    )


# ---------------------------------------------------------------------------
# Agent 5: Response Evaluation Agent
# ---------------------------------------------------------------------------

def demo_response_evaluation_agent(
    question_text: str,
    expected_points: str,
    sample_answer: str,
    question_category: str,
    student_answer: str,
    is_followup: bool = False,
) -> AnswerEvaluation:
    cleaned = student_answer.strip()
    words = re.findall(r"[a-zA-Z0-9_]+", cleaned)
    word_count = len(words)

    if cleaned.lower() == "skipped by candidate.":
        return AnswerEvaluation(
            technical_score=0.0,
            conceptual_score=0.0,
            clarity_score=0.0,
            overall_score=0.0,
            mistake_explanation=(
                "This question was skipped. Review the key expected concepts and model answer below "
                f"before your next mock interview: {expected_points}"
            ),
            suggested_answer=sample_answer,
            followup_needed=False,
            followup_question="",
            evaluator_notes="Question skipped by candidate.",
        )

    # Handle blank / "don't know" answers honestly
    dont_know_phrases = ["don't know", "dont know", "no idea", "not sure", "skip", "pass"]
    if word_count < 4 or any(phrase in cleaned.lower() for phrase in dont_know_phrases) and word_count < 14:
        return AnswerEvaluation(
            technical_score=2.0,
            conceptual_score=2.0,
            clarity_score=3.0,
            overall_score=2.3,
            mistake_explanation=(
                "Your response was too brief or skipped the core concept. In a real placement "
                f"interview, try explaining at least the basic idea behind: {expected_points}"
            ),
            suggested_answer=sample_answer,
            followup_needed=False,
            followup_question="",
            evaluator_notes="Needs foundational revision on this topic before your interview.",
        )

    expected_tokens = _tokenize(expected_points)
    answer_tokens = _tokenize(cleaned)
    overlap = expected_tokens.intersection(answer_tokens)
    coverage_ratio = len(overlap) / max(len(expected_tokens), 1)

    # Calculate rubric scores out of 10
    tech_score = min(9.5, max(3.5, 4.0 + coverage_ratio * 6.5))
    concept_score = min(9.5, max(3.5, 3.8 + coverage_ratio * 5.2 + (1.2 if word_count >= 25 else 0.0)))

    has_structure = any(
        marker in cleaned.lower()
        for marker in ["because", "example", "first", "whereas", "for instance", "situation", "action", "result", "o("]
    )
    clarity_score = min(
        9.5,
        max(4.0, 4.5 + (2.0 if word_count >= 20 else 0.6) + (1.8 if has_structure else 0.4) + (0.7 if "." in cleaned else 0.0)),
    )

    overall = round((tech_score * 0.4 + concept_score * 0.35 + clarity_score * 0.25), 1)
    tech_score = round(tech_score, 1)
    concept_score = round(concept_score, 1)
    clarity_score = round(clarity_score, 1)

    missing_terms = [t for t in sorted(expected_tokens - answer_tokens)][:5]
    if overall >= 8.0:
        mistake_msg = (
            "Great explanation! You covered the core concepts clearly. "
            + (f"To make it 10/10, you could also mention: {', '.join(missing_terms[:3])}." if missing_terms else "Strong structure and accuracy.")
        )
    elif overall >= 5.5:
        mistake_msg = (
            "You understood the basic idea, but your answer missed a few important technical details "
            "or concrete examples. Specifically, interviewers expect you to highlight: "
            f"{expected_points}"
        )
    else:
        mistake_msg = (
            "Your answer only touched the surface and missed several key points required for this question. "
            f"Focus on explaining these concepts clearly in simple words: {expected_points}"
        )

    # Trigger one helpful follow-up if main question scored mid-range or answer was brief
    followup_needed = (not is_followup) and (word_count < 45 or 4.0 <= overall <= 7.8)
    followup_question = ""
    if followup_needed:
        if question_category == "HR":
            followup_question = (
                "Could you share one measurable result or concrete lesson learned from that situation?"
            )
        elif missing_terms:
            followup_question = (
                f"You mentioned good points—can you briefly explain how '{missing_terms[0]}' "
                "or a real-world edge case relates to your answer?"
            )
        else:
            followup_question = (
                "Can you give one practical real-world example or trade-off where you would apply this?"
            )

    return AnswerEvaluation(
        technical_score=tech_score,
        conceptual_score=concept_score,
        clarity_score=clarity_score,
        overall_score=overall,
        mistake_explanation=mistake_msg,
        suggested_answer=sample_answer,
        followup_needed=followup_needed,
        followup_question=followup_question,
        evaluator_notes=f"Demo Rubric Evaluation (concept match: {int(coverage_ratio * 100)}%, words: {word_count}).",
    )


# ---------------------------------------------------------------------------
# Agent 6: Feedback and Coaching Agent
# ---------------------------------------------------------------------------

def demo_feedback_coaching_agent(
    student: Dict[str, Any],
    company_name: str,
    job_role: str,
    qa_details: List[Dict[str, Any]],
) -> PersonalizedFeedback:
    if not qa_details:
        return PersonalizedFeedback(
            overall_coach_summary="No answers were submitted in this session.",
            readiness_level="Needs Foundation",
            strengths=["Completed interview setup"],
            weak_topics=["Complete at least 3 questions for full evaluation"],
            study_recommendations=["Start a new session and answer each question with examples."],
            practice_questions=["Tell me about yourself and your key college project."],
        )

    avg_score = sum(float(q.get("overall_score", 0.0)) for q in qa_details) / len(qa_details)
    if avg_score >= 8.0:
        readiness = "Strong Candidate"
    elif avg_score >= 6.5:
        readiness = "Interview Ready"
    elif avg_score >= 4.5:
        readiness = "Developing"
    else:
        readiness = "Needs Foundation"

    topic_map: Dict[str, List[float]] = {}
    for q in qa_details:
        topic = q.get("question_topic", "General")
        topic_map.setdefault(topic, []).append(float(q.get("overall_score", 0.0)))

    topic_avgs = sorted(
        [(topic, sum(scores) / len(scores)) for topic, scores in topic_map.items()],
        key=lambda x: x[1],
        reverse=True,
    )

    strengths = [
        f"Solid understanding in {topic} (avg {score:.1f}/10)"
        for topic, score in topic_avgs
        if score >= 6.5
    ]
    if not strengths:
        strengths = ["Willingness to attempt answers and practice structured communication"]

    weak_topics = [
        f"{topic} (avg {score:.1f}/10 — review core definitions & examples)"
        for topic, score in topic_avgs
        if score < 6.5
    ]
    if not weak_topics:
        weak_topics = ["Deepening edge-case explanations and time/space trade-offs"]

    weak_names = [topic for topic, score in topic_avgs if score < 6.5] or [job_role]
    study_recs = [
        f"Revise {weak_names[0]} with 2-3 handwritten examples and speak them aloud in 60 seconds.",
        f"Review {company_name}'s core hiring focus areas for {job_role} before your next round.",
        "Always structure technical answers as: Definition -> Real-World Example -> Time/Space Trade-off.",
        "For HR questions, practice the STAR method (Situation, Task, Action, Result).",
    ]

    practice_qs = [
        f"Explain a real project challenge involving {weak_names[0]} and how you debugged it.",
        f"What are the top 3 best practices every {job_role} at {company_name} should follow?",
        "Compare two alternative approaches to solving a performance bottleneck in your college project.",
    ]

    summary = (
        f"Hi {student.get('name', 'Student')}, you scored {avg_score:.1f}/10 overall for "
        f"{company_name} ({job_role}). Your current status is '{readiness}'. "
        "Focus on tightening weak concepts with real examples to push above 8.0/10."
    )

    return PersonalizedFeedback(
        overall_coach_summary=summary,
        readiness_level=readiness,
        strengths=strengths,
        weak_topics=weak_topics,
        study_recommendations=study_recs,
        practice_questions=practice_qs,
    )


# ---------------------------------------------------------------------------
# Agent 7: Performance Tracking Agent
# ---------------------------------------------------------------------------

def demo_performance_tracking_agent(
    student_id: int,
    current_overall_score: float,
) -> PerformanceSummary:
    stats = get_student_performance_stats(student_id)
    past_sessions = stats.get("sessions", [])
    total_prior = len(past_sessions)

    if total_prior == 0:
        trend = "First Benchmark"
        insight = (
            f"Completed your first benchmark mock interview with {current_overall_score:.1f}/10. "
            "Future sessions will track your improvement trajectory from this baseline."
        )
    else:
        prev_avg = stats["avg_overall"]
        diff = round(current_overall_score - prev_avg, 2)
        if diff >= 0.4:
            trend = "Improving"
            insight = (
                f"Great progress! Your score ({current_overall_score:.1f}/10) is {diff:+.1f} points "
                f"above your previous average ({prev_avg:.1f}/10 across {total_prior} sessions)."
            )
        elif diff <= -0.5:
            trend = "Needs Focus"
            insight = (
                f"Your score ({current_overall_score:.1f}/10) dipped {abs(diff):.1f} points below "
                f"your prior average ({prev_avg:.1f}/10). Revisit weak topics highlighted in coaching feedback."
            )
        else:
            trend = "Steady"
            insight = (
                f"Consistent performance at {current_overall_score:.1f}/10 (prior average: {prev_avg:.1f}/10 "
                f"across {total_prior} interviews)."
            )

    readiness_score = round(min(98.0, max(15.0, current_overall_score * 10.0)), 1)
    next_target = min(10.0, round(current_overall_score + 0.8, 1))
    milestone = f"Aim for {next_target:.1f}/10 in your next mock interview by practicing your weak topics."

    return PerformanceSummary(
        trend_label=trend,
        comparison_insight=insight,
        readiness_score=readiness_score,
        next_milestone=milestone,
    )
