# AI Interviewer

AI Interviewer is a FastAPI and JavaScript mock-interview application that creates resume-aware questions, conducts text or video-assisted practice, and produces rubric-based feedback.

## Features

- Secure PDF resume upload and text extraction
- Groq resume analysis, question generation, follow-ups, and evaluation
- Stateful five-question text interview
- Early-end and incomplete-session reporting
- Structured SQLite data model
- Responsive candidate, setup, interview, and report screens
- Graceful text fallback when video providers are unavailable

## Setup

1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and configure optional provider credentials.
4. Start the application:
   ```powershell
   uvicorn app.main:app --reload
   ```
5. Open `http://127.0.0.1:8000` for the landing page. Use **Go to Dashboard** to open the existing interview application at `/dashboard`.

Without Groq credentials, the app uses clearly labelled local fallback questions and scores so the text flow remains usable.

## Video integration

Beyond Presence and LiveKit settings are intentionally separated from core interview state. Configure the current official SDK credentials and endpoint only after verifying account entitlements and API documentation. Text mode is always available.

## API documentation

Open `http://127.0.0.1:8000/docs` for interactive Swagger documentation.

## Tests

```powershell
pytest -q
```

## Data and privacy

Resume PDFs are stored in `uploads/` outside the public frontend directory. The MVP stores transcripts and structured interview data in SQLite. Remove `.env` and uploaded files according to local retention requirements. Raw resumes and API keys must not be committed.
