# app/api/websocket/gateway.py
# WebSocket gateway handling connection lifecycle and message routing.

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.agent_service import TravelService
from app.services.session_service import session_manager
from app.api.websocket.events import ERROR

logger = logging.getLogger("websocket_gateway")
logging.basicConfig(level=logging.INFO)

websocket_router = APIRouter()
service = TravelService()


@websocket_router.websocket("/ws/travel")
async def travel_ws(ws: WebSocket):
    await ws.accept()
    client_id = str(id(ws))
    logger.info(f"[{client_id}] Connected")

    try:
        while True:
            try:
                data = await ws.receive_json()
                logger.info(f"[{client_id}] Received: {data}")
                await service.handle(ws, client_id, data)

            except WebSocketDisconnect:
                logger.info(f"[{client_id}] Disconnected")
                await session_manager.delete(client_id)
                break

            except Exception as e:
                logger.error(f"[{client_id}] Message handling error: {e}")
                await ws.send_json({"event": ERROR, "payload": "Internal server error"})

    finally:
        await session_manager.delete(client_id)
        logger.info(f"[{client_id}] Session cleared")
