"""
Plotly analytics charts for the PlacementPilot AI Performance Dashboard.

All charts use a clean corporate blue, white, and slate theme so they look
like a real SaaS analytics product.
"""

from typing import Any, Dict, List
import plotly.graph_objects as go


def _apply_clean_layout(fig: go.Figure, title: str, height: int = 330) -> go.Figure:
    """Apply consistent modern typography, margins, and colors to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#0F172A"), x=0.01),
        height=height,
        margin=dict(l=20, r=16, t=44, b=28),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#475569"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.9)",
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#F1F5F9", zerolinecolor="#E2E8F0")
    return fig


def build_score_trend_chart(sessions: List[Dict[str, Any]]) -> go.Figure:
    """Create a line chart showing student score progression over time."""
    chronological = list(reversed(sessions))
    labels = [
        f"#{idx + 1} {s['company_name']}"
        for idx, s in enumerate(chronological)
    ]
    hover_meta = [
        f"{s['company_name']} — {s['job_role']} ({s['difficulty']})<br>{s['started_at']}"
        for s in chronological
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=[s["overall_score"] for s in chronological],
            mode="lines+markers",
            name="Overall Score",
            line=dict(color="#1D4ED8", width=3),
            marker=dict(size=9, color="#1D4ED8"),
            text=hover_meta,
            hovertemplate="%{text}<br><b>Overall: %{y:.1f}/10</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=[s["technical_avg"] for s in chronological],
            mode="lines+markers",
            name="Technical",
            line=dict(color="#0EA5E9", width=2, dash="dot"),
            marker=dict(size=6),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=[s["clarity_avg"] for s in chronological],
            mode="lines+markers",
            name="Clarity",
            line=dict(color="#059669", width=2, dash="dash"),
            marker=dict(size=6),
        )
    )

    fig.update_yaxes(range=[0, 10.5], title_text="Score (out of 10)")
    return _apply_clean_layout(fig, "Interview Score Improvement Over Time")


def build_skill_dimensions_chart(stats: Dict[str, Any]) -> go.Figure:
    """Create a crisp bar chart comparing Technical, Conceptual, and Clarity averages."""
    dimensions = ["Technical Correctness", "Conceptual Understanding", "Answer Clarity"]
    values = [
        stats.get("avg_technical", 0.0),
        stats.get("avg_conceptual", 0.0),
        stats.get("avg_clarity", 0.0),
    ]
    colors = ["#1D4ED8", "#2563EB", "#0EA5E9"]

    fig = go.Figure(
        data=[
            go.Bar(
                x=dimensions,
                y=values,
                marker_color=colors,
                text=[f"{v:.1f}/10" for v in values],
                textposition="outside",
                width=0.48,
            )
        ]
    )
    fig.update_yaxes(range=[0, 11], title_text="Average Score")
    return _apply_clean_layout(fig, "Core Evaluation Dimensions")


def build_topic_performance_chart(topic_scores: List[Dict[str, Any]]) -> go.Figure:
    """Create a horizontal bar chart showing strongest and weakest topics."""
    topics = [t["topic"] for t in topic_scores]
    scores = [float(t["avg_score"]) for t in topic_scores]
    bar_colors = [
        "#059669" if s >= 7.5 else ("#2563EB" if s >= 5.5 else "#D97706")
        for s in scores
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                y=topics,
                x=scores,
                orientation="h",
                marker_color=bar_colors,
                text=[f"{s:.1f}" for s in scores],
                textposition="outside",
            )
        ]
    )
    fig.update_xaxes(range=[0, 11], title_text="Average Score (/10)")
    return _apply_clean_layout(
        fig,
        "Topic-Wise Readiness Breakdown",
        height=max(300, 46 * len(topics) + 90),
    )


def build_company_comparison_chart(company_scores: List[Dict[str, Any]]) -> go.Figure:
    """Create a bar chart comparing average scores per target company."""
    companies = [c["company_name"] for c in company_scores]
    scores = [float(c["avg_score"]) for c in company_scores]

    fig = go.Figure(
        data=[
            go.Bar(
                x=companies,
                y=scores,
                marker_color="#1E40AF",
                text=[f"{s:.1f}/10" for s in scores],
                textposition="outside",
                width=0.45,
            )
        ]
    )
    fig.update_yaxes(range=[0, 11], title_text="Average Score (/10)")
    return _apply_clean_layout(fig, "Performance by Target Company")
