from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    session_id: Mapped[str] = mapped_column(String, ForeignKey("interview_sessions.id"))
    question_text: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String)
    order_number: Mapped[int] = mapped_column(Integer)
    is_follow_up: Mapped[bool] = mapped_column(Boolean, default=False)
    parent_question_id: Mapped[str | None] = mapped_column(String, nullable=True)
