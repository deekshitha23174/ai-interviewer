from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid
from app.database import get_db
from app.models.candidate import Candidate
from app.models.resume import Resume
from app.models.interview import InterviewSession
from app.models.question import InterviewQuestion
from app.schemas.interview_schema import InterviewCreate
from app.services.question_service import generate_questions
from app.integrations.beyond_presence_client import beyond_presence
from app.integrations.livekit_service import create_video_status

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


@router.post("")
def create_interview(payload: InterviewCreate, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, payload.candidate_id)
    resume = db.get(Resume, payload.resume_id)
    if not candidate or not resume:
        from fastapi import HTTPException
        raise HTTPException(404, "Candidate or resume not found")
    session = InterviewSession(
        id=f"session_{uuid.uuid4().hex[:12]}",
        candidate_id=candidate.id,
        resume_id=resume.id,
        target_role=payload.target_role.strip(),
        mode=payload.mode,
        difficulty=payload.difficulty,
        status="created",
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": session.id, "status": session.status, "mode": session.mode}


@router.post("/{session_id}/start")
def start_interview(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(404, "Interview session not found")
    resume = db.get(Resume, session.resume_id)
    existing = db.query(InterviewQuestion).filter_by(session_id=session_id).first()
    if not existing:
        count = 5
        questions = generate_questions(session.target_role, resume.parsed_profile if resume else {}, session.difficulty, count)
        for index, item in enumerate(questions):
            db.add(InterviewQuestion(
                id=f"question_{uuid.uuid4().hex[:12]}",
                session_id=session_id,
                question_text=item["text"],
                category=item["category"],
                order_number=index,
                is_follow_up=False,
            ))
    session.status = "in_progress"
    session.started_at = datetime.now(timezone.utc)
    db.commit()
    first = db.query(InterviewQuestion).filter_by(session_id=session_id, is_follow_up=False).order_by(InterviewQuestion.order_number).first()
    provider = beyond_presence.status() if session.mode == "video" else {"available": True, "message": "Text mode is ready."}
    return {
        "session_id": session.id,
        "status": session.status,
        "current_question": {"question_id": first.id, "question_text": first.question_text, "category": first.category} if first else None,
        "progress": {"current": 1, "total": 5},
        "provider": provider,
        "video": create_video_status() if session.mode == "video" else None,
    }


@router.get("/{session_id}")
def get_interview(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(404, "Interview session not found")
    questions = db.query(InterviewQuestion).filter_by(session_id=session_id).order_by(InterviewQuestion.order_number).all()
    followup = db.query(InterviewQuestion).filter_by(session_id=session_id, is_follow_up=True).order_by(InterviewQuestion.order_number).all()
    current = next((q for q in questions if q.order_number == session.current_question_index and not q.is_follow_up), None)
    unanswered_followup = None
    for item in followup:
        if not db.query(__import__("app.models.answer", fromlist=["Answer"]).Answer).filter_by(question_id=item.id).first():
            unanswered_followup = item
            break
    if unanswered_followup:
        current = unanswered_followup
    return {
        "session_id": session.id,
        "status": session.status,
        "mode": session.mode,
        "current_question": {"question_id": current.id, "question_text": current.question_text, "category": current.category} if current and session.status == "in_progress" else None,
        "progress": {"current": min(session.current_question_index + 1, len(questions)), "total": 5},
    }
