from app.services.groq_service import GroqService

groq_service = GroqService()

WEIGHTS = {
    "technical_correctness": 0.30,
    "relevance": 0.20,
    "explanation": 0.20,
    "reasoning": 0.20,
    "practical_examples": 0.10,
}


def evaluate_answer(role: str, question: str, answer: str) -> dict:
    return groq_service.evaluate_answer(role, question, answer)


def weighted_score(scores: dict) -> float:
    total = sum(float(scores.get(key, 0)) * weight for key, weight in WEIGHTS.items())
    return round(total, 1)
