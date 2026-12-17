class SpeechService:
    async def transcribe(self, audio_bytes: bytes) -> dict:
        return {"status": "failed", "text": "", "message": "Audio transcription is not configured. Please type or retry your answer."}
