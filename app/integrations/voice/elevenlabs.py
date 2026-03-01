# app/integrations/voice/elevenlabs.py
# Voice integration (STT and TTS) using ElevenLabs API.

import base64
import logging
import httpx
from app.core.settings import settings

logger = logging.getLogger("voice_service")
logging.basicConfig(level=logging.INFO)


async def transcribe_audio(audio_b64: str) -> str:
    """
    Convert base64-encoded audio to text.
    Placeholder: currently returns a fixed string.
    Can be extended to support Whisper or other STT services.
    """
    if not audio_b64:
        logger.warning("transcribe_audio called with empty input")
        return ""

    try:
        audio_bytes = base64.b64decode(audio_b64)
        # TODO: Replace placeholder with real STT integration
        return "Transcribed user speech"
    except Exception as e:
        logger.error(f"Audio transcription failed: {e}")
        return ""


async def synthesize(text: str) -> str | None:
    """
    Convert text to speech using ElevenLabs API.
    Returns base64-encoded audio string or None if VOICE_ENABLED is false or if the request fails.
    """
    if not text:
        logger.warning("synthesize called with empty text")
        return None

    if not settings.VOICE_ENABLED:
        logger.info("Voice feature is disabled; skipping TTS")
        return None

    try:
        async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT) as client:
            response = await client.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{settings.ELEVENLABS_VOICE_ID}",
                headers={"xi-api-key": settings.ELEVENLABS_API_KEY},
                json={"text": text},
            )
            response.raise_for_status()
            audio_base64 = base64.b64encode(response.content).decode()
            return audio_base64
    except Exception as e:
        logger.warning(f"TTS synthesis failed: {e}")
        return None
