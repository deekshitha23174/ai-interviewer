from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
import uuid
from app.database import get_db
from app.models.resume import Resume
from app.schemas.resume_schema import ResumeUpdate
from app.services.pdf_service import save_and_extract
from app.services.resume_analysis_service import analyze_resume

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("/upload")
async def upload_resume(candidate_id: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename, text = await save_and_extract(file)
    candidate = db.get(__import__("app.models.candidate", fromlist=["Candidate"]).Candidate, candidate_id)
    if not candidate:
        raise HTTPException(404, "Candidate not found")
    profile = analyze_resume(candidate.target_role, text)
    resume = Resume(
        id=f"resume_{uuid.uuid4().hex[:12]}",
        candidate_id=candidate_id,
        stored_filename=filename,
        extracted_text=text,
        parsed_profile=profile,
        processing_status="processed",
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return {"resume_id": resume.id, "status": resume.processing_status, "profile": resume.parsed_profile}


@router.get("/{resume_id}")
def get_resume(resume_id: str, db: Session = Depends(get_db)):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    return {"resume_id": resume.id, "status": resume.processing_status, "profile": resume.parsed_profile}


@router.patch("/{resume_id}")
def update_resume(resume_id: str, payload: ResumeUpdate, db: Session = Depends(get_db)):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    resume.parsed_profile = payload.profile
    db.commit()
    db.refresh(resume)
    return {"resume_id": resume.id, "status": resume.processing_status, "profile": resume.parsed_profile}
