# Talent Management Platform

AI-Powered Career Growth & Recruitment Platform — a Streamlit frontend with a
Python backend that supports three user roles: **High School Students**,
**College Students**, and **Working Professionals**.

## Features

- Role-based signup/login (SQLite-backed)
- Per-role profile forms that feed a rule-based "AI" scoring engine
  (career-domain matching, ATS resume scoring, placement readiness,
  promotion readiness, job matching)
- Resume upload + parsing (PDF/DOCX) and an ATS-friendly resume builder
- Coding practice test with topic-level breakdown
- AI Career Mentor — real conversational AI powered by **Google Gemini**
  (falls back to a simple rule-based assistant if no API key is set)
- Progress tracking with historical charts
- Downloadable **CSV** and **PDF** progress reports
- Notifications feed

## Project Structure

```
TalentSphere_Elevate/
├── app.py                 # Entry point — run this with `streamlit run app.py`
├── config.py               # App-wide constants
├── database.py              # SQLite persistence layer
├── auth.py                   # Login / signup / session helpers
├── ui_helpers.py               # Shared Plotly chart builders
├── requirements.txt
├── README.md
├── assets/                       # Logo, hero image, role icons
├── pages/                          # One file per screen, each exposes render()
│   ├── home.py
│   ├── dashboard.py
│   ├── profile.py
│   ├── learning.py
│   ├── resume_builder.py
│   ├── ats_checker.py
│   ├── coding_test.py
│   ├── career.py
│   ├── jobs.py
│   ├── ai_mentor.py
│   ├── notifications.py
│   ├── progress.py
│   ├── reports.py
│   └── settings.py
├── backend/
│   ├── api.py               # Thin service layer (pages call into this)
│   ├── ai_engine.py          # Orchestrates all AI scoring
│   ├── resume_parser.py       # PDF/DOCX text extraction + keyword matching
│   ├── recommendation.py       # Career domains, roadmaps, certifications
│   └── job_matching.py          # Role skill maps, job/career matching
├── database/                       # talentsphere.db (created on first run)
├── uploads/                          # (reserved for persisted resume uploads)
└── reports/                            # (reserved for saved report exports)
```

## Setup

```bash
cd TalentSphere_Elevate
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The SQLite database is created automatically at `database/talentsphere.db`
on first run, along with a handful of demo job listings.

## AI Career Mentor (Google Gemini)

The **AI Mentor** page uses Google's Gemini API for real conversational
career advice, personalized with a summary of the user's latest profile and
AI analysis results (not raw resume text).

**1. Get a free API key**
Visit https://aistudio.google.com/app/apikey and create a key.

**2. Provide the key to the app** (pick one):

- **Streamlit secrets (recommended):**
  ```bash
  cp .streamlit/secrets.toml.example .streamlit/secrets.toml
  ```
  Then edit `.streamlit/secrets.toml` and paste your real key in place of
  `your-gemini-api-key-here`. This file is already git-ignored.

- **Environment variable:**
  ```powershell
  setx GEMINI_API_KEY "your-key-here"     # Windows — open a new terminal after
  ```
  ```bash
  export GEMINI_API_KEY="your-key-here"    # macOS/Linux
  ```

**3. Install the SDK** (already in `requirements.txt`):
```bash
pip install google-genai
```

**No key configured?** The AI Mentor page still works — it automatically
falls back to a simple rule-based assistant that points users to the right
page instead of crashing.

The model used is set in `config.py`:
```python
GEMINI_MODEL = "gemini-3.6-flash"   # current default — gemini-2.5-flash was
                                     # deprecated for new API keys in 2026
```

**Automatic model fallback:** if the configured model ever gets deprecated
again (Google occasionally retires older models), `backend/gemini_client.py`
automatically retries with a short list of known-good models
(`gemini-3.6-flash`, `gemini-2.5-flash`, `gemini-2.0-flash`,
`gemini-flash-latest`) instead of just failing — so the AI Mentor keeps
working without needing a code update every time a model is renamed.

## Notes on the "AI" engine

Every scoring function in `backend/` is a transparent, rule-based heuristic
(keyword matching, weighted averages, lookup tables) rather than a trained
ML model — this keeps the demo fully offline and deterministic while
mirroring the exact formulas described in the project spec (e.g. the
Skills 40% / Experience 30% / Education 20% / Certifications 10% match
formula, and the Placement Readiness formula: Resume 25% / Coding 30% /
Projects 20% / Communication 15% / Experience 10%). Swapping in a real
spaCy/scikit-learn pipeline later only requires changing the functions in
`backend/ai_engine.py`, `backend/resume_parser.py`, and
`backend/recommendation.py` — the pages and database layer don't need to
change.

## Known limitations (demo scope)

- Passwords are hashed with SHA-256, which is fine for a local demo but
  not production-grade (use bcrypt/argon2 + HTTPS for real deployments).
- No email delivery is wired up; "Email me" toggles are placeholders.
- Dark mode toggle is stored in session state but not yet applied via a
  Streamlit theme config.
