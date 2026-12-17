from app.services.groq_service import GroqService


groq_service = GroqService()


def analyze_resume(role: str, text: str) -> dict:
    return groq_service.analyze_resume(role, text)
