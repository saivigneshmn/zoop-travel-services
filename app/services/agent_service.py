# app/services/agent_service.py
# Main orchestration logic for the travel assistant agent (state machine and handler).

import logging
import re
from typing import Optional, Dict, Any
from fastapi import WebSocket

from app.services.session_service import session_manager
from app.integrations.ai.llm_client import AIService
from app.integrations.ai.intent_parser import detect_intent, is_new_destination
from app.integrations.voice.elevenlabs import transcribe_audio, synthesize
from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels
from app.integrations.realtime.rides import get_ride_options
from app.integrations.travel.activities_api import get_activities
from app.api.websocket.events import TEXT, VOICE, BOOKING, ERROR, TYPING

logger = logging.getLogger("travel_service")
logging.basicConfig(level=logging.INFO)


class TravelService:
    """
    Handles real-time travel booking conversations over WebSocket.
    Supports flights, hotels, and activities while preserving previous session state.
    """

    def __init__(self) -> None:
        self.ai = AIService()

    # -----------------------------
    # Helper methods for clean JSON
    # -----------------------------
    def clean_flights(self, flights):
        cleaned = []
        for f in flights or []:
            for s in f.get("slices", []):
                cleaned.append({
                    "origin": s["origin"].get("city_name") or s["origin"].get("iata_city_code"),
                    "destination": s["destination"].get("city_name") or s["destination"].get("iata_city_code"),
                    "departure_date": s.get("departure_date"),
                    "cabin_class": f.get("cabin_class"),
                    "price": f.get("data", {}).get("price"),
                })
        return cleaned

    def clean_hotels(self, hotels):
        cleaned = [
            {
                "name": h.get("name"),
                "check_in": h.get("check_in"),
                "check_out": h.get("check_out"),
                "price_per_night": h.get("price"),
                "rating": h.get("rating"),
            } for h in hotels or []
        ]
        return cleaned

    def clean_activities(self, activities):
        cleaned = [
            {
                "name": a.get("name"),
                "date": a.get("date"),
                "price": a.get("price"),
            } for a in activities or []
        ]
        return cleaned

    def clean_rides(self, rides):
        cleaned = [
            {
                "provider": r.get("provider"),
                "type": r.get("type"),
                "price": r.get("price"),
                "eta": r.get("eta_mins"),
            } for r in rides or []
        ]
        return cleaned

    # -----------------------------
    # Main handler
    # -----------------------------
    async def handle(self, ws: WebSocket, client_id: str, data: Dict[str, Any]) -> None:
        session = await session_manager.get(client_id)
        text: Optional[str] = data.get("text")
        audio: Optional[str] = data.get("audio")

        await ws.send_json({"event": TYPING, "payload": True})

        # -----------------------------
        # Voice → Text
        # -----------------------------
        if audio:
            try:
                text = await transcribe_audio(audio)
                await ws.send_json({"event": TEXT, "payload": f"Transcription: {text}"})
            except Exception:
                await ws.send_json({"event": ERROR, "payload": "STT failed"})
                await ws.send_json({"event": TYPING, "payload": False})
                return

        # -----------------------------
        # Validate input
        # -----------------------------
        if not text:
            await ws.send_json({"event": ERROR, "payload": "No input received"})
            await ws.send_json({"event": TYPING, "payload": False})
            return

        # -----------------------------
        # Auto-reset for new destination queries
        # -----------------------------
        if is_new_destination(text) and session.step != "destination":
            await session_manager.reset(client_id)
            session = await session_manager.get(client_id)

        intent = detect_intent(text)
        session.history.append({"text": text, "intent": intent})

        response: Optional[str] = None

        try:
            # -----------------------------
            # STEP 1 — Destination / Search
            # -----------------------------
            if session.step == "destination":
                if intent == "flight":
                    # Extract structured params
                    params = await self.ai.extract_search_params(text, "flight")
                    flights = await get_flights(
                        params.get("origin", "BOM"), 
                        params.get("destination", "DXB"), 
                        params.get("date", "2026-02-15")
                    )
                    session.flight = flights # Real data
                    session.step = "flight"
                    response = await self.ai.respond(
                        "Describe these flights and ask if the user wants to continue.",
                        session.flight,
                    )

                elif intent == "hotel":
                    # Extract structured params
                    params = await self.ai.extract_search_params(text, "hotel")
                    hotels = await get_hotels(
                        params.get("destination", "Dubai"), 
                        params.get("check_in", "2026-02-15"), 
                        params.get("check_out", "2026-02-18"), 
                        params.get("guests", 2)
                    )
                    session.hotel = hotels # Real data
                    session.step = "hotel"
                    response = await self.ai.respond(
                        f"Found {len(session.hotel)} hotels in {params.get('destination')}. Describe and ask if the user wants to continue.",
                        session.hotel,
                    )

                elif intent == "activity":
                    dest_match = re.search(r"activities in ([\w\s]+)", text, re.IGNORECASE)
                    start_match = re.search(r"from (\d{4}-\d{2}-\d{2})", text)
                    end_match = re.search(r"to (\d{4}-\d{2}-\d{2})", text)

                    if dest_match:
                        destination_name = dest_match.group(1).strip()
                    elif session.hotel and len(session.hotel) > 0:
                        destination_name = session.hotel[0].get("location", "Riyadh")
                    elif session.flight and len(session.flight) > 0:
                        destination_name = session.flight[0].get("destination", "Riyadh")
                    else:
                        destination_name = "Riyadh"

                    start_date = start_match.group(1) if start_match else "2026-01-06"
                    end_date = end_match.group(1) if end_match else "2026-01-10"

                    activities = await get_activities(destination_name, start_date, end_date)
                    session.activities = activities or session.activities
                    session.step = "activity"
                    response = await self.ai.respond(
                        "Describe these activities and ask if the user wants to continue.",
                        session.activities,
                    )

                elif intent == "ride":
                    # Extract structure params (simplified for now)
                    origin = session.flight[0].get("destination", "Dubai") if session.flight else "Dubai"
                    destination = session.hotel[0].get("name", "Hotel") if session.hotel else "Downtown"
                    
                    rides = await get_ride_options(origin, destination)
                    session.rides = rides
                    session.step = "ride"
                    response = await self.ai.respond(
                        "Describe these ride options and ask if the user wants to book one.",
                        session.rides
                    )

                else:
                    response = await self.ai.respond(text)

            # -----------------------------
            # STEP 2 — Flight Confirmation
            # -----------------------------
            elif session.step == "flight":
                if intent == "confirm":
                    session.step = "hotel"
                    response = "Flight selection saved. Would you like to book a hotel?"
                else:
                    response = await self.ai.respond(text, session.flight)

            # -----------------------------
            # STEP 3 — Hotel Confirmation
            # -----------------------------
            elif session.step == "hotel":
                if intent == "confirm":
                    session.step = "activity"
                    response = "Hotel selection saved. Would you like to add activities?"
                else:
                    response = await self.ai.respond(text, session.hotel)

            # -----------------------------
            # STEP 4 — Activities Confirmation
            # -----------------------------
            elif session.step == "activity":
                if intent == "confirm":
                    session.step = "ride"
                    response = "Activities saved. Would you like to book a ride to your hotel?"
                else:
                    response = await self.ai.respond(text, session.activities)

            # -----------------------------
            # STEP 5 — Ride Confirmation
            # -----------------------------
            elif session.step == "ride":
                if intent == "confirm":
                    booking_summary = {
                        "destination": session.history[0]["text"] if session.history else "Unknown",
                        "flight": self.clean_flights(session.flight),
                        "hotel": self.clean_hotels(session.hotel),
                        "activities": self.clean_activities(session.activities),
                        "rides": self.clean_rides(session.rides),
                    }
                    await ws.send_json({"event": BOOKING, "payload": booking_summary})
                    await session_manager.delete(client_id)
                    await ws.send_json({"event": TYPING, "payload": False})
                    return
                else:
                    response = await self.ai.respond(text, session.rides)

            # -----------------------------
            # Fallback
            # -----------------------------
            else:
                response = await self.ai.respond(text)

            # -----------------------------
            # Send AI Text
            # -----------------------------
            await ws.send_json({"event": TEXT, "payload": response})

            # -----------------------------
            # Send TTS if enabled
            # -----------------------------
            audio_out = await synthesize(response)
            if audio_out:
                await ws.send_json({"event": VOICE, "payload": audio_out})

        except Exception as e:
            logger.error(f"TravelService error: {e}")
            await ws.send_json({"event": ERROR, "payload": "Internal error"})

        finally:
            await ws.send_json({"event": TYPING, "payload": False})
