from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
from app.database import Base


class Answer(Base):
    __tablename__ = "answers"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    question_id: Mapped[str] = mapped_column(String, ForeignKey("interview_questions.id"))
    answer_text: Mapped[str] = mapped_column(Text)
    input_mode: Mapped[str] = mapped_column(String)
    transcription_status: Mapped[str] = mapped_column(String, default="not_applicable")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
