"""
Configuration module for PlacementPilot AI.

Loads environment variables from `.env` safely without hardcoding any API keys,
and defines central application constants, choices, and theme colors.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Base project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env if present
load_dotenv(BASE_DIR / ".env")

# Directory paths for SQLite database and generated artifacts
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"

# Ensure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Resolve database path (supports relative paths in .env)
_raw_db_path = os.getenv("DATABASE_PATH", "data/placement_pilot.db")
DATABASE_PATH = Path(_raw_db_path)
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# AI Provider settings (loaded safely from environment)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip() or "gemini-4-hydrogen"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip() or "llama-3.3-70b-versatile"

AI_PROVIDER = os.getenv("AI_PROVIDER", "auto").strip().lower() or "auto"
APP_DEBUG = os.getenv("APP_DEBUG", "false").strip().lower() == "true"

# Application metadata
APP_NAME = "PlacementPilot AI"
APP_TAGLINE = "AI-Powered Company-Specific Mock Interview & Placement Preparation System"

# Interview setup options
JOB_ROLES = [
    "Java Developer",
    "Python Developer",
    "Software Engineer",
]

DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]
INTERVIEW_TYPES = ["Technical", "HR", "Mixed"]
QUESTION_COUNT_OPTIONS = [3, 5, 7]

# Professional Blue / White / Light Grey color palette
THEME = {
    "primary": "#1D4ED8",        # Deep professional blue
    "primary_dark": "#1E3A8A",   # Navy accent
    "primary_light": "#EFF6FF",  # Soft blue tint
    "bg_page": "#F8FAFC",        # Light grey-blue background
    "bg_card": "#FFFFFF",        # Pure white cards
    "border": "#E2E8F0",         # Subtle slate border
    "text_primary": "#0F172A",   # Slate 900
    "text_secondary": "#475569", # Slate 600
    "success": "#059669",        # Emerald
    "warning": "#D97706",        # Amber
    "danger": "#DC2626",         # Red
}
