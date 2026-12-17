from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.config import settings, BASE_DIR
from app.database import Base, engine
from app.models.candidate import Candidate
from app.models.resume import Resume
from app.models.interview import InterviewSession
from app.models.question import InterviewQuestion
from app.models.answer import Answer
from app.models.report import Evaluation, InterviewReport
from app.api.candidate_routes import router as candidate_router
from app.api.resume_routes import router as resume_router
from app.api.interview_routes import router as interview_router
from app.api.answer_routes import router as answer_router
from app.api.report_routes import router as report_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Interviewer",
    description="Resume-aware text and video mock interview practice",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidate_router)
app.include_router(resume_router)
app.include_router(interview_router)
app.include_router(answer_router)
app.include_router(report_router)

frontend_dir = BASE_DIR / "frontend"


@app.get("/", include_in_schema=False)
def landing_page():
    return FileResponse(frontend_dir / "landing.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard_page():
    return FileResponse(frontend_dir / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name, "environment": settings.app_env}


app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
