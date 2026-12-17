from pydantic import BaseModel, Field


class AnswerEvaluation(BaseModel):
    technical_correctness: float = Field(ge=0, le=100)
    relevance: float = Field(ge=0, le=100)
    explanation: float = Field(ge=0, le=100)
    reasoning: float = Field(ge=0, le=100)
    practical_examples: float = Field(ge=0, le=100)
    what_was_correct: str
    what_was_missing: str
    improvement_suggestion: str
    stronger_answer_outline: str
