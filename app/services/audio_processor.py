# app/services/audio_processor.py
# Helper functions for processing audio (TTS and STT).

import base64
from fastapi import WebSocket
from loguru import logger
import asyncio
from app.integrations.voice.elevenlabs import synthesize, transcribe_audio


async def send_tts(websocket: WebSocket, text: str):
    """
    Convert text to speech and stream it to WebSocket as base64 audio.
    - Failures in TTS do not block text delivery.
    - Logs warnings/errors if TTS fails or returns empty.
    """
    if not text:
        logger.warning("[send_tts] Called with empty text")
        return

    logger.info(f"[send_tts] Starting TTS for text (truncated): '{text[:50]}...'")

    try:
        # Changed: direct call to synthesize
        audio_base64 = await synthesize(text)
        if not audio_base64:
            logger.warning("[send_tts] TTS returned empty audio, skipping send")
            return

        try:
            await websocket.send_json({"event": "voice", "payload": audio_base64})
            logger.info("[send_tts] TTS streaming completed successfully")
        except Exception as ws_err:
            logger.error(f"[send_tts] Failed to send TTS via WebSocket: {ws_err}")

    except Exception as e:
        logger.error(f"[send_tts] TTS generation failed: {e}")
        try:
            await websocket.send_json({"event": "error", "payload": "TTS failed."})
        except Exception as ws_err:
            logger.error(f"[send_tts] Failed to send TTS error event: {ws_err}")


async def receive_stt(audio_bytes: bytes) -> str:
    """
    Convert audio bytes to text using STT.
    - Returns empty string on failure or if input is empty.
    """
    if not audio_bytes:
        logger.warning("[receive_stt] Called with empty audio bytes")
        return ""

    logger.info(f"[receive_stt] Starting STT conversion for {len(audio_bytes)} bytes")

    try:
        # Changed: Convert bytes to base64 string for transcribe_audio
        audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')
        text = await transcribe_audio(audio_b64)
        
        if not text:
            logger.warning("[receive_stt] STT returned empty text")
            return ""
        logger.info(f"[receive_stt] STT result (truncated): '{text[:50]}...'")
        return text
    except Exception as e:
        logger.error(f"[receive_stt] STT conversion failed: {e}")
        return ""
