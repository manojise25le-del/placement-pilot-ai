"""
Structured output schemas and agent metadata for PlacementPilot AI's 7 AI Agents.

Using Pydantic models ensures every agent (whether powered by CrewAI + Gemini/Groq
or Smart Demo Mode) returns predictable, strongly-typed data.
"""

from typing import List
from pydantic import BaseModel, Field


AGENT_ROSTER = [
    {
        "number": 1,
        "name": "Student Profile Agent",
        "role": "Candidate Skill & Readiness Profiler",
        "responsibility": "Analyzes student skills, branch, and experience against target company requirements.",
    },
    {
        "number": 2,
        "name": "Question Retrieval Agent",
        "role": "Company Question Bank Specialist",
        "responsibility": "Queries SQLite to retrieve company-specific, role-specific, and difficulty-matched questions.",
    },
    {
        "number": 3,
        "name": "Interview Planning Agent",
        "role": "Custom Interview Architect",
        "responsibility": "Designs a tailored, ordered interview question sequence with evaluation rubrics.",
    },
    {
        "number": 4,
        "name": "Mock Interview Agent",
        "role": "Company-Specific Virtual Interviewer",
        "responsibility": "Presents one question at a time in company persona and asks dynamic follow-up questions.",
    },
    {
        "number": 5,
        "name": "Response Evaluation Agent",
        "role": "Technical & Communication Evaluator",
        "responsibility": "Scores technical accuracy, conceptual depth, and clarity out of 10, explains mistakes, and suggests better answers.",
    },
    {
        "number": 6,
        "name": "Feedback and Coaching Agent",
        "role": "Personalized Placement Mentor",
        "responsibility": "Identifies strengths, weak topics, study roadmap, and next practice questions.",
    },
    {
        "number": 7,
        "name": "Performance Tracking Agent",
        "role": "Progress & Readiness Analyst",
        "responsibility": "Tracks scores across interviews, measures improvement over time, and computes readiness.",
    },
]


class StudentProfileAnalysis(BaseModel):
    skill_summary: str = Field(description="Concise summary of the student's readiness profile.")
    matched_skills: List[str] = Field(description="Student skills relevant to the target role and company.")
    skill_gaps: List[str] = Field(description="Important role skills the student should strengthen.")
    difficulty_guidance: str = Field(description="How interview difficulty should be calibrated.")
    focus_topics: List[str] = Field(description="Priority interview topics for this student.")


class RetrievedQuestionItem(BaseModel):
    topic: str
    category: str
    difficulty: str
    question_text: str
    expected_points: str
    sample_answer: str


class RetrievedQuestionSet(BaseModel):
    company_notes: str = Field(description="Company hiring style and interview focus.")
    baseline_questions: List[RetrievedQuestionItem] = Field(description="Baseline questions retrieved from SQLite.")
    retrieval_summary: str = Field(description="Why these baseline questions were chosen.")


class PlannedQuestion(BaseModel):
    order: int
    topic: str
    category: str
    difficulty: str
    question_text: str
    expected_points: str
    sample_answer: str
    rationale: str


class InterviewPlan(BaseModel):
    plan_summary: str = Field(description="Overview of how the mock interview is structured.")
    questions: List[PlannedQuestion] = Field(description="Ordered list of questions for the interview.")


class InterviewerTurn(BaseModel):
    interviewer_transition: str = Field(description="Polite interviewer intro or transition line.")
    question_to_ask: str = Field(description="The question formatted cleanly for the student.")
    interviewer_tip: str = Field(description="Short non-spoiler tip for structuring a great answer.")


class AnswerEvaluation(BaseModel):
    technical_score: float = Field(ge=0.0, le=10.0, description="Technical correctness out of 10.")
    conceptual_score: float = Field(ge=0.0, le=10.0, description="Conceptual understanding out of 10.")
    clarity_score: float = Field(ge=0.0, le=10.0, description="Communication clarity out of 10.")
    overall_score: float = Field(ge=0.0, le=10.0, description="Overall answer score out of 10.")
    mistake_explanation: str = Field(description="Mistakes or missing points explained in simple English.")
    suggested_answer: str = Field(description="Clear, well-structured model answer.")
    followup_needed: bool = Field(description="Whether a follow-up question should be asked next.")
    followup_question: str = Field(default="", description="Contextual follow-up question if needed.")
    evaluator_notes: str = Field(default="", description="Short note summarizing the evaluation.")


class PersonalizedFeedback(BaseModel):
    overall_coach_summary: str = Field(description="Encouraging overall summary of performance.")
    readiness_level: str = Field(description="Needs Foundation, Developing, Interview Ready, or Strong Candidate.")
    strengths: List[str] = Field(description="Student strengths observed during the interview.")
    weak_topics: List[str] = Field(description="Topics where the student needs improvement.")
    study_recommendations: List[str] = Field(description="Concrete study steps in simple English.")
    practice_questions: List[str] = Field(description="Recommended practice questions for next time.")


class PerformanceSummary(BaseModel):
    trend_label: str = Field(description="First Benchmark, Improving, Steady, or Needs Focus.")
    comparison_insight: str = Field(description="Comparison of this session against past interview history.")
    readiness_score: float = Field(ge=0.0, le=100.0, description="Estimated placement readiness percentage.")
    next_milestone: str = Field(description="Clear goal for the next mock interview.")
