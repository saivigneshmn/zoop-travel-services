# app/api/websocket/typing.py
# Utility function to send typing indicators over WebSocket.

import asyncio
from fastapi import WebSocket


async def typing_indicator(ws: WebSocket, delay: float = 0.5) -> None:
    """
    Sends a typing indicator to the client and waits for a short delay.
    """
    await ws.send_json({"event": "typing", "payload": True})
    await asyncio.sleep(delay)
