from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
from app.database import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    candidate_id: Mapped[str] = mapped_column(String, ForeignKey("candidates.id"))
    resume_id: Mapped[str] = mapped_column(String, ForeignKey("resumes.id"))
    target_role: Mapped[str] = mapped_column(String)
    mode: Mapped[str] = mapped_column(String)
    difficulty: Mapped[str] = mapped_column(String, default="beginner")
    status: Mapped[str] = mapped_column(String, default="created")
    current_question_index: Mapped[int] = mapped_column(Integer, default=0)
    rubric_version: Mapped[str] = mapped_column(String, default="v1")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
