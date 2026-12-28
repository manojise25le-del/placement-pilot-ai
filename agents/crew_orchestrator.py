"""
Multi-Agent CrewAI Orchestrator for PlacementPilot AI.

Implements 7 specialized CrewAI agents working in clear stages:
1. Student Profile Agent       - Analyzes candidate skills & gaps
2. Question Retrieval Agent    - Retrieves company/role questions from SQLite via CrewAI tool
3. Interview Planning Agent    - Builds customized interview plan
4. Mock Interview Agent        - Conducts interview & frames follow-ups
5. Response Evaluation Agent   - Grades answers out of 10 with simple-English feedback
6. Feedback and Coaching Agent - Builds strengths, weak topics & study roadmap
7. Performance Tracking Agent  - Compares session against SQLite history via CrewAI tool

When no API key is present (or if an API error occurs), the orchestrator cleanly
runs the equivalent 7-agent pipeline via `agents/demo_engine.py`.
"""

from dataclasses import dataclass
import json
import re
from typing import Any, Dict, List, Optional, Tuple, Type, TypeVar

from pydantic import BaseModel

from agents import demo_engine
from agents.interview_agents import (
    AnswerEvaluation,
    InterviewPlan,
    InterviewerTurn,
    PerformanceSummary,
    PersonalizedFeedback,
    PlannedQuestion,
    RetrievedQuestionSet,
    StudentProfileAnalysis,
)
from agents.llm_provider import AIConfig, build_crewai_llm, prepare_crewai_environment
from database.repository import (
    get_company_by_name,
    get_questions_for_setup,
    get_student_performance_stats,
)

TModel = TypeVar("TModel", bound=BaseModel)


@dataclass
class AgentExecutionBundle:
    """Result returned by Pre-Interview Planning (Agents 1, 2, 3)."""

    profile_analysis: StudentProfileAnalysis
    retrieved_questions: RetrievedQuestionSet
    interview_plan: InterviewPlan
    mode_used: str
    fallback_reason: str = ""


@dataclass
class PostInterviewBundle:
    """Result returned by Post-Interview Coaching & Tracking (Agents 6, 7)."""

    feedback: PersonalizedFeedback
    performance_summary: PerformanceSummary
    mode_used: str
    fallback_reason: str = ""


def _parse_pydantic_from_task(task: Any, model_cls: Type[TModel]) -> Optional[TModel]:
    """Safely extract a validated Pydantic model from a completed CrewAI Task."""
    output = getattr(task, "output", None)
    if output is None:
        return None

    if getattr(output, "pydantic", None) is not None and isinstance(output.pydantic, model_cls):
        return output.pydantic

    if getattr(output, "json_dict", None):
        try:
            return model_cls.model_validate(output.json_dict)
        except Exception:
            pass

    raw = getattr(output, "raw", "") or ""
    match = re.search(r"\{[\s\S]*\}", raw)
    if match:
        try:
            return model_cls.model_validate_json(match.group(0))
        except Exception:
            pass
    return None


