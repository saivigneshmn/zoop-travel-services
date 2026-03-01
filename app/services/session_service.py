# app/services/session_service.py
# Session management for user interactions (state and history).

import uuid
import asyncio
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Optional

logger = logging.getLogger("session_manager")
logging.basicConfig(level=logging.INFO)


@dataclass
class SessionState:
    """
    Represents a single WebSocket client session.
    """
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    history: List[Dict] = field(default_factory=list)
    step: str = "destination"
    flight: Optional[Dict] = None
    hotel: Optional[Dict] = None
    rides: Optional[List[Dict]] = None
    activities: List[Dict] = field(default_factory=list)

    def reset(self) -> None:
        logger.info(f"Resetting session {self.session_id}")
        self.history = []
        self.step = "destination"
        self.flight = None
        self.hotel = None
        self.rides = None
        self.activities = []


class SessionManager:
    """
    Async-safe in-memory session manager for WebSocket clients.
    """

    def __init__(self) -> None:
        self._sessions: Dict[str, SessionState] = {}
        self._lock = asyncio.Lock()

    async def get(self, client_id: str) -> SessionState:
        async with self._lock:
            if client_id not in self._sessions:
                self._sessions[client_id] = SessionState()
                logger.info(f"Created new session for client {client_id}")
            return self._sessions[client_id]

    async def reset(self, client_id: str) -> None:
        async with self._lock:
            if client_id in self._sessions:
                self._sessions[client_id].reset()
                logger.info(f"Session reset for client {client_id}")

    async def delete(self, client_id: str) -> None:
        async with self._lock:
            if client_id in self._sessions:
                del self._sessions[client_id]
                logger.info(f"Deleted session for client {client_id}")


# Global singleton
session_manager = SessionManager()
