from app.config import settings


class BeyondPresenceClient:
    def status(self) -> dict:
        configured = bool(settings.beyond_presence_api_key and settings.beyond_presence_base_url)
        return {
            "available": configured,
            "message": "Avatar provider configured." if configured else "Avatar provider is not configured. Text mode remains available.",
        }


beyond_presence = BeyondPresenceClient()
