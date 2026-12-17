from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid
from app.database import get_db
from app.models.interview import InterviewSession
from app.models.question import InterviewQuestion
from app.models.answer import Answer
from app.models.resume import Resume
from app.models.report import Evaluation
from app.services.interview_service import decide_follow_up
from app.services.evaluation_service import evaluate_answer, weighted_score

router = APIRouter(prefix="/api/interviews", tags=["answers"])


@router.post("/{session_id}/answers")
def submit_answer(session_id: str, payload: dict, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session or session.status != "in_progress":
        raise HTTPException(409, "Interview is not active")
    answer_text = str(payload.get("answer_text", "")).strip()
    if not answer_text:
        raise HTTPException(400, "Please enter or speak an answer.")
    question_id = payload.get("question_id")
    question = db.get(InterviewQuestion, question_id)
    if not question or question.session_id != session_id:
        raise HTTPException(404, "Question not found")

    existing = db.query(Answer).filter_by(question_id=question_id).first()
    if existing:
        return {"answer_id": existing.id, "status": "accepted", "next_action": "already_submitted", "message": "Your answer was already saved."}

    answer = Answer(
        id=f"answer_{uuid.uuid4().hex[:12]}",
        question_id=question_id,
        answer_text=answer_text,
        input_mode=payload.get("input_mode", "text"),
        transcription_status="success" if payload.get("input_mode") == "speech" else "not_applicable",
    )
    db.add(answer)
    db.flush()

    resume = db.get(Resume, session.resume_id)
    result = evaluate_answer(session.target_role, question.question_text, answer_text)
    scores = {
        "technical_correctness": result.get("technical_correctness", 60),
        "relevance": result.get("relevance", 60),
        "explanation": result.get("explanation", 60),
        "reasoning": result.get("reasoning", 60),
        "practical_examples": result.get("practical_examples", 60),
    }
    db.add(Evaluation(
        id=f"evaluation_{uuid.uuid4().hex[:12]}",
        answer_id=answer.id,
        technical_score=float(scores["technical_correctness"]),
        relevance_score=float(scores["relevance"]),
        explanation_score=float(scores["explanation"]),
        reasoning_score=float(scores["reasoning"]),
        examples_score=float(scores["practical_examples"]),
        feedback={
            "what_was_correct": result.get("what_was_correct", ""),
            "what_was_missing": result.get("what_was_missing", ""),
            "improvement_suggestion": result.get("improvement_suggestion", ""),
            "stronger_answer_outline": result.get("stronger_answer_outline", ""),
            "weighted_score": weighted_score(scores),
        },
    ))

    follow_up_allowed = not question.is_follow_up
    follow = decide_follow_up(question.question_text, answer_text, resume.parsed_profile if resume else {}) if follow_up_allowed else {"needs_follow_up": False}
    if follow.get("needs_follow_up") and follow.get("follow_up_question"):
        follow_question = InterviewQuestion(
            id=f"question_{uuid.uuid4().hex[:12]}",
            session_id=session_id,
            question_text=follow["follow_up_question"][:1000],
            category="Follow-up",
            order_number=question.order_number,
            is_follow_up=True,
            parent_question_id=question.id,
        )
        db.add(follow_question)
        db.flush()
        db.commit()
        return {"answer_id": answer.id, "status": "accepted", "next_action": "follow_up", "question_id": follow_question.id, "message": follow_question.question_text}

    mains = db.query(InterviewQuestion).filter_by(session_id=session_id, is_follow_up=False).order_by(InterviewQuestion.order_number).all()
    parent_id = question.parent_question_id if question.is_follow_up else question.id
    current_index = next((i for i, item in enumerate(mains) if item.id == parent_id), None)
    if current_index is not None and current_index + 1 < len(mains):
        next_question = mains[current_index + 1]
        session.current_question_index = next_question.order_number
        db.commit()
        return {"answer_id": answer.id, "status": "accepted", "next_action": "next_question", "message": next_question.question_text}

    session.status = "completed"
    session.ended_at = datetime.now(timezone.utc)
    db.commit()
    return {"answer_id": answer.id, "status": "accepted", "next_action": "complete", "message": "Interview complete. Preparing your report."}
