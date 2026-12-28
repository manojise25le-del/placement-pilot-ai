# PlacementPilot AI

**AI-Powered Company-Specific Mock Interview and Placement Preparation System**

PlacementPilot AI is a beginner-friendly, full-stack Agentic AI web application built with **Python**, **Streamlit**, **CrewAI**, **Google Gemini / Groq API**, **SQLite**, **Plotly**, and **ReportLab**. It helps college students prepare for campus placement interviews by simulating company-specific interviews, grading answers out of 10, generating personalized feedback, and tracking score progression over time.

---

## Key Features

1. **Student Authentication & Profile Management**
   - Clean registration and login with PBKDF2-HMAC-SHA256 password hashing (never stores plain-text passwords).
   - Stores student name, email, branch, academic year, experience level, and technical skills in SQLite.
   - Includes a one-click **Quick Demo Student Login** for instant testing and faculty demonstrations.

2. **Company-Specific Interview Setup**
   - Target companies: **TCS, Infosys, Wipro, Accenture, Cognizant, Zoho, Amazon** (stored in SQLite with hiring focus and interview style).
   - Roles: **Java Developer**, **Python Developer**, **Software Engineer**.
   - Difficulty levels: **Easy**, **Medium**, **Hard**.
   - Interview types: **Technical**, **HR**, **Mixed**.

3. **Interactive One-Question-at-a-Time Mock Interview**
   - Presents one question at a time with progress tracking and non-spoiler tips.
   - Evaluates each submitted answer immediately and generates contextual **follow-up questions** when an answer needs deeper explanation.
   - Supports **Finish Interview** early or completing all planned questions.

4. **AI Answer Evaluation (Scored Out of 10)**
   - Grades **Technical Correctness**, **Conceptual Understanding**, **Answer Clarity**, and **Overall Score** out of 10.
   - Explains mistakes and missing concepts in **simple English**.
   - Suggests a clear, interview-ready model answer.

5. **Personalized Coaching & Performance Dashboard**
   - Highlights **strengths**, **weak topics**, **what to study next**, and **practice questions**.
   - Interactive **Plotly** charts for score trends over time, dimension averages, topic readiness, and company comparison.
   - Downloadable **ReportLab PDF reports** for both individual interviews and cumulative progress.

6. **Live AI Mode + Smart Demo Mode**
   - Works with **Google Gemini API** (free tier) or **Groq API** (free tier).
   - Automatically activates **Smart Demo Mode** when no API key is configured (or if an API call is unavailable), ensuring the application runs reliably offline or during college lab demos.

---

## 7-Agent Architecture (CrewAI)

PlacementPilot AI assigns a dedicated responsibility to each of its seven agents:

```
[Student Profile + Setup]
          │
          ▼
1. Student Profile Agent       ──► Analyzes student skills & gaps against target role
          │
          ▼
2. Question Retrieval Agent    ──► Queries SQLite via tool for company/role questions
          │
          ▼
3. Interview Planning Agent    ──► Designs customized ordered interview plan
          │
          ▼
4. Mock Interview Agent ◄────┐ ──► Asks one question at a time + follow-ups
          │                  │
          ▼                  │
5. Response Evaluation Agent ┘ ──► Grades out of 10, explains mistakes, triggers follow-up
          │
          ▼
6. Feedback & Coaching Agent   ──► Generates strengths, weak topics & study roadmap
          │
          ▼
7. Performance Tracking Agent  ──► Queries SQLite history tool & tracks score progress
```

---

## Tech Stack

- **Frontend:** Streamlit
- **Language:** Python 3.10+ (tested on Python 3.12)
- **Multi-Agent Framework:** CrewAI
- **LLM Providers:** Google Gemini API (`google-genai`), Groq API (`groq`) + offline Smart Demo Mode
- **Database:** SQLite (`data/placement_pilot.db`)
- **Charts:** Plotly
- **PDF Generation:** ReportLab

---

## Project Folder Structure

