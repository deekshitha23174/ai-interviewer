from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid
from app.database import get_db
from app.models.interview import InterviewSession
from app.models.candidate import Candidate
from app.models.answer import Answer
from app.models.question import InterviewQuestion
from app.models.report import Evaluation, InterviewReport
from app.services.report_service import build_report

router = APIRouter(prefix="/api/interviews", tags=["reports"])


@router.post("/{session_id}/end")
def end_interview(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(404, "Interview session not found")
    session.status = "abandoned"
    db.commit()
    return {"session_id": session_id, "status": "abandoned", "completion_status": "incomplete"}


@router.get("/{session_id}/report")
def get_report(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(404, "Interview session not found")
    candidate = db.get(Candidate, session.candidate_id)
    questions = db.query(InterviewQuestion).filter_by(session_id=session_id).all()
    answers = db.query(Answer).join(InterviewQuestion, Answer.question_id == InterviewQuestion.id).filter(InterviewQuestion.session_id == session_id).all()
    evaluations = db.query(Evaluation).join(Answer, Evaluation.answer_id == Answer.id).join(InterviewQuestion, Answer.question_id == InterviewQuestion.id).filter(InterviewQuestion.session_id == session_id).all()
    data = build_report(session, evaluations, len(answers))
    report = db.query(InterviewReport).filter_by(session_id=session_id).first()
    if not report:
        report = InterviewReport(
            id=f"report_{uuid.uuid4().hex[:12]}",
            session_id=session_id,
            overall_score=data["overall_score"],
            strengths=data["strengths"],
            improvements=data["improvements"],
            recommendations=data["recommendations"],
            summary=data["summary"],
            completion_status=data["completion_status"],
        )
        db.add(report)
        db.commit()

    feedback = []
    for answer in answers:
        question = db.get(InterviewQuestion, answer.question_id)
        evaluation = db.query(Evaluation).filter_by(answer_id=answer.id).first()
        feedback.append({
            "question": question.question_text if question else "",
            "answer": answer.answer_text,
            "scores": {
                "technical_correctness": evaluation.technical_score if evaluation else 0,
                "relevance": evaluation.relevance_score if evaluation else 0,
                "explanation": evaluation.explanation_score if evaluation else 0,
                "reasoning": evaluation.reasoning_score if evaluation else 0,
                "practical_examples": evaluation.examples_score if evaluation else 0,
            },
            "feedback": evaluation.feedback if evaluation else {},
        })
    return {
        "session_id": session_id,
        "candidate_name": candidate.name if candidate else "",
        "target_role": session.target_role,
        "mode": session.mode,
        "interview_date": session.started_at.isoformat() if session.started_at else None,
        "overall_score": data["overall_score"],
        "completion_status": data["completion_status"],
        "category_scores": data["category_scores"],
        "strengths": data["strengths"],
        "improvements": data["improvements"],
        "recommendations": data["recommendations"],
        "summary": data["summary"],
        "question_feedback": feedback,
    }
