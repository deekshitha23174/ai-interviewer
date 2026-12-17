from app.services.groq_service import GroqService

groq_service = GroqService()


def decide_follow_up(question: str, answer: str, profile: dict) -> dict:
    return groq_service.follow_up(question, answer, profile)
