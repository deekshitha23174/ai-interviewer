from pydantic import BaseModel, Field
from typing import Literal


class InterviewCreate(BaseModel):
    candidate_id: str
    resume_id: str
    target_role: str
    mode: Literal["text", "video"]
    difficulty: Literal["beginner", "intermediate", "advanced"] = "beginner"
    question_count: int = Field(default=5, ge=1, le=5)


class InterviewOut(BaseModel):
    session_id: str
    status: str
    mode: str
