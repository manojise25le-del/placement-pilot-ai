"""
AI provider detection and CrewAI LLM builder for PlacementPilot AI.

Supports:
1. Google Gemini API (free tier via Google AI Studio)
2. Groq API (free tier via GroqCloud OpenAI-compatible endpoint)
3. Smart Demo Mode (automatically active when no API key is configured)

API keys are read only from environment variables or temporary session input
and are never hardcoded or persisted to source files.
"""

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any, Optional

import config


@dataclass
class AIConfig:
    """Resolved AI provider settings for the current session."""

    provider_type: str  # "gemini", "groq", or "demo"
    mode_label: str     # "Gemini AI", "Groq AI", or "Demo Mode"
    api_key: str
    model_name: str


def prepare_crewai_environment() -> None:
    """
    Configure safe environment defaults before importing CrewAI.

    Disables external telemetry and ensures CrewAI has a writable local
    credentials/cache folder even on restricted college lab machines or sandboxes.
    """
    os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
    os.environ.setdefault("OTEL_SDK_DISABLED", "true")

    local_app_data = os.environ.get("LOCALAPPDATA", "")
    fallback_dir = config.DATA_DIR / ".crewai_appdata"

    if not local_app_data:
        fallback_dir.mkdir(parents=True, exist_ok=True)
        os.environ["LOCALAPPDATA"] = str(fallback_dir)
        return

    try:
        test_dir = Path(local_app_data) / "crewai" / "credentials"
        test_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        fallback_dir.mkdir(parents=True, exist_ok=True)
        os.environ["LOCALAPPDATA"] = str(fallback_dir)


def resolve_ai_config(
    preferred_provider: Optional[str] = None,
    runtime_gemini_key: Optional[str] = None,
    runtime_groq_key: Optional[str] = None,
) -> AIConfig:
    """
    Determine whether the app should use Gemini AI, Groq AI, or Demo Mode.

    Priority when preferred_provider is "auto":
    1. Gemini (if GEMINI_API_KEY is available)
    2. Groq   (if GROQ_API_KEY is available)
    3. Demo Mode
    """
    provider = (preferred_provider or config.AI_PROVIDER or "auto").strip().lower()
    gemini_key = (runtime_gemini_key or config.GEMINI_API_KEY or "").strip()
    groq_key = (runtime_groq_key or config.GROQ_API_KEY or "").strip()

    if provider == "demo":
        return AIConfig("demo", "Demo Mode", "", "offline-rubric")

    if provider == "gemini":
        if gemini_key:
            return AIConfig("gemini", "Gemini AI", gemini_key, config.GEMINI_MODEL)
        return AIConfig("demo", "Demo Mode", "", "offline-rubric")

    if provider == "groq":
        if groq_key:
            return AIConfig("groq", "Groq AI", groq_key, config.GROQ_MODEL)
        return AIConfig("demo", "Demo Mode", "", "offline-rubric")

    # Auto selection
    if gemini_key:
        return AIConfig("gemini", "Gemini AI", gemini_key, config.GEMINI_MODEL)
    if groq_key:
        return AIConfig("groq", "Groq AI", groq_key, config.GROQ_MODEL)
    return AIConfig("demo", "Demo Mode", "", "offline-rubric")


def build_crewai_llm(ai_config: AIConfig) -> Optional[Any]:
    """
    Construct a CrewAI native LLM instance for Gemini or Groq.
    Returns None in Demo Mode.
    """
    if ai_config.provider_type == "demo":
        return None

    prepare_crewai_environment()
    from crewai import LLM

    if ai_config.provider_type == "gemini":
        model_id = (
            ai_config.model_name
            if "/" in ai_config.model_name
            else f"gemini/{ai_config.model_name}"
        )
        return LLM(
            model=model_id,
            api_key=ai_config.api_key,
            temperature=0.3,
        )

    if ai_config.provider_type == "groq":
        return LLM(
            model=ai_config.model_name,
            custom_openai=True,
            base_url="https://api.groq.com/openai/v1",
            api_key=ai_config.api_key,
            temperature=0.3,
        )

    return None