```text
placement-pilot-ai/
├── app.py                     # Main Streamlit entry point & navigation
├── config.py                  # App config, env loading, theme palette
├── requirements.txt           # Python dependencies
├── .env.example               # Template for API keys (never commit real .env!)
├── .gitignore
├── .streamlit/
│   └── config.toml            # Blue/white/light-grey Streamlit theme
├── database/
│   ├── db.py                  # SQLite connection & 7-table schema
│   ├── repository.py          # CRUD operations & analytics queries
│   └── seed_data.py           # Pre-seeded companies, questions & demo student
├── agents/
│   ├── interview_agents.py    # Pydantic schemas & 7-agent roster metadata
│   ├── llm_provider.py        # Gemini/Groq/Demo mode detection & CrewAI LLM setup
│   ├── demo_engine.py         # Deterministic rubric & coaching fallback engine
│   └── crew_orchestrator.py   # CrewAI Agents, Tools, Tasks, and sequential Crews
├── utils/
│   ├── auth.py                # Secure password hashing & input validation
│   ├── analytics.py           # Plotly visualization builders
│   └── pdf_report.py          # ReportLab PDF report generators
├── ui/
│   ├── styles.py              # Lightweight corporate blue/white/light-grey CSS
│   ├── auth_page.py           # Login & Student Registration UI
│   ├── dashboard_page.py      # Student Dashboard & Profile editor
│   ├── interview_page.py      # Setup + Live Mock Interview room
│   ├── results_page.py        # Detailed evaluations, coaching & PDF download
│   └── performance_page.py    # Progress analytics charts & history table
└── tests/
    ├── test_database.py
    ├── test_agents.py
    ├── test_reports.py
    └── test_ui_flow.py
```

---

## How to Run the Project in VS Code

### Step 1: Open the folder in VS Code
1. Launch **VS Code**.
2. Click **File → Open Folder...** and select the `placement-pilot-ai` folder.
3. Open a terminal inside VS Code (**Terminal → New Terminal**).

### Step 2: Create and activate a Python virtual environment
If a `.venv` folder is not already present, create one (Python 3.11 or 3.12 recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.\.venv\Scripts\activate.bat` in Command Prompt.)*

### Step 3: Install dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure API keys (Optional — Demo Mode works without keys!)
1. Copy `.env.example` to `.env`:
   ```powershell
   copy .env.example .env
   ```
2. Open `.env` and add **either** a free Gemini API key or a free Groq API key:
   - **Google Gemini (Free Tier):** Get a key at [Google AI Studio](https://aistudio.google.com/apikey) and set `GEMINI_API_KEY=...`
   - **Groq (Free Tier):** Get a key at [Groq Console](https://console.groq.com/keys) and set `GROQ_API_KEY=...`
3. If you leave both blank, PlacementPilot AI automatically runs in **Smart Demo Mode** using the SQLite question bank and rubric evaluator.

### Step 5: Run the Streamlit web application
```powershell
streamlit run app.py
```
Your browser will open automatically at `http://localhost:8501`.

### Step 6: Run automated tests (optional verification)
```powershell
python -m pytest -v
```

### Optional: Deploy Free Public Web Link (Streamlit Community Cloud)
This repository is hosted at https://github.com/manojise25le-del/placement-pilot-ai with `app.py` and `requirements.txt` at the root:
1. Open [share.streamlit.io](https://share.streamlit.io/) and sign in with your GitHub account.
2. Click **Create app → Deploy a public app from GitHub** and select `manojise25le-del/placement-pilot-ai` (`branch: main`, `Main file path: app.py`).
3. *(Optional)* Under **Advanced settings → Secrets**, paste `GEMINI_API_KEY` or `GROQ_API_KEY`, then click **Deploy**.

---

## Database Schema (SQLite)

All data is persisted locally in `data/placement_pilot.db` across 7 tables:
- `students` — Student account details, hashed passwords, and skills
- `companies` — Target companies, industries, hiring focus, and interview style
- `questions` — Curated technical and HR questions with expected key points and sample answers
- `interview_sessions` — Interview setup, AI mode used, agent plans, and session score averages
- `student_answers` — Every main and follow-up question asked along with the student's response
- `evaluations` — Technical, conceptual, clarity, and overall scores out of 10 plus simple-English feedback
- `feedback_reports` — Strengths, weak topics, study recommendations, and practice questions

---

## Quick Viva Explanation Guide

- **Why use 7 separate agents instead of one prompt?** Each agent has a narrow, verifiable responsibility (profiling, SQLite tool retrieval, planning, interviewing, scoring, coaching, and longitudinal tracking), which makes responses structured, auditable, and easy to debug.
- **How are API keys kept safe?** Keys are stored in `.env` (excluded via `.gitignore`) and read via `python-dotenv` in `config.py`. Never committed to source code or SQLite.
- **What happens if the internet or API quota fails during demo?** `PlacementCrewOrchestrator` catches API errors gracefully and switches to `demo_engine.py` so the interview never crashes mid-session.