def build_crewai_agents(llm: Any) -> Dict[str, Any]:
    """
    Create and return all 7 CrewAI Agent definitions with distinct roles,
    goals, backstories, and database tools.
    """
    prepare_crewai_environment()
    from crewai import Agent
    from crewai.tools import tool

    @tool("retrieve_company_questions_tool")
    def retrieve_company_questions_tool(
        company_name: str,
        role: str,
        difficulty: str,
        interview_type: str,
    ) -> str:
        """Fetch company profile details and baseline interview questions from SQLite."""
        company = get_company_by_name(company_name) or {}
        questions = get_questions_for_setup(
            company_name=company_name,
            role=role,
            difficulty=difficulty,
            interview_type=interview_type,
            limit=10,
        )
        return json.dumps(
            {
                "company": company,
                "questions_found": len(questions),
                "questions": questions,
            },
            indent=2,
        )

    @tool("fetch_student_history_tool")
    def fetch_student_history_tool(student_id: int) -> str:
        """Fetch historical interview scores and topic performance from SQLite."""
        stats = get_student_performance_stats(int(student_id))
        compact_sessions = [
            {
                "session_id": s["id"],
                "company": s["company_name"],
                "role": s["job_role"],
                "difficulty": s["difficulty"],
                "overall_score": s["overall_score"],
                "started_at": s["started_at"],
            }
            for s in stats.get("sessions", [])[:8]
        ]
        return json.dumps(
            {
                "total_interviews": stats["total_interviews"],
                "avg_overall": stats["avg_overall"],
                "best_score": stats["best_score"],
                "improvement_delta": stats["improvement_delta"],
                "topic_scores": stats["topic_scores"],
                "recent_sessions": compact_sessions,
            },
            indent=2,
        )

    # 1. Student Profile Agent
    student_profile_agent = Agent(
        role="Student Profile Agent",
        goal="Analyze the student's listed skills, branch, and experience against the target company and role.",
        backstory=(
            "You are a senior campus placement advisor who understands B.E./B.Tech "
            "student backgrounds and maps their current skills to hiring expectations."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 2. Question Retrieval Agent
    question_retrieval_agent = Agent(
        role="Question Retrieval Agent",
        goal="Retrieve relevant company-specific and role-specific baseline questions from SQLite.",
        backstory=(
            "You manage PlacementPilot AI's curated placement question bank and retrieve "
            "authentic baseline questions and hiring notes using your database tool."
        ),
        tools=[retrieve_company_questions_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 3. Interview Planning Agent
    interview_planning_agent = Agent(
        role="Interview Planning Agent",
        goal="Design a balanced, well-paced mock interview plan tailored to the student and target company.",
        backstory=(
            "You are an experienced technical hiring manager who sequences questions "
            "from fundamentals to deeper scenarios based on candidate skills."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 4. Mock Interview Agent
    mock_interview_agent = Agent(
        role="Mock Interview Agent",
        goal="Conduct the mock interview in the target company's realistic interviewer persona.",
        backstory=(
            "You are a polite yet thorough campus placement interviewer representing the "
            "selected company, asking one clear question at a time."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 5. Response Evaluation Agent
    response_evaluation_agent = Agent(
        role="Response Evaluation Agent",
        goal="Grade student answers fairly out of 10 on technical correctness, conceptual depth, and clarity.",
        backstory=(
            "You are an objective engineering evaluator who explains mistakes in simple, "
            "encouraging English and decides when a follow-up question will help."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 6. Feedback and Coaching Agent
    feedback_coaching_agent = Agent(
        role="Feedback and Coaching Agent",
        goal="Synthesize interview results into strengths, weak topics, study recommendations, and practice questions.",
        backstory=(
            "You are a supportive placement mentor helping Information Science and CS "
            "students turn interview mistakes into clear weekly study actions."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # 7. Performance Tracking Agent
    performance_tracking_agent = Agent(
        role="Performance Tracking Agent",
        goal="Compare current interview performance with historical SQLite records to measure improvement.",
        backstory=(
            "You are a data-driven placement readiness analyst who tracks score trajectories "
            "across companies and sets realistic next-round milestones."
        ),
        tools=[fetch_student_history_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    return {
        "student_profile": student_profile_agent,
        "question_retrieval": question_retrieval_agent,
        "interview_planning": interview_planning_agent,
        "mock_interview": mock_interview_agent,
        "response_evaluation": response_evaluation_agent,
        "feedback_coaching": feedback_coaching_agent,
        "performance_tracking": performance_tracking_agent,
    }


class PlacementCrewOrchestrator:
    """High-level coordinator executing the 7-agent pipeline in Live AI or Demo Mode."""

    def __init__(self, ai_config: AIConfig) -> None:
        self.ai_config = ai_config

    def prepare_interview(
        self,
        student: Dict[str, Any],
        company_name: str,
        job_role: str,
        difficulty: str,
        interview_type: str,
        num_questions: int,
    ) -> AgentExecutionBundle:
        """
        Stage 1 (Agents 1, 2, 3): Analyze profile, retrieve company questions,
        and build a customized interview plan.
        """
        if self.ai_config.provider_type != "demo":
            try:
                return self._prepare_interview_crewai(
                    student, company_name, job_role, difficulty, interview_type, num_questions
                )
            except Exception as exc:
                fallback_msg = f"Live AI unavailable ({type(exc).__name__}); used Demo Mode fallback."
                return self._prepare_interview_demo(
                    student, company_name, job_role, difficulty, interview_type, num_questions,
                    mode_used=f"Demo Mode (Fallback)",
                    fallback_reason=fallback_msg,
                )

        return self._prepare_interview_demo(
            student, company_name, job_role, difficulty, interview_type, num_questions,
            mode_used="Demo Mode",
        )

    def _prepare_interview_demo(
        self,
        student: Dict[str, Any],
        company_name: str,
        job_role: str,
        difficulty: str,
        interview_type: str,
        num_questions: int,
        mode_used: str,
        fallback_reason: str = "",
    ) -> AgentExecutionBundle:
        profile = demo_engine.demo_student_profile_agent(
            student, company_name, job_role, difficulty
        )
        retrieved = demo_engine.demo_question_retrieval_agent(
            company_name, job_role, difficulty, interview_type
        )
        plan = demo_engine.demo_interview_planning_agent(
            profile, retrieved, company_name, job_role, difficulty, interview_type, num_questions
        )
        return AgentExecutionBundle(
            profile_analysis=profile,
            retrieved_questions=retrieved,
            interview_plan=plan,
            mode_used=mode_used,
            fallback_reason=fallback_reason,
        )

    def _prepare_interview_crewai(
        self,
        student: Dict[str, Any],
        company_name: str,
        job_role: str,
        difficulty: str,
        interview_type: str,
        num_questions: int,
    ) -> AgentExecutionBundle:
        prepare_crewai_environment()
        from crewai import Crew, Process, Task

        llm = build_crewai_llm(self.ai_config)
        agents = build_crewai_agents(llm)

        task1 = Task(
            description=(
                f"Analyze this student profile for a {difficulty} {interview_type} interview "
                f"for the role '{job_role}' at '{company_name}'.\n"
                f"Student Name: {student.get('name')}\n"
                f"Branch: {student.get('branch')}, Year: {student.get('academic_year')}\n"
                f"Experience: {student.get('experience_level')}\n"
                f"Declared Skills: {student.get('skills')}\n"
                "Identify matched skills, skill gaps, difficulty guidance, and priority focus topics."
            ),
            expected_output="Structured StudentProfileAnalysis JSON.",
            agent=agents["student_profile"],
            output_pydantic=StudentProfileAnalysis,
        )

        task2 = Task(
            description=(
                f"Use `retrieve_company_questions_tool` with company_name='{company_name}', "
                f"role='{job_role}', difficulty='{difficulty}', interview_type='{interview_type}'. "
                "Summarize the company's hiring style and return the retrieved baseline questions."
            ),
            expected_output="Structured RetrievedQuestionSet JSON.",
            agent=agents["question_retrieval"],
            output_pydantic=RetrievedQuestionSet,
        )

        task3 = Task(
            description=(
                f"Using the Student Profile Analysis and Retrieved Question Set from context, "
                f"plan an ordered mock interview with EXACTLY {num_questions} questions for "
                f"{company_name} ({job_role}, {difficulty}, {interview_type}). "
                "You may refine or adapt questions to match the student's skills and include clear expected_points "
                "and sample_answer for each question. For Mixed interviews, include both Technical and HR questions."
            ),
            expected_output=f"Structured InterviewPlan JSON with {num_questions} PlannedQuestion items.",
            agent=agents["interview_planning"],
            context=[task1, task2],
            output_pydantic=InterviewPlan,
        )

        crew = Crew(
            agents=[
                agents["student_profile"],
                agents["question_retrieval"],
                agents["interview_planning"],
            ],
            tasks=[task1, task2, task3],
            process=Process.sequential,
            verbose=False,
        )
        crew.kickoff()

        profile = _parse_pydantic_from_task(task1, StudentProfileAnalysis)
        retrieved = _parse_pydantic_from_task(task2, RetrievedQuestionSet)
        plan = _parse_pydantic_from_task(task3, InterviewPlan)

        if not profile:
            profile = demo_engine.demo_student_profile_agent(student, company_name, job_role, difficulty)
        if not retrieved:
            retrieved = demo_engine.demo_question_retrieval_agent(company_name, job_role, difficulty, interview_type)
        if not plan or not plan.questions:
            plan = demo_engine.demo_interview_planning_agent(
                profile, retrieved, company_name, job_role, difficulty, interview_type, num_questions
            )

        return AgentExecutionBundle(
            profile_analysis=profile,
            retrieved_questions=retrieved,
            interview_plan=plan,
            mode_used=self.ai_config.mode_label,
        )

    def present_question(
        self,
        company_name: str,
        job_role: str,
        question: PlannedQuestion,
        question_number: int,
        total_questions: int,
        is_followup: bool = False,
        followup_text: str = "",
    ) -> InterviewerTurn:
        """Stage 2A (Agent 4): Present the next question or follow-up in company persona."""
        if self.ai_config.provider_type != "demo":
            try:
                prepare_crewai_environment()
                from crewai import Crew, Process, Task

                llm = build_crewai_llm(self.ai_config)
                agents = build_crewai_agents(llm)
                raw_q = followup_text if is_followup else question.question_text

                task = Task(
                    description=(
                        f"You are conducting a mock interview for {company_name} ({job_role}). "
                        f"{'This is a contextual follow-up question.' if is_followup else f'This is Question {question_number} of {total_questions} ({question.category} - {question.topic}).'}\n"
                        f"Core question to ask: {raw_q}\n"
                        "Write a warm, realistic interviewer transition line, preserve the core question clearly, "
                        "and include a 1-sentence non-spoiler tip for answering well."
                    ),
                    expected_output="Structured InterviewerTurn JSON.",
                    agent=agents["mock_interview"],
                    output_pydantic=InterviewerTurn,
                )
                crew = Crew(
                    agents=[agents["mock_interview"]],
                    tasks=[task],
                    process=Process.sequential,
                    verbose=False,
                )
                crew.kickoff()
                parsed = _parse_pydantic_from_task(task, InterviewerTurn)
                if parsed and parsed.question_to_ask.strip():
                    return parsed
            except Exception:
                pass

        return demo_engine.demo_mock_interview_agent(
            company_name=company_name,
            job_role=job_role,
            question=question,
            question_number=question_number,
            total_questions=total_questions,
            is_followup=is_followup,
            followup_text=followup_text,
        )

    def evaluate_answer(
        self,
        company_name: str,
        job_role: str,
        question_text: str,
        expected_points: str,
        sample_answer: str,
        question_category: str,
        student_answer: str,
        is_followup: bool = False,
    ) -> Tuple[AnswerEvaluation, str]:
        """
        Stage 2B (Agent 5): Evaluate student answer out of 10, explain mistakes
        in simple English, suggest a better answer, and decide on follow-up.
        Returns (AnswerEvaluation, mode_used).
        """
        if self.ai_config.provider_type != "demo":
            try:
                prepare_crewai_environment()
                from crewai import Crew, Process, Task

                llm = build_crewai_llm(self.ai_config)
                agents = build_crewai_agents(llm)

                followup_rule = (
                    "Since this is already a follow-up question, set followup_needed=false and followup_question=''."
                    if is_followup
                    else "Set followup_needed=true and write one specific followup_question ONLY if the answer is brief, incomplete, or warrants deeper probing (score 3.5 to 7.8)."
                )

                task = Task(
                    description=(
                        f"Evaluate the student's answer for a {company_name} {job_role} interview.\n"
                        f"Category: {question_category}\n"
                        f"Question: {question_text}\n"
                        f"Expected Key Points: {expected_points}\n"
                        f"Reference Model Answer: {sample_answer}\n"
                        f"Student's Answer: {student_answer}\n\n"
                        "Score technical_score, conceptual_score, clarity_score, and overall_score from 0.0 to 10.0. "
                        "Explain mistakes or gaps in simple, beginner-friendly English. "
                        "Provide a clear suggested_answer. "
                        f"{followup_rule}"
                    ),
                    expected_output="Structured AnswerEvaluation JSON.",
                    agent=agents["response_evaluation"],
                    output_pydantic=AnswerEvaluation,
                )
                crew = Crew(
                    agents=[agents["response_evaluation"]],
                    tasks=[task],
                    process=Process.sequential,
                    verbose=False,
                )
                crew.kickoff()
                parsed = _parse_pydantic_from_task(task, AnswerEvaluation)
                if parsed:
                    if is_followup:
                        parsed.followup_needed = False
                        parsed.followup_question = ""
                    return parsed, self.ai_config.mode_label
            except Exception:
                pass

        evaluation = demo_engine.demo_response_evaluation_agent(
            question_text=question_text,
            expected_points=expected_points,
            sample_answer=sample_answer,
            question_category=question_category,
            student_answer=student_answer,
            is_followup=is_followup,
        )
        return evaluation, "Demo Mode"

    def finalize_interview(
        self,
        student: Dict[str, Any],
        company_name: str,
        job_role: str,
        qa_details: List[Dict[str, Any]],
        current_overall_score: float,
    ) -> PostInterviewBundle:
        """
        Stage 3 (Agents 6 & 7): Generate personalized coaching feedback
        and track student progress against SQLite history.
        """
        if self.ai_config.provider_type != "demo" and qa_details:
            try:
                prepare_crewai_environment()
                from crewai import Crew, Process, Task

                llm = build_crewai_llm(self.ai_config)
                agents = build_crewai_agents(llm)

                compact_qa = [
                    {
                        "topic": q.get("question_topic"),
                        "category": q.get("question_category"),
                        "question": q.get("question_text"),
                        "student_answer": q.get("student_answer"),
                        "overall_score": q.get("overall_score"),
                        "mistake_explanation": q.get("mistake_explanation"),
                    }
                    for q in qa_details
                ]

                task6 = Task(
                    description=(
                        f"Provide personalized placement coaching for {student.get('name')} "
                        f"after a {company_name} ({job_role}) mock interview.\n"
                        f"Student Skills: {student.get('skills')}\n"
                        f"Average Overall Score: {current_overall_score:.1f}/10\n"
                        f"Interview Q&A Results:\n{json.dumps(compact_qa, indent=2)}\n\n"
                        "Return clear strengths, weak_topics, simple study_recommendations, "
                        "recommended practice_questions, overall_coach_summary, and readiness_level "
                        "(one of: Needs Foundation, Developing, Interview Ready, Strong Candidate)."
                    ),
                    expected_output="Structured PersonalizedFeedback JSON.",
                    agent=agents["feedback_coaching"],
                    output_pydantic=PersonalizedFeedback,
                )

                task7 = Task(
                    description=(
                        f"Use `fetch_student_history_tool` with student_id={student['id']}. "
                        f"Compare this session's score ({current_overall_score:.1f}/10) against past sessions "
                        "and coaching feedback. Compute trend_label (First Benchmark, Improving, Steady, or Needs Focus), "
                        "comparison_insight, readiness_score (0-100), and next_milestone."
                    ),
                    expected_output="Structured PerformanceSummary JSON.",
                    agent=agents["performance_tracking"],
                    context=[task6],
                    output_pydantic=PerformanceSummary,
                )

                crew = Crew(
                    agents=[agents["feedback_coaching"], agents["performance_tracking"]],
                    tasks=[task6, task7],
                    process=Process.sequential,
                    verbose=False,
                )
                crew.kickoff()

                fb = _parse_pydantic_from_task(task6, PersonalizedFeedback)
                perf = _parse_pydantic_from_task(task7, PerformanceSummary)

                if not fb:
                    fb = demo_engine.demo_feedback_coaching_agent(
                        student, company_name, job_role, qa_details
                    )
                if not perf:
                    perf = demo_engine.demo_performance_tracking_agent(
                        student["id"], current_overall_score
                    )

                return PostInterviewBundle(
                    feedback=fb,
                    performance_summary=perf,
                    mode_used=self.ai_config.mode_label,
                )
            except Exception as exc:
                fallback_msg = f"Live AI unavailable ({type(exc).__name__}); used Demo Mode fallback."
                fb = demo_engine.demo_feedback_coaching_agent(
                    student, company_name, job_role, qa_details
                )
                perf = demo_engine.demo_performance_tracking_agent(
                    student["id"], current_overall_score
                )
                return PostInterviewBundle(
                    feedback=fb,
                    performance_summary=perf,
                    mode_used="Demo Mode (Fallback)",
                    fallback_reason=fallback_msg,
                )

        fb = demo_engine.demo_feedback_coaching_agent(
            student, company_name, job_role, qa_details
        )
        perf = demo_engine.demo_performance_tracking_agent(
            student["id"], current_overall_score
        )
        return PostInterviewBundle(
            feedback=fb,
            performance_summary=perf,
            mode_used="Demo Mode",
        )
