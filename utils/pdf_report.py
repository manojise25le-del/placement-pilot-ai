"""
ReportLab PDF generator for PlacementPilot AI.

Generates clean, downloadable PDF reports for:
1. Individual mock interview sessions (scores, Q&A breakdown, simple-English feedback)
2. Overall cumulative placement readiness across all completed interviews
"""

from datetime import datetime
from io import BytesIO
from typing import Any, Dict, List, Optional
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


PRIMARY_BLUE = colors.HexColor("#1D4ED8")
DARK_NAVY = colors.HexColor("#0F172A")
SLATE_TEXT = colors.HexColor("#334155")
SOFT_BLUE = colors.HexColor("#EFF6FF")
LIGHT_GREY = colors.HexColor("#F8FAFC")
BORDER_GREY = colors.HexColor("#CBD5E1")


def _safe_text(value: Any) -> str:
    """Escape XML special characters so ReportLab Paragraph renders safely."""
    text = str(value or "").strip()
    return escape(text).replace("\n", "<br/>")


def _get_styles() -> Dict[str, ParagraphStyle]:
    """Build reusable clean typography styles for ReportLab."""
    base = getSampleStyleSheet()
    return {
        "banner_title": ParagraphStyle(
            "BannerTitle",
            parent=base["Heading1"],
            fontSize=17,
            leading=21,
            textColor=colors.white,
            spaceAfter=2,
        ),
        "banner_sub": ParagraphStyle(
            "BannerSub",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#DBEAFE"),
        ),
        "section_heading": ParagraphStyle(
            "SectionHeading",
            parent=base["Heading2"],
            fontSize=12.5,
            leading=16,
            textColor=PRIMARY_BLUE,
            spaceBefore=10,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "BodyTextClean",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13.5,
            textColor=SLATE_TEXT,
        ),
        "body_bold": ParagraphStyle(
            "BodyBoldClean",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13.5,
            textColor=DARK_NAVY,
            fontName="Helvetica-Bold",
        ),
        "small_muted": ParagraphStyle(
            "SmallMuted",
            parent=base["Normal"],
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#64748B"),
        ),
    }


def _build_header_banner(title: str, subtitle: str, styles: Dict[str, ParagraphStyle]) -> Table:
    """Create a blue header banner table across the page width."""
    banner = Table(
        [[Paragraph(_safe_text(title), styles["banner_title"])],
         [Paragraph(_safe_text(subtitle), styles["banner_sub"])]],
        colWidths=[176 * mm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PRIMARY_BLUE),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (0, 0), 12),
                ("BOTTOMPADDING", (0, 1), (0, 1), 12),
            ]
        )
    )
    return banner


