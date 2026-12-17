from pydantic import BaseModel, Field, field_validator


class CandidateCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    target_role: str = Field(min_length=2, max_length=150)

    @field_validator("name", "target_role")
    @classmethod
    def trim_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field is required")
        return value


class CandidateOut(BaseModel):
    candidate_id: str
    name: str
    target_role: str
