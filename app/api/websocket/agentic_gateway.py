# app/api/websocket/agentic_gateway.py
# WebSocket gateway for agentic trip planning mode

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.agentic_trip_planner import AgenticTripPlanner
from app.services.trip_state_machine import TripSession
from app.api.websocket.events import TEXT, ERROR

logger = logging.getLogger("agentic_gateway")

agentic_router = APIRouter()
planner = AgenticTripPlanner()
sessions: dict[str, TripSession] = {}

@agentic_router.websocket("/ws/agentic")
async def agentic_travel_ws(ws: WebSocket):
    await ws.accept()
    client_id = str(id(ws))
    sessions[client_id] = TripSession()
    
    logger.info(f"[{client_id}] Agentic mode activated")
    
    # Send intro
    await ws.send_json({
        "event": TEXT,
        "payload": "Hey! Tell me where you're going — I'll take care of the rest."
    })
    
    try:
        while True:
            try:
                data = await ws.receive_json()
                text = data.get("text", "")
                
                if text:
                    session = sessions[client_id]
                    await planner.handle_message(ws, session, text)
                    
            except WebSocketDisconnect:
                logger.info(f"[{client_id}] Disconnected")
                if client_id in sessions:
                    del sessions[client_id]
                break
                
            except Exception as e:
                logger.error(f"[{client_id}] Error: {e}")
                await ws.send_json({"event": ERROR, "payload": "Internal error"})
    
    finally:
        if client_id in sessions:
            del sessions[client_id]
        logger.info(f"[{client_id}] Session cleared")