def generate_session_pdf(
    student: Dict[str, Any],
    session: Dict[str, Any],
    qa_details: List[Dict[str, Any]],
    feedback: Optional[Dict[str, Any]],
) -> bytes:
    """Generate a complete single-interview evaluation PDF report and return bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"PlacementPilot AI Report - {session.get('company_name', '')}",
    )
    styles = _get_styles()
    story: List[Any] = []

    story.append(
        _build_header_banner(
            "PlacementPilot AI — Mock Interview Evaluation Report",
            f"Generated on {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
            styles,
        )
    )
    story.append(Spacer(1, 10))

    # Candidate & Interview Metadata
    story.append(Paragraph("Candidate & Interview Summary", styles["section_heading"]))
    meta_rows = [
        ["Student Name", _safe_text(student.get("name")), "Target Company", _safe_text(session.get("company_name"))],
        ["Email", _safe_text(student.get("email")), "Job Role", _safe_text(session.get("job_role"))],
        ["Branch / Year", f"{_safe_text(student.get('branch'))} ({_safe_text(student.get('academic_year'))})",
         "Difficulty / Type", f"{_safe_text(session.get('difficulty'))} / {_safe_text(session.get('interview_type'))}"],
        ["Declared Skills", _safe_text(student.get("skills")), "Evaluation Mode", _safe_text(session.get("ai_mode"))],
    ]
    meta_table = Table(
        [
            [
                Paragraph(f"<b>{r[0]}</b>", styles["body"]),
                Paragraph(r[1], styles["body"]),
                Paragraph(f"<b>{r[2]}</b>", styles["body"]),
                Paragraph(r[3], styles["body"]),
            ]
            for r in meta_rows
        ],
        colWidths=[30 * mm, 58 * mm, 32 * mm, 56 * mm],
    )
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GREY),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GREY),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 8))

    # Score Overview Table
    story.append(Paragraph("Performance Score Breakdown", styles["section_heading"]))
    readiness = (feedback or {}).get("readiness_level", "Developing")
    score_table = Table(
        [
            [
                Paragraph("<b>Overall Score</b>", styles["body_bold"]),
                Paragraph("<b>Technical</b>", styles["body_bold"]),
                Paragraph("<b>Conceptual</b>", styles["body_bold"]),
                Paragraph("<b>Clarity</b>", styles["body_bold"]),
                Paragraph("<b>Readiness</b>", styles["body_bold"]),
            ],
            [
                Paragraph(f"{session.get('overall_score', 0):.1f} / 10", styles["body"]),
                Paragraph(f"{session.get('technical_avg', 0):.1f} / 10", styles["body"]),
                Paragraph(f"{session.get('conceptual_avg', 0):.1f} / 10", styles["body"]),
                Paragraph(f"{session.get('clarity_avg', 0):.1f} / 10", styles["body"]),
                Paragraph(_safe_text(readiness), styles["body_bold"]),
            ],
        ],
        colWidths=[34 * mm, 33 * mm, 33 * mm, 33 * mm, 43 * mm],
    )
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), SOFT_BLUE),
                ("BACKGROUND", (0, 1), (-1, 1), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.6, PRIMARY_BLUE),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(score_table)
    story.append(Spacer(1, 8))

    # Personalized Feedback Section
    if feedback:
        story.append(Paragraph("Personalized Coaching Feedback", styles["section_heading"]))
        if feedback.get("overall_coach_summary"):
            story.append(Paragraph(_safe_text(feedback["overall_coach_summary"]), styles["body"]))
            story.append(Spacer(1, 5))

        for label, key in [
            ("Key Strengths", "strengths"),
            ("Weak Topics to Improve", "weak_topics"),
            ("Recommended Study Plan", "study_recommendations"),
            ("Practice Questions for Next Session", "practice_questions"),
        ]:
            items = feedback.get(key) or []
            if items:
                story.append(Paragraph(f"<b>{label}:</b>", styles["body_bold"]))
                for item in items:
                    story.append(Paragraph(f"• {_safe_text(item)}", styles["body"]))
                story.append(Spacer(1, 4))

    # Question-by-Question Evaluation
    story.append(Paragraph("Question-by-Question Evaluation", styles["section_heading"]))
    for idx, qa in enumerate(qa_details, start=1):
        tag = "Follow-Up" if qa.get("is_followup") else f"Q{idx}"
        q_header = (
            f"<b>{tag} [{_safe_text(qa.get('question_topic'))} — "
            f"{_safe_text(qa.get('question_category'))}]</b> "
            f"(Score: {qa.get('overall_score', 0):.1f}/10)"
        )
        story.append(Paragraph(q_header, styles["body_bold"]))
        story.append(Paragraph(f"<b>Question:</b> {_safe_text(qa.get('question_text'))}", styles["body"]))
        story.append(Paragraph(f"<b>Your Answer:</b> {_safe_text(qa.get('student_answer'))}", styles["body"]))
        story.append(
            Paragraph(
                f"<b>Scores:</b> Technical {qa.get('technical_score', 0):.1f}/10 | "
                f"Conceptual {qa.get('conceptual_score', 0):.1f}/10 | "
                f"Clarity {qa.get('clarity_score', 0):.1f}/10",
                styles["small_muted"],
            )
        )
        story.append(
            Paragraph(
                f"<b>Mistake / Gap Explanation:</b> {_safe_text(qa.get('mistake_explanation'))}",
                styles["body"],
            )
        )
        story.append(
            Paragraph(
                f"<b>Suggested Better Answer:</b> {_safe_text(qa.get('suggested_answer'))}",
                styles["body"],
            )
        )
        story.append(Spacer(1, 8))

    doc.build(story)
    return buffer.getvalue()


def generate_overall_progress_pdf(
    student: Dict[str, Any],
    stats: Dict[str, Any],
) -> bytes:
    """Generate a cumulative placement progress PDF across all interviews."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="PlacementPilot AI - Overall Progress Report",
    )
    styles = _get_styles()
    story: List[Any] = []

    story.append(
        _build_header_banner(
            "PlacementPilot AI — Student Progress & Readiness Report",
            f"Candidate: {student.get('name')} | Generated {datetime.now().strftime('%d %b %Y')}",
            styles,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("Cumulative Placement Metrics", styles["section_heading"]))
    summary_table = Table(
        [
            [
                Paragraph("<b>Completed Interviews</b>", styles["body_bold"]),
                Paragraph("<b>Average Score</b>", styles["body_bold"]),
                Paragraph("<b>Best Score</b>", styles["body_bold"]),
                Paragraph("<b>Improvement</b>", styles["body_bold"]),
            ],
            [
                Paragraph(str(stats.get("total_interviews", 0)), styles["body"]),
                Paragraph(f"{stats.get('avg_overall', 0.0):.1f} / 10", styles["body"]),
                Paragraph(f"{stats.get('best_score', 0.0):.1f} / 10", styles["body"]),
                Paragraph(f"{stats.get('improvement_delta', 0.0):+.1f}", styles["body"]),
            ],
        ],
        colWidths=[44 * mm, 44 * mm, 44 * mm, 44 * mm],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), SOFT_BLUE),
                ("GRID", (0, 0), (-1, -1), 0.6, PRIMARY_BLUE),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 10))

    sessions = stats.get("sessions", [])
    if sessions:
        story.append(Paragraph("Interview History", styles["section_heading"]))
        rows = [
            [
                Paragraph("<b>Date</b>", styles["body_bold"]),
                Paragraph("<b>Company</b>", styles["body_bold"]),
                Paragraph("<b>Role</b>", styles["body_bold"]),
                Paragraph("<b>Difficulty</b>", styles["body_bold"]),
                Paragraph("<b>Score</b>", styles["body_bold"]),
            ]
        ]
        for s in sessions:
            rows.append(
                [
                    Paragraph(_safe_text(str(s.get("started_at", ""))[:10]), styles["body"]),
                    Paragraph(_safe_text(s.get("company_name")), styles["body"]),
                    Paragraph(_safe_text(s.get("job_role")), styles["body"]),
                    Paragraph(_safe_text(s.get("difficulty")), styles["body"]),
                    Paragraph(f"{s.get('overall_score', 0):.1f}/10", styles["body"]),
                ]
            )
        hist_table = Table(rows, colWidths=[28 * mm, 34 * mm, 52 * mm, 32 * mm, 30 * mm])
        hist_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), LIGHT_GREY),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GREY),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(hist_table)

    doc.build(story)
    return buffer.getvalue()
