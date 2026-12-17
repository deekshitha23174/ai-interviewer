from pydantic import BaseModel
from typing import Any


class ResumeProfile(BaseModel):
    summary: str = ""
    skills: list[str] = []
    education: list[dict] = []
    experience: list[dict] = []
    projects: list[dict] = []
    certifications: list[str] = []
    missing_or_unclear: list[str] = []


class ResumeOut(BaseModel):
    resume_id: str
    status: str
    profile: dict[str, Any]


class ResumeUpdate(BaseModel):
    profile: dict[str, Any]
