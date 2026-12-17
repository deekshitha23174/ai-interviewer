from app.services.groq_service import GroqService

groq_service = GroqService()


def generate_questions(role: str, profile: dict, difficulty: str, count: int) -> list[dict]:
    return groq_service.generate_questions(role, profile, difficulty, count)
