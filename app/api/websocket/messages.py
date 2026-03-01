# app/api/websocket/messages.py
# Pydantic models for incoming and outgoing WebSocket messages.

from pydantic import BaseModel
from typing import Optional, Any


class WSIncoming(BaseModel):
    """
    Incoming WebSocket message from client.
    Supports either text or base64-encoded audio.
    """
    text: Optional[str] = None
    audio: Optional[str] = None  # base64-encoded audio

    class Config:
        extra = "ignore"


class WSOutgoing(BaseModel):
    """
    Outgoing WebSocket message to client.
    """
    event: str
    payload: Any

    class Config:
        extra = "ignore"
